"""
图片生成服务模块
支持两种千问图片接口：
1. OpenAI 兼容模式（推荐用于 .../compatible-mode/v1 端点）：
   POST {base_url}/images/generations，同步返回图片 URL 或 base64
2. DashScope 原生异步模式（https://dashscope.aliyuncs.com/api/v1）：
   创建任务 -> 轮询 tasks/{id} -> 下载图片

最终都会下载图片并保存到 static/images/generated

环境变量：
- QWEN_API_KEY / DASHSCOPE_API_KEY / IMAGE_API_KEY: API Key（三者任选其一）
- IMAGE_BASE_URL: OpenAI 兼容端点或 DashScope 原生端点
- IMAGE_MODEL: 默认 qwen-image
- IMAGE_SIZE: 默认 1140*1472（约 3:4 竖版，也支持写成 1140x1472）
- IMAGE_API_STYLE: openai / dashscope，不填时根据 base_url 自动判断
"""
import asyncio
import base64
import os
import random
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import httpx
from dotenv import load_dotenv

load_dotenv()


class ImageService:
    """图片生成服务类 - 千问 Qwen-Image"""

    XHS_STYLE_PROMPT = """请根据以下内容生成一张小红书风格的爆款配图：

【内容主题】
{content}

【图片要求】
- 风格：小红书流行的高质感、精致感、氛围感风格
- 色调：明亮温暖、柔和治愈、或高级感色调
- 构图：简洁大气、留白得当、视觉重点突出
- 比例：3:4 竖版构图（适合手机浏览）

【风格参考】
- 美食：诱人的食物特写，暖色调打光
- 穿搭：时尚感穿搭展示，简约背景
- 家居：温馨舒适的生活场景，ins风或日系风
- 知识/干货：清新简约的图文排版，扁平插画
- 其他：根据内容匹配最适合的小红书流行风格

请生成一张高质量、有吸引力的图片。"""

    FALLBACK_PROMPTS = [
        "小红书风格，明亮温暖的生活场景，咖啡和书本，柔和自然光，3:4竖版构图",
        "小红书风格，创意工作台，文具和绿植，ins风格，3:4竖版构图",
        "小红书风格，清新简约的扁平插画，渐变色背景，3:4竖版构图",
    ]

    def __init__(self):
        # 兼容三种常见命名，优先使用千问/DashScope 专用变量
        self.api_key = (
            os.getenv("QWEN_API_KEY")
            or os.getenv("DASHSCOPE_API_KEY")
            or os.getenv("IMAGE_API_KEY", "")
        )
        self.base_url = os.getenv(
            "IMAGE_BASE_URL", "https://dashscope.aliyuncs.com/api/v1"
        ).rstrip("/")
        self.model = os.getenv("IMAGE_MODEL", "qwen-image")

        # 接口风格：优先读环境变量；未配置时根据 URL 自动判断
        self.api_style = os.getenv("IMAGE_API_STYLE", "").strip().lower()
        if self.api_style not in ("openai", "dashscope"):
            self.api_style = (
                "openai" if "compatible-mode" in self.base_url else "dashscope"
            )

        # 千问支持的常用尺寸：
        # 1328*1328（1:1）、1140*1472（约 3:4）、1472*1140（约 4:3）、
        # 928*1664（约 9:16）、1664*928（约 16:9）
        self.size = os.getenv("IMAGE_SIZE", "1140*1472")
        self.prompt_extend = os.getenv("IMAGE_PROMPT_EXTEND", "true").lower() not in (
            "0",
            "false",
            "no",
        )
        self.watermark = os.getenv("IMAGE_WATERMARK", "false").lower() in (
            "1",
            "true",
            "yes",
        )
        self.poll_interval = float(os.getenv("IMAGE_POLL_INTERVAL", "2"))
        # OpenAI 兼容模式是同步接口，大尺寸通常要 1~3 分钟
        self.timeout = float(os.getenv("IMAGE_TIMEOUT", "300"))
        # 并发控制：阿里云 MaaS/DashScope 生图端点常见并发上限为 2，默认限制为 2 避免 429
        self.max_concurrency = max(1, int(os.getenv("IMAGE_MAX_CONCURRENCY", "2")))
        # 触发 429/5xx 限流时的退避重试次数（保留原提示词）
        self.rate_limit_retries = max(0, int(os.getenv("IMAGE_RATE_LIMIT_RETRIES", "3")))

        self.image_dir = Path("static/images/generated")
        self.image_dir.mkdir(parents=True, exist_ok=True)

        if not self.api_key:
            raise ValueError(
                "千问图片生成 API Key 未配置"
                "（请设置 QWEN_API_KEY / DASHSCOPE_API_KEY / IMAGE_API_KEY）"
            )

    # ============== 内部工具方法 ==============

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def _save_image_bytes(self, data: bytes, prefix: str = "xhs") -> str:
        """保存图片二进制到本地，返回可访问的静态路径"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        filename = f"{prefix}_{timestamp}_{unique_id}.png"

        file_path = self.image_dir / filename
        with open(file_path, "wb") as f:
            f.write(data)

        return f"/static/images/generated/{filename}"

    def _calc_retry_delay(self, attempt: int, response: Optional[httpx.Response] = None) -> float:
        """计算 429/5xx 限流重试等待时间（优先遵循 Retry-After，否则指数退避）"""
        if response is not None:
            retry_after = response.headers.get("Retry-After")
            if retry_after:
                try:
                    return max(2.0, min(float(retry_after), 60.0))
                except ValueError:
                    pass
        base_delays = [6.0, 15.0, 30.0]
        base = base_delays[min(attempt, len(base_delays) - 1)]
        return base + random.uniform(0.5, 2.0)

    async def _create_task(self, prompt: str) -> Optional[str]:
        """创建千问生图异步任务，返回 task_id（遇 429/5xx 自动退避重试）"""
        url = f"{self.base_url}/services/aigc/text2image/image-synthesis"

        payload = {
            "model": self.model,
            "input": {"prompt": prompt},
            "parameters": {
                "size": self.size,
                "n": 1,
                "prompt_extend": self.prompt_extend,
                "watermark": self.watermark,
            },
        }

        headers = self._headers()
        headers["X-DashScope-Async"] = "enable"

        for attempt in range(self.rate_limit_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=60.0) as client:
                    response = await client.post(url, json=payload, headers=headers)

                if response.status_code in (429, 502, 503, 504) and attempt < self.rate_limit_retries:
                    delay = self._calc_retry_delay(attempt, response)
                    print(
                        f"[ImageService] 创建任务触发 HTTP {response.status_code}，"
                        f"{delay:.1f}s 后重试 ({attempt + 1}/{self.rate_limit_retries})..."
                    )
                    await asyncio.sleep(delay)
                    continue

                if response.status_code >= 400:
                    print(
                        f"[ImageService] 创建任务失败 HTTP {response.status_code}: "
                        f"{response.text[:300]}"
                    )
                    return None

                data = response.json()
                task_id = (data.get("output") or {}).get("task_id")

                if not task_id:
                    print(f"[ImageService] 创建任务失败，响应异常: {data}")
                    return None

                print(f"[ImageService] 生图任务已创建: {task_id}")
                return task_id

            except Exception as e:
                print(f"[ImageService] 创建任务异常: {e}")
                if attempt < self.rate_limit_retries:
                    delay = self._calc_retry_delay(attempt)
                    await asyncio.sleep(delay)
                    continue
                return None

        return None

    async def _wait_for_task(self, task_id: str) -> Optional[str]:
        """轮询任务状态，成功后返回图片 URL"""
        url = f"{self.base_url}/tasks/{task_id}"
        loop = asyncio.get_event_loop()
        deadline = loop.time() + self.timeout

        while True:
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.get(url, headers=self._headers())

                if response.status_code >= 400:
                    print(
                        f"[ImageService] 查询任务失败 HTTP {response.status_code}: "
                        f"{response.text[:300]}"
                    )
                    return None

                output = (response.json().get("output") or {})
                status = output.get("task_status", "")

                if status == "SUCCEEDED":
                    results = output.get("results") or []
                    if results and results[0].get("url"):
                        return results[0]["url"]
                    print(f"[ImageService] 任务成功但无图片结果: {output}")
                    return None

                if status in ("FAILED", "CANCELED", "UNKNOWN"):
                    print(
                        f"[ImageService] 生图任务失败: status={status}, "
                        f"code={output.get('code')}, message={output.get('message')}"
                    )
                    return None

            except Exception as e:
                print(f"[ImageService] 查询任务异常: {e}")

            if loop.time() >= deadline:
                print(f"[ImageService] 生图任务超时（{self.timeout}s）: {task_id}")
                return None

            await asyncio.sleep(self.poll_interval)

    async def _download_and_save(self, image_url: str) -> Optional[str]:
        """下载远程图片并保存到本地"""
        try:
            async with httpx.AsyncClient(timeout=120.0, follow_redirects=True) as client:
                response = await client.get(image_url)
                response.raise_for_status()
                data = response.content
        except Exception as e:
            print(f"[ImageService] 下载图片失败: {e}")
            return None

        return self._save_image_bytes(data)

    async def _generate_openai(self, prompt: str) -> Optional[str]:
        """
        OpenAI 兼容模式生图：POST {base_url}/images/generations
        同步返回 data[0].url 或 data[0].b64_json（遇 429/5xx 自动退避重试）
        """
        url = f"{self.base_url}/images/generations"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "n": 1,
            # OpenAI 兼容接口用 宽x高，例如 1140x1472
            "size": self.size.replace("*", "x"),
        }

        for attempt in range(self.rate_limit_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(
                        url, json=payload, headers=self._headers()
                    )

                if response.status_code in (429, 502, 503, 504) and attempt < self.rate_limit_retries:
                    delay = self._calc_retry_delay(attempt, response)
                    print(
                        f"[ImageService] 生图触发 HTTP {response.status_code}，"
                        f"{delay:.1f}s 后保留原提示词重试 ({attempt + 1}/{self.rate_limit_retries})..."
                    )
                    await asyncio.sleep(delay)
                    continue

                if response.status_code >= 400:
                    print(
                        f"[ImageService] 生图失败 HTTP {response.status_code}: "
                        f"{response.text[:300]}"
                    )
                    return None

                data = response.json()
                item = (data.get("data") or [{}])[0]

                if item.get("url"):
                    return await self._download_and_save(item["url"])

                if item.get("b64_json"):
                    image_bytes = base64.b64decode(item["b64_json"])
                    return self._save_image_bytes(image_bytes)

                print(f"[ImageService] 响应中没有图片数据: {str(data)[:300]}")
                return None

            except Exception as e:
                print(f"[ImageService] 生图异常: {e}")
                if attempt < self.rate_limit_retries:
                    delay = self._calc_retry_delay(attempt)
                    await asyncio.sleep(delay)
                    continue
                return None

        return None

    async def _generate_once(self, prompt: str) -> Optional[str]:
        """执行一次完整生图流程（按接口风格分发）"""
        if self.api_style == "openai":
            return await self._generate_openai(prompt)

        task_id = await self._create_task(prompt)
        if not task_id:
            return None

        image_url = await self._wait_for_task(task_id)
        if not image_url:
            return None

        return await self._download_and_save(image_url)

    # ============== 对外方法 ==============

    async def generate_single_image(
        self,
        prompt: str,
        optimize_for_xhs: bool = True,
    ) -> Optional[str]:
        """生成单张图片（失败时使用备用提示词重试一次）"""
        current_prompt = (
            self.XHS_STYLE_PROMPT.format(content=prompt)
            if optimize_for_xhs
            else prompt
        )

        print(f"[ImageService] 生成图片: {prompt[:50]}... (style={self.api_style})")

        # 首次尝试
        image_path = await self._generate_once(current_prompt)
        if image_path:
            print(f"[ImageService] 图片生成成功: {image_path}")
            return image_path

        # 使用备用提示词重试
        print("[ImageService] 首次失败，使用备用提示词重试...")
        await asyncio.sleep(1)

        fallback_prompt = random.choice(self.FALLBACK_PROMPTS)
        image_path = await self._generate_once(fallback_prompt)
        if image_path:
            print(f"[ImageService] 备用提示词成功: {image_path}")
            return image_path

        print("[ImageService] 图片生成失败，跳过")
        return None

    async def generate_images(
        self,
        visual_points: List[str],
        optimize_for_xhs: bool = True,
        keep_slots: bool = False,
    ) -> List[str]:
        """
        批量生成配图（带并发上限控制，避免触发 429 限流）

        Args:
            visual_points: 视觉要点描述列表
            optimize_for_xhs: 是否按小红书风格优化提示词
            keep_slots: 是否保留槽位一一对应（失败槽位填 ""，避免后续图片顶到前面造成图文错位）
        """
        if not visual_points:
            return []

        semaphore = asyncio.Semaphore(self.max_concurrency)

        async def _run_with_limit(idx: int, point: str) -> Optional[str]:
            async with semaphore:
                # 轻微错峰，进一步降低瞬时并发峰值
                if idx > 0 and idx < self.max_concurrency:
                    await asyncio.sleep(0.3 * idx)
                return await self.generate_single_image(
                    prompt=point,
                    optimize_for_xhs=optimize_for_xhs,
                )

        tasks = [
            _run_with_limit(idx, point)
            for idx, point in enumerate(visual_points)
        ]
        results = await asyncio.gather(*tasks)

        success_count = sum(1 for path in results if path)
        print(
            f"[ImageService] 成功生成 {success_count}/{len(visual_points)} 张图片 "
            f"(max_concurrency={self.max_concurrency})"
        )

        if keep_slots:
            return [path or "" for path in results]
        return [path for path in results if path is not None]


# 单例实例
image_service = ImageService()