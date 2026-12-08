<template>
  <section class="stage-card surface-card animate-in">
    <header class="stage-header">
      <div>
        <div class="stage-kicker">STEP 02 · 爆款选题筛选</div>
        <h2 class="stage-title">
          {{ loading && topics.length === 0 ? '正在策划高互动爆款选题...' : '挑选一个最打动你的笔记选题' }}
        </h2>
        <p class="stage-desc">
          单击选中候选标题，双击可直接进入 AI 流式撰稿阶段
        </p>
      </div>
      <div v-if="topics.length > 0" class="count-pill tabular-nums">
        {{ topics.length }} 个候选标题
      </div>
    </header>

    <!-- Streaming Raw Text Fallback -->
    <div v-if="loading && streamingText" class="streaming-box">
      <div class="streaming-badge">
        <span class="pulse-dot"></span>
        <span>AI 正在实时构思选题...</span>
      </div>
      <div class="streaming-pre">
        {{ streamingText }}<span class="typing-cursor"></span>
      </div>
    </div>

    <!-- Shimmer Skeleton Loading -->
    <div v-else-if="loading && topics.length === 0" class="skeleton-list">
      <div v-for="n in 5" :key="n" class="skeleton-card">
        <div class="sk-num"></div>
        <div class="sk-lines">
          <div class="sk-line wide"></div>
          <div class="sk-line short"></div>
        </div>
      </div>
      <div class="loading-hint">
        <span class="spinner spinner-sm"></span>
        <span>正在结合小红书爆款公式分析「{{ topicDirection }}」...</span>
      </div>
    </div>

    <!-- Generated Topic Cards -->
    <div v-else class="topic-grid">
      <button
        v-for="(topic, index) in topics"
        :key="index"
        type="button"
        class="topic-option"
        :class="{ selected: selectedTopic === topic }"
        @click="$emit('select', topic)"
        @dblclick="handleDoubleClick(topic)"
      >
        <div class="option-index tabular-nums">
          {{ String(index + 1).padStart(2, '0') }}
        </div>

        <div class="option-body">
          <div class="option-title">{{ topic }}</div>
          <div class="option-meta">
            <span class="meta-chip tabular-nums" :class="{ ideal: topicLength(topic) <= 20 }">
              {{ topicLength(topic) }} 字{{ topicLength(topic) <= 20 ? ' · 黄金标题长度' : '' }}
            </span>
          </div>
        </div>

        <div class="option-radio" :class="{ checked: selectedTopic === topic }">
          <Icon v-if="selectedTopic === topic" name="check" :size="13" :stroke-width="2.8" />
        </div>
      </button>

      <div v-if="loading && topics.length > 0" class="inline-loading">
        <span class="spinner spinner-sm"></span>
        <span>正在补充更多候选选题...</span>
      </div>
    </div>

    <footer class="stage-actions">
      <button class="btn btn-secondary" :disabled="loading" @click="$emit('reset')">
        <Icon name="rotate-ccw" :size="15" />
        <span>重新输入主题</span>
      </button>

      <button
        class="btn btn-primary btn-lg"
        :disabled="!selectedTopic || loading"
        @click="$emit('confirm')"
      >
        <Icon name="sparkles" :size="16" />
        <span>确认选题 · 开始流式撰稿</span>
        <Icon name="arrow-right" :size="15" />
      </button>
    </footer>
  </section>
</template>

<script setup>
import Icon from './Icon.vue'

const props = defineProps({
  topicDirection: {
    type: String,
    default: ''
  },
  topics: {
    type: Array,
    default: () => []
  },
  selectedTopic: {
    type: String,
    default: ''
  },
  streamingText: {
    type: String,
    default: ''
  },
  loading: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['select', 'confirm', 'reset'])

function topicLength(text) {
  return Array.from(String(text || '').trim()).length
}

function handleDoubleClick(topic) {
  if (props.loading) return
  emit('select', topic)
  emit('confirm')
}
</script>

<style scoped>
.stage-card {
  padding: 26px 28px;
}

.stage-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 22px;
}

