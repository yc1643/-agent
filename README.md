# 红书智创 · AI 内容运营助手

基于 **LangGraph 1.0+**、**FastAPI** 与 **Vue 3** 构建的小红书全流程 AI 内容创作工作台。

从一句主题灵感出发，通过多节点有状态工作流与 **Human-in-the-Loop（人工介入）** 机制，串联「爆款选题策划 → 流式长文撰稿 → 人工审校修订 → 3:4 氛围感竖版配图 → 小红书成片预览与一键补画」，并全程可视化追踪每个 LangGraph 节点的执行耗时、Token 消耗与 SSE 流式事件日志。

---

## 核心特性

### 内容创作工作流（LangGraph 1.0+）
- **爆款选题子图（`topic_selection`）**：使用结构化输出按小红书爆款标题公式生成 5 个候选标题，并在人工选题节点通过 `interrupt()` 暂停等待确认。
- **流式文章撰写（`write_draft`）**：基于 `graph.astream_events` 实时通过 SSE 逐字流式输出 800–1200 字 Markdown 干货笔记。
- **人工审校循环（`human_review`）**：支持审稿通过或填写具体修改意见驳回重写，保留修订计数与上下文迭代打磨。
- **视觉分镜与 3:4 配图（`extract_visuals` → `generate_images`）**：自动提炼 3 组视觉分镜（封面图 + 2 张正文配图），接入阿里云百炼 / 千问 `Qwen-Image`（兼容 OpenAI 模式与 DashScope 原生异步模式）生成 3:4 竖版配图并持久化至本地 `static/images/generated/`。
- **并发限流控制与单图补画**：内置生图并发信号量（默认 `IMAGE_MAX_CONCURRENCY=2`）与 `429 / 5xx` 指数退避重试，保留 1:1 槽位映射防止图文错位；支持对缺失或不满意的单张配图一键补画/重画并写回工作流检查点。

### 工程能力与安全
- **状态持久化与多用户隔离**：使用 PostgreSQL + `AsyncPostgresSaver` 持久化工作流快照；接入 JWT 登录注册认证，按用户 ID 隔离历史创作线程。
- **可观测性与指标追踪**：记录每个节点的耗时、输入/输出/总 Token、模型名称与生图张数；内置 `structlog` 结构化日志与 PII 脱敏回调（自动脱敏 API Key、手机号、邮箱等敏感信息）。

### 前端创作工坊（Vue 3 + Vite）
- **三栏式暖调编辑风布局**：左侧可搜索/按状态筛选的历史记录栏、顶部紧凑流程进度条 + 实时指标胶囊、右侧可折叠的执行监控面板（节点耗时占比与 Token 比例条、支持 Token 合并的暗色流式日志终端、工作流元信息与中断快照）。
- **场景化创作体验**：灵感启动台（热门赛道快捷填入）、黄金字数标注的选题卡片、带 `#话题标签` 胶囊样式的小红书 Markdown 排版渲染、快捷修改意见标签、3:4 分镜骨架屏。
- **小红书成片预览与素材管理**：拟真小红书笔记预览卡片（3:4 图片轮播、缩略图切换、全屏灯箱放大、一键复制纯文本笔记）与「视觉配图与分镜对照」双栏呈现，支持单图/批量下载、复制提示词及单图补画/重画。

---

## 工作流架构

```text
START
  │
  ▼
┌─────────────────────────────────────────────┐
│  Subgraph: topic_selection                  │
│    plan_topics (结构化生成 5 个爆款选题)      │
│         │                                   │
│         ▼                                   │
│    ⏸️ INTERRUPT: human_select_topic          │
└─────────────────────────────────────────────┘
  │ (Command resume: select_topic)
  ▼
write_draft (LLM SSE 逐字流式撰稿) ◀───────────┐
  │                                           │
  ▼                                           │
⏸️ INTERRUPT: human_review (人工审稿)          │
  │                                           │
  ├── [reject + feedback] ────────────────────┘
  │
  └── [approve]
        │
        ▼
      extract_visuals (提取 3 组视觉分镜)
        │
        ▼
      generate_images (并发受控生成 3:4 竖版配图)
        │
        ▼
       END (工作流完成，支持单槽位补画/重画)
```

---

## 技术栈

| 层级 | 技术选型 |
| --- | --- |
| **前端** | Vue 3 (`<script setup>`), Vite 5, Axios, 自研安全 Markdown/小红书标签渲染器 |
| **后端** | Python 3.10+, FastAPI, Uvicorn, Pydantic v2, structlog |
| **智能体编排** | LangGraph 1.0+ (`StateGraph`, `Subgraph`, `interrupt`, `Command`, `astream_events`), LangChain |
| **模型服务** | 火山引擎 Doubao（文本规划/撰稿/视觉要点提取）、阿里云千问 `Qwen-Image`（3:4 竖版配图） |
| **数据与认证** | PostgreSQL, SQLAlchemy (AsyncIO + asyncpg), `langgraph-checkpoint-postgres` (psycopg3), JWT (`python-jose` + `passlib`/`argon2`) |

