<template>
  <div class="review-layout animate-in">
    <!-- Main Draft Paper -->
    <section class="draft-paper surface-card">
      <header class="paper-toolbar">
        <div class="toolbar-left">
          <span v-if="loading" class="status-badge live">
            <span class="pulse-dot"></span>
            <span>AI 实时撰稿中</span>
          </span>
          <span v-else class="status-badge ready">
            <Icon name="edit" :size="12" />
            <span>待人工审校</span>
          </span>

          <span v-if="revisionCount > 0" class="revision-pill tabular-nums">
            第 {{ revisionCount }} 次修订
          </span>

          <span v-if="wordCount > 0" class="word-count tabular-nums">
            约 {{ wordCount }} 字
          </span>
        </div>

        <div class="toolbar-right">
          <div class="view-toggle" role="tablist">
            <button
              type="button"
              class="toggle-btn"
              :class="{ active: viewMode === 'preview' }"
              @click="viewMode = 'preview'"
            >
              排版预览
            </button>
            <button
              type="button"
              class="toggle-btn"
              :class="{ active: viewMode === 'raw' }"
              @click="viewMode = 'raw'"
            >
              Markdown
            </button>
          </div>

          <button
            type="button"
            class="btn btn-secondary btn-sm"
            :disabled="!articleContent"
            @click="copyArticle"
          >
            <Icon :name="copied ? 'check' : 'copy'" :size="14" />
            <span>{{ copied ? '已复制' : '复制正文' }}</span>
          </button>
        </div>
      </header>

      <!-- Waiting for first token -->
      <div v-if="loading && !articleContent" class="writing-placeholder">
        <div class="writing-orb">
          <span class="spinner"></span>
        </div>
        <h3>AI 正在围绕选题构思爆款笔记...</h3>
        <p>采用小红书高互动结构：抓人开头 → 实操干货 → 情绪共鸣与互动结尾</p>
      </div>

      <!-- Article Stream / Rendered Body -->
      <div v-else ref="scrollContainer" class="paper-body">
        <div v-if="viewMode === 'preview'" class="md-body">
          <div v-html="renderedHtml"></div>
          <span v-if="loading" class="typing-cursor"></span>
        </div>
        <pre v-else class="raw-markdown">{{ articleContent }}<span v-if="loading" class="typing-cursor"></span></pre>
      </div>
    </section>

    <!-- Review Decision Panel -->
    <section class="decision-card surface-card">
      <div class="decision-header">
        <div class="decision-title-group">
          <h3>人工审校与修订指令</h3>
          <p>觉得满意可直接通过并自动绘制 3 张配图；若需调整，填写修改建议即可流式重写</p>
        </div>
      </div>

      <div class="quick-chips">
        <span class="chips-label">快捷修改建议：</span>
        <button
          v-for="chip in quickFeedbacks"
          :key="chip"
          type="button"
          class="quick-chip"
          :disabled="loading"
          @click="appendFeedback(chip)"
        >
          + {{ chip }}
        </button>
      </div>

      <textarea
        :value="feedback"
        class="field-textarea feedback-input"
        placeholder="输入你的修改意见（可选），例如：开头用一个小故事切入、增加具体步骤清单、语气更像朋友聊天..."
        :disabled="loading"
        @input="$emit('update:feedback', $event.target.value)"
      ></textarea>

      <div class="decision-actions">
        <button
          type="button"
          class="btn btn-danger-outline"
          :disabled="loading"
          @click="$emit('reject')"
        >
          <Icon name="rotate-ccw" :size="15" />
          <span>{{ feedback.trim() ? '按意见驳回重写' : '驳回重新生成' }}</span>
        </button>

        <button
          type="button"
          class="btn btn-success btn-lg"
          :disabled="loading || !articleContent"
          @click="$emit('approve')"
        >
          <Icon name="check-circle" :size="16" />
          <span>审稿通过 · 生成 3:4 配图</span>
          <Icon name="arrow-right" :size="15" />
        </button>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'
import Icon from './Icon.vue'
import { renderMarkdown, countArticleWords, toPlainXhsText } from '../utils/markdown.js'

