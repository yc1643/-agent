<template>
  <section class="visual-stage surface-card animate-in">
    <header class="visual-header">
      <div class="live-badge">
        <span class="pulse-dot"></span>
        <span>AI 视觉工坊运转中</span>
      </div>
      <h2>正在提炼视觉分镜并绘制 3:4 竖版配图</h2>
      <p>千问图像模型正在并行渲染高质感小红书配图，通常需要 30 ~ 90 秒，请耐心等待成片</p>

      <div class="substeps">
        <div class="substep" :class="visualPoints.length > 0 ? 'done' : 'active'">
          <span class="substep-icon">
            <Icon v-if="visualPoints.length > 0" name="check" :size="12" :stroke-width="2.6" />
            <span v-else class="spinner spinner-sm"></span>
          </span>
          <span>1. 提取文章视觉分镜</span>
        </div>
        <span class="substep-line" :class="{ filled: visualPoints.length > 0 }"></span>
        <div class="substep" :class="visualPoints.length > 0 ? 'active' : 'pending'">
          <span class="substep-icon">
            <span v-if="visualPoints.length > 0" class="spinner spinner-sm"></span>
            <Icon v-else name="image" :size="13" />
          </span>
          <span>2. 并行绘制 3:4 小红书配图</span>
        </div>
      </div>
    </header>

    <!-- 3-Column 3:4 Storyboard Cards -->
    <div class="storyboard-grid">
      <div
        v-for="(slot, idx) in storyboardSlots"
        :key="idx"
        class="storyboard-card"
      >
        <div class="canvas-placeholder">
          <div class="canvas-shimmer"></div>
          <div class="canvas-overlay">
            <span class="frame-tag">{{ idx === 0 ? '封面图 · 3:4' : `配图 ${idx + 1} · 3:4` }}</span>
            <div class="canvas-center">
              <span class="spinner"></span>
              <span>{{ slot.status }}</span>
            </div>
          </div>
        </div>
        <div class="frame-caption">
          <div class="frame-label">
            <span class="frame-index tabular-nums">0{{ idx + 1 }}</span>
            <span>{{ idx === 0 ? '封面视觉分镜' : `正文配图分镜 ${idx + 1}` }}</span>
          </div>
          <p class="frame-desc">{{ slot.prompt }}</p>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import Icon from './Icon.vue'

const props = defineProps({
  visualPoints: {
    type: Array,
    default: () => []
  }
})

const storyboardSlots = computed(() => {
  if (props.visualPoints.length > 0) {
    return props.visualPoints.map((point, idx) => ({
      prompt: point,
      status: idx === 0 ? '正在绘制吸睛封面...' : '正在渲染氛围插画...'
    }))
  }
  return [
    {
      prompt: '正在分析笔记核心情绪与卖点，构思高点击首图构图...',
      status: '构思封面视觉...'
    },
    {
      prompt: '正在提炼正文核心干货场景，匹配温暖治愈色调...',
      status: '提炼场景分镜...'
    },
    {
      prompt: '正在规划细节质感与留白层次，优化竖版手机浏览体验...',
      status: '打磨视觉细节...'
    }
  ]
})
</script>

<style scoped>
.visual-stage {
  padding: 28px;
}

.visual-header {
  text-align: center;
  max-width: 600px;
  margin: 0 auto 28px;
}

.live-badge {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 5px 12px;
  border-radius: var(--radius-pill);
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 12px;
  font-weight: 600;
  margin-bottom: 12px;
}

.pulse-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--brand);
  animation: pulseDot 1.2s ease-in-out infinite;
}

.visual-header h2 {
  font-size: 21px;
  font-weight: 700;
  color: var(--ink-primary);
  margin-bottom: 6px;
}

.visual-header p {
  font-size: 13.5px;
  color: var(--ink-muted);
  margin-bottom: 20px;
}

.substeps {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 8px 16px;
  background: var(--bg-surface-warm);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-pill);
  flex-wrap: wrap;
  justify-content: center;
}

.substep {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 12.5px;
  font-weight: 500;
  color: var(--ink-muted);
}

.substep.active {
  color: var(--brand);
  font-weight: 600;
}

.substep.done {
  color: var(--success);
  font-weight: 600;
}

.substep-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.substep-line {
  width: 24px;
  height: 1.5px;
  background: var(--border-default);
}

.substep-line.filled {
  background: var(--success);
}

/* Storyboard Grid */
.storyboard-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.storyboard-card {
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  overflow: hidden;
  background: var(--bg-surface-warm);
  display: flex;
  flex-direction: column;
}

.canvas-placeholder {
  position: relative;
  aspect-ratio: 3 / 4;
  overflow: hidden;
  background: #f1ece4;
}

.canvas-shimmer {
  position: absolute;
  inset: 0;
  background: linear-gradient(110deg, #f3ede5 20%, #fffaf5 45%, #f3ede5 70%);
  background-size: 220% 100%;
  animation: shimmer 1.8s infinite linear;
}

.canvas-overlay {
  position: relative;
  z-index: 1;
  height: 100%;
  padding: 12px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.frame-tag {
  align-self: flex-start;
  font-size: 11px;
  font-weight: 600;
  color: var(--ink-secondary);
  background: rgba(255, 255, 255, 0.88);
  padding: 3px 9px;
  border-radius: var(--radius-pill);
  backdrop-filter: blur(4px);
}

.canvas-center {
  margin: auto;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  font-size: 12.5px;
  font-weight: 500;
  color: var(--ink-secondary);
}

.frame-caption {
  padding: 14px;
  background: var(--bg-surface);
  flex: 1;
}

.frame-label {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 12.5px;
  font-weight: 650;
  color: var(--ink-primary);
  margin-bottom: 6px;
}

.frame-index {
  font-size: 11px;
  padding: 1px 6px;
  border-radius: 5px;
  background: var(--brand-soft);
  color: var(--brand);
}

.frame-desc {
  font-size: 12.5px;
  color: var(--ink-secondary);
  line-height: 1.55;
}

@media (max-width: 780px) {
  .visual-stage {
    padding: 20px 16px;
  }

  .storyboard-grid {
    grid-template-columns: 1fr;
  }

  .canvas-placeholder {
    aspect-ratio: 16 / 10;
  }
}
</style>