---

## 快速开始

### 1. 环境准备
- **Python 3.10+**（建议使用 Conda 或 venv 虚拟环境）
- **Node.js 18+**（用于前端构建与开发服务器）
- **PostgreSQL 14+**（用于用户数据与 LangGraph Checkpointer 持久化）

创建数据库并初始化用户表（LangGraph 所需的 `checkpoints` 相关表会在后端启动时自动创建）：

```bash
psql -U postgres -c "CREATE DATABASE aicontent;"
psql -U postgres -d aicontent -f scripts/init_db.sql
```

### 2. 配置环境变量
在项目根目录创建或编辑 `.env` 文件：

```env
# ============== 应用与安全 ==============
APP_NAME=AI内容运营助手
DEBUG=true
JWT_SECRET_KEY=replace-with-a-strong-random-secret
JWT_EXPIRE_MINUTES=1440

# ============== PostgreSQL 数据库 ==============
DATABASE_URL=postgresql+asyncpg://postgres:your_password@localhost:5432/aicontent
POSTGRES_URI=postgresql://postgres:your_password@localhost:5432/aicontent

# ============== LLM 模型配置（火山引擎 Doubao） ==============
LLM_API_KEY=your_volcengine_api_key
LLM_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
LLM_MODEL=doubao-seed-1-8-251228
LLM_MODEL_FAST=doubao-seed-1-6-flash-250828
LLM_TEMPERATURE=0.7
LLM_TEMPERATURE_FAST=0.7
LLM_TEMPERATURE_EXTRACT=0.4

# ============== 图片生成配置（千问 Qwen-Image） ==============
# 支持 QWEN_API_KEY / DASHSCOPE_API_KEY / IMAGE_API_KEY 任选其一
QWEN_API_KEY=your_qwen_or_dashscope_api_key
# OpenAI 兼容模式示例：https://.../compatible-mode/v1
# DashScope 原生异步模式：https://dashscope.aliyuncs.com/api/v1
IMAGE_BASE_URL=https://dashscope.aliyuncs.com/api/v1
IMAGE_MODEL=qwen-image
IMAGE_SIZE=1140*1472
# 可选：openai / dashscope，不填则根据 IMAGE_BASE_URL 自动判断
IMAGE_API_STYLE=
# 并发上限（避免 3 张图齐发触发 429 限流，默认 2）
IMAGE_MAX_CONCURRENCY=2
# 遇到 429 / 5xx 时的指数退避重试次数（默认 3）
IMAGE_RATE_LIMIT_RETRIES=3
IMAGE_TIMEOUT=300

# ============== 日志配置 ==============
LOG_LEVEL=INFO
LOG_DIR=logs
LOG_CONSOLE=true
LOG_PII_ANONYMIZE=true
```

### 3. 启动后端服务

在项目根目录安装依赖并启动 FastAPI：

```bash
pip install -r requirements.txt

# 方式 1：使用 uvicorn（推荐开发时开启热重载）
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 方式 2：直接运行模块
python -m app.main
```

启动后可访问：
- 后端健康检查：`http://localhost:8000/health`
- Swagger API 文档：`http://localhost:8000/docs`

### 4. 启动前端应用

```bash
cd frontend
npm install

# 开发模式（默认端口 3000，已代理 /api 与 /static 到 localhost:8000）
npm run dev

# 生产构建
npm run build
```

浏览器访问 `http://localhost:3000`，注册/登录后即可进入「红书智创」工作台。

---

## 主要 API 接口

除 `/auth/register`、`/auth/login` 与测试接口 `/image/generate` 外，工作流接口均需在请求头携带 `Authorization: Bearer <access_token>`。

| 模块 | 方法与路径 | 说明 |
| --- | --- | --- |
| **认证** | `POST /api/v1/auth/register` | 用户注册（用户名 ≥ 3 位，密码 ≥ 6 位） |
| **认证** | `POST /api/v1/auth/login` | 用户登录，返回 JWT `access_token` |
| **认证** | `GET /api/v1/auth/me` | 获取当前登录用户信息 |
| **工作流** | `POST /api/v1/workflow/start` | 输入 `topic_direction` 启动工作流并生成 5 个候选选题 |
| **工作流** | `POST /api/v1/workflow/resume/{thread_id}` | 恢复中断工作流（`select_topic` / `approve` / `reject`） |
| **工作流** | `POST /api/v1/workflow/stream/resume/{thread_id}` | SSE 流式恢复工作流（用于 `select_topic` 与 `reject` 场景的逐字撰稿） |
| **工作流** | `GET /api/v1/workflow/state/{thread_id}` | 获取指定线程当前状态快照、中断信息与节点执行指标 |
| **工作流** | `GET /api/v1/workflow/history/{thread_id}` | 获取指定线程的历史检查点记录（最近 20 条） |
| **工作流** | `GET /api/v1/workflow/threads` | 获取当前用户的全部历史工作流列表 |
| **工作流** | `DELETE /api/v1/workflow/threads/{thread_id}` | 删除指定历史工作流及其检查点数据 |
| **工作流** | `POST /api/v1/workflow/threads/{thread_id}/regenerate-image` | 为指定配图槽位补生成或重画单张配图，并持久化回检查点状态 |
| **图片** | `POST /api/v1/image/generate` | 单张配图生成测试接口 |