const props = defineProps({
  articleContent: {
    type: String,
    default: ''
  },
  feedback: {
    type: String,
    default: ''
  },
  revisionCount: {
    type: Number,
    default: 0
  },
  loading: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:feedback', 'approve', 'reject', 'notify'])

const viewMode = ref('preview') // 'preview' | 'raw'
const copied = ref(false)
const scrollContainer = ref(null)

const quickFeedbacks = [
  '开头更有冲击力',
  '语气更口语化接地气',
  '补充可落地的实操步骤',
  '适当增加Emoji和分段呼吸感',
  '精简篇幅突出重点'
]

const renderedHtml = computed(() => renderMarkdown(props.articleContent))
const wordCount = computed(() => countArticleWords(props.articleContent))

watch(
  () => props.articleContent,
  () => {
    if (!props.loading) return
    nextTick(() => {
      const el = scrollContainer.value
      if (el) {
        const nearBottom = el.scrollHeight - el.scrollTop - el.clientHeight < 140
        if (nearBottom) {
          el.scrollTop = el.scrollHeight
        }
      }
    })
  }
)

function appendFeedback(text) {
  const current = props.feedback.trim()
  const next = current ? `${current}；${text}` : text
  emit('update:feedback', next)
}

async function copyArticle() {
  if (!props.articleContent) return
  try {
    const content = viewMode.value === 'raw' ? props.articleContent : toPlainXhsText(props.articleContent)
    await navigator.clipboard.writeText(content)
    copied.value = true
    emit('notify', { text: '正文已复制到剪贴板', type: 'success' })
    setTimeout(() => {
      copied.value = false
    }, 2000)
  } catch {
    emit('notify', { text: '复制失败，请手动选择复制', type: 'error' })
  }
}
</script>

<style scoped>
.review-layout {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.draft-paper {
  overflow: hidden;
}

.paper-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  padding: 14px 22px;
  border-bottom: 1px solid var(--border-subtle);
  background: var(--bg-surface-warm);
}

.toolbar-left,
.toolbar-right {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: var(--radius-pill);
  font-size: 12px;
  font-weight: 600;
}

.status-badge.live {
  background: var(--brand-soft);
  color: var(--brand);
}

.status-badge.ready {
  background: var(--warning-soft);
  color: var(--warning);
}

.pulse-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--brand);
  animation: pulseDot 1.2s ease-in-out infinite;
}

.revision-pill {
  font-size: 12px;
  font-weight: 600;
  color: var(--telemetry);
  background: var(--telemetry-soft);
  padding: 3px 9px;
  border-radius: var(--radius-pill);
}

.word-count {
  font-size: 12.5px;
  color: var(--ink-muted);
}

.view-toggle {
  display: inline-flex;
  background: var(--bg-muted);
  padding: 3px;
  border-radius: 8px;
}

.toggle-btn {
  border: none;
  background: transparent;
  padding: 5px 11px;
  border-radius: 6px;
  font-size: 12.5px;
  font-weight: 500;
  color: var(--ink-secondary);
  cursor: pointer;
  transition: all 0.15s ease;
}

.toggle-btn.active {
  background: var(--bg-surface);
  color: var(--ink-primary);
  font-weight: 600;
  box-shadow: var(--shadow-xs);
}

.writing-placeholder {
  padding: 64px 24px;
  text-align: center;
}

.writing-orb {
  width: 52px;
  height: 52px;
  border-radius: 16px;
  background: var(--brand-soft);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16px;
}

.writing-placeholder h3 {
  font-size: 17px;
  font-weight: 650;
  color: var(--ink-primary);
  margin-bottom: 6px;
}

.writing-placeholder p {
  font-size: 13.5px;
  color: var(--ink-muted);
}

.paper-body {
  padding: 24px 28px;
  max-height: clamp(280px, 46vh, 440px);
  overflow-y: auto;
}

.raw-markdown {
  font-family: var(--font-mono);
  font-size: 13.5px;
  line-height: 1.75;
  white-space: pre-wrap;
  word-break: break-word;
  color: var(--ink-primary);
}

/* Decision Card */
.decision-card {
  padding: 22px 24px;
}

.decision-header {
  margin-bottom: 14px;
}

.decision-title-group h3 {
  font-size: 15.5px;
  font-weight: 700;
  color: var(--ink-primary);
  margin-bottom: 3px;
}

.decision-title-group p {
  font-size: 13px;
  color: var(--ink-muted);
}

.quick-chips {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 7px;
  margin-bottom: 12px;
}

.chips-label {
  font-size: 12px;
  color: var(--ink-muted);
}

.quick-chip {
  border: 1px solid var(--border-subtle);
  background: var(--bg-surface-warm);
  color: var(--ink-secondary);
  font-size: 12px;
  padding: 4px 10px;
  border-radius: var(--radius-pill);
  cursor: pointer;
  transition: all 0.15s ease;
}

.quick-chip:hover:not(:disabled) {
  border-color: var(--brand-border);
  background: var(--brand-soft);
  color: var(--brand);
}

.feedback-input {
  min-height: 86px;
}

.decision-actions {
  margin-top: 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

@media (max-width: 640px) {
  .paper-body {
    padding: 18px 16px;
  }

  .decision-card {
    padding: 18px 16px;
  }

  .decision-actions {
    flex-direction: column-reverse;
    align-items: stretch;
  }
}
</style>