.stage-kicker {
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.06em;
  color: var(--brand);
  margin-bottom: 6px;
}

.stage-title {
  font-size: 21px;
  font-weight: 700;
  color: var(--ink-primary);
  line-height: 1.35;
  margin-bottom: 4px;
}

.stage-desc {
  font-size: 13.5px;
  color: var(--ink-muted);
}

.count-pill {
  padding: 5px 12px;
  border-radius: var(--radius-pill);
  background: var(--bg-muted);
  color: var(--ink-secondary);
  font-size: 12.5px;
  font-weight: 600;
  flex-shrink: 0;
}

/* Streaming Fallback */
.streaming-box {
  background: var(--bg-surface-warm);
  border: 1px solid var(--brand-border);
  border-radius: var(--radius-md);
  padding: 16px;
}

.streaming-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  font-weight: 600;
  color: var(--brand);
  margin-bottom: 10px;
}

.pulse-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--brand);
  animation: pulseDot 1.3s ease-in-out infinite;
}

.streaming-pre {
  background: var(--bg-surface);
  border-radius: var(--radius-sm);
  padding: 14px;
  white-space: pre-wrap;
  font-size: 14px;
  line-height: 1.75;
  color: var(--ink-primary);
}

/* Skeletons */
.skeleton-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.skeleton-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px 18px;
  border-radius: var(--radius-md);
  border: 1px solid var(--border-subtle);
  background: var(--bg-surface-warm);
}

.sk-num,
.sk-line {
  border-radius: 6px;
  background: linear-gradient(90deg, #ede9e2 25%, #f6f4f0 50%, #ede9e2 75%);
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite linear;
}

.sk-num {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  flex-shrink: 0;
}

.sk-lines {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.sk-line.wide {
  height: 16px;
  width: 72%;
}

.sk-line.short {
  height: 12px;
  width: 28%;
}

.loading-hint {
  margin-top: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  font-size: 13px;
  color: var(--ink-muted);
}

/* Topic Options */
.topic-grid {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.topic-option {
  width: 100%;
  text-align: left;
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 18px;
  background: var(--bg-surface);
  border: 1.5px solid var(--border-subtle);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all 0.18s var(--ease-out);
}

.topic-option:hover {
  border-color: var(--brand-border);
  background: #fffafa;
  transform: translateY(-1px);
  box-shadow: var(--shadow-xs);
}

.topic-option.selected {
  border-color: var(--brand);
  background: var(--brand-soft);
  box-shadow: 0 4px 16px rgba(255, 36, 66, 0.1);
}

.option-index {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: var(--bg-muted);
  color: var(--ink-secondary);
  font-size: 13px;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: all 0.18s ease;
}

.topic-option.selected .option-index {
  background: var(--brand);
  color: #ffffff;
}

.option-body {
  flex: 1;
  min-width: 0;
}

.option-title {
  font-size: 15.5px;
  font-weight: 600;
  color: var(--ink-primary);
  line-height: 1.45;
  margin-bottom: 5px;
}

.option-meta {
  display: flex;
  align-items: center;
  gap: 8px;
}

.meta-chip {
  font-size: 11.5px;
  color: var(--ink-muted);
  background: var(--bg-muted);
  padding: 2px 8px;
  border-radius: var(--radius-pill);
}

.meta-chip.ideal {
  color: var(--success);
  background: var(--success-soft);
}

.topic-option.selected .meta-chip {
  background: rgba(255, 255, 255, 0.85);
}

.option-radio {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  border: 2px solid var(--border-strong);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: all 0.18s ease;
}

.option-radio.checked {
  border-color: var(--brand);
  background: var(--brand);
  color: #ffffff;
}

.inline-loading {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 4px;
  font-size: 13px;
  color: var(--ink-muted);
}

/* Footer */
.stage-actions {
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid var(--border-subtle);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

@media (max-width: 640px) {
  .stage-card {
    padding: 20px 18px;
  }

  .stage-actions {
    flex-direction: column-reverse;
    align-items: stretch;
  }
}
</style>