---

## 项目结构

```text
graph_xiaohongshu/
├── app/                                # FastAPI + LangGraph 后端
│   ├── main.py                         # 应用入口、生命周期管理、路由与静态目录挂载
│   ├── api/v1/
│   │   ├── auth.py                     # JWT 注册、登录与用户信息接口
│   │   ├── workflow.py                 # 工作流启停、SSE 流式恢复、历史管理与单图补画接口
│   │   └── image.py                    # 单张生图连通性测试接口
│   ├── core/
│   │   ├── config.py                   # Pydantic Settings 配置管理
│   │   ├── db.py                       # SQLAlchemy 异步数据库连接
│   │   ├── security.py                 # 密码哈希与 JWT 签发/校验
│   │   ├── logger.py                   # structlog 结构化日志配置
│   │   ├── middleware.py               # 请求日志中间件
│   │   ├── callbacks.py                # LangChain PII 脱敏回调
│   │   └── pii_anonymizer.py           # 敏感信息脱敏工具
│   ├── dependencies/
│   │   └── auth.py                     # 当前用户鉴权依赖
│   ├── graph/
│   │   ├── state.py                    # AgentState 与 NodeMetric 状态定义
│   │   ├── workflow.py                 # 主工作流图组装与 human_review 节点
│   │   ├── utils.py                    # AsyncPostgresSaver Checkpointer 管理
│   │   ├── metrics.py                  # 节点耗时与 Token/图片数追踪器
│   │   ├── subgraphs/
│   │   │   └── topic_selection.py      # 选题规划 + 人工选题子图
│   │   └── nodes/
│   │       ├── planner.py              # 选题规划节点
│   │       ├── writer.py               # 文章流式撰写节点
│   │       └── visualizer.py           # 视觉分镜提取与配图生成节点
│   ├── models/
│   │   └── user.py                     # User ORM 模型
│   └── services/
│       ├── llm_service.py              # 火山引擎 Doubao LLM 服务
│       └── image_service.py            # 千问 Qwen-Image 生图服务（限流并发 + 429 重试）
├── frontend/                           # Vue 3 + Vite 前端工坊
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── main.js
│       ├── App.vue                     # 三栏工作台主控与流式状态管理
│       ├── api.js                      # Axios 鉴权封装、SSE 解析与单图补画 API
│       ├── style.css                   # 全局样式与小红书 Markdown 排版样式
│       ├── styles/tokens.css           # 暖调编辑风设计令牌
│       ├── utils/markdown.js           # 安全 Markdown 渲染、字数统计与纯文本导出
│       └── components/
│           ├── AuthView.vue            # 分屏登录/注册页
│           ├── SidebarPanel.vue        # 历史记录侧边栏（搜索、筛选、删除）
│           ├── WorkflowStepper.vue     # 顶部 5 步工作流进度条
│           ├── TopicInputStage.vue     # Step 0 灵感启动台
│           ├── TopicSelectionStage.vue # Step 1 爆款选题筛选卡片
│           ├── DraftReviewStage.vue    # Step 2 流式审稿与修订指令面板
│           ├── VisualGeneratingStage.vue # Step 3 3:4 分镜与配图加载工坊
│           ├── ResultShowcaseStage.vue # Step 4 小红书预览卡片、分镜对照、灯箱与单图重画
│           ├── TelemetryInspector.vue  # 右侧监控面板（节点指标、流式日志、工作流信息）
│           ├── ConfirmModal.vue        # 删除确认弹窗
│           └── Icon.vue                # 统一线性 SVG 图标集
├── scripts/
│   └── init_db.sql                     # PostgreSQL 初始化脚本
├── static/images/generated/            # 生成的 3:4 小红书配图存储目录
├── logs/                               # 运行日志文件目录
├── requirements.txt                    # Python 依赖清单
└── README.md
```

---

## 注意事项

1. **数据库连通性**：启动后端前请确保 PostgreSQL 已启动，并可用 `python test_db_connection.py` 验证连接。
2. **生图并发上限**：若所用的百炼/MaaS 图片端点并发限制更低（如 1）或更高（如 3），可在 `.env` 中调整 `IMAGE_MAX_CONCURRENCY`。
3. **超时配置**：前端 Axios 超时默认设置为 10 分钟，以适配多张高清 3:4 配图与退避重试场景。

## License

MIT
