<template>
  <aside class="inspector" :class="{ open: open }">
    <!-- Header -->
    <div class="inspector-header">
      <div class="inspector-title">
        <span>创作概况</span>
        <span v-if="loading" class="live-indicator">
          <span class="live-dot"></span>
          处理中
        </span>
      </div>
      <button class="close-btn" title="收起面板" @click="$emit('close')">
        <Icon name="x" :size="16" />
      </button>
    </div>

    <!-- Clean Tabs -->
    <div class="inspector-tabs" role="tablist">
      <button
        type="button"
        role="tab"
        class="ins-tab"
        :class="{ active: activeTab === 'metrics' }"
        @click="$emit('update:activeTab', 'metrics')"
      >
        <span>耗时统计</span>
        <span v-if="nodeMetrics.length > 0" class="tab-badge tabular-nums">
          {{ nodeMetrics.length }}
        </span>
      </button>

      <button
        type="button"
        role="tab"
        class="ins-tab"
        :class="{ active: activeTab === 'logs' }"
        @click="$emit('update:activeTab', 'logs')"
      >
        <span>过程记录</span>
        <span v-if="friendlyEvents.length > 0" class="tab-badge tabular-nums">
          {{ friendlyEvents.length }}
        </span>
      </button>

      <button
        type="button"
        role="tab"
        class="ins-tab"
        :class="{ active: activeTab === 'info' }"
        @click="$emit('update:activeTab', 'info')"
      >
        <span>笔记档案</span>
      </button>
    </div>

    <!-- Tab 1: Creation Timing Summary -->
    <div v-show="activeTab === 'metrics'" class="inspector-body">
      <div v-if="nodeMetrics.length === 0" class="ins-empty">
        <Icon name="clock" :size="24" class="ins-empty-icon" />
        <p>暂无统计数据</p>
        <span>开始创作后，这里会记录每个环节的完成时间与配图产出情况</span>
      </div>

      <template v-else>
        <!-- Summary KPI Grid -->
        <div class="kpi-grid">
          <div class="kpi-card">
            <span class="kpi-label">总耗时</span>
            <strong class="kpi-value tabular-nums">{{ formattedTotalDuration }}</strong>
          </div>
          <div class="kpi-card">
            <span class="kpi-label">已完成环节</span>
            <strong class="kpi-value tabular-nums">{{ nodeMetrics.length }} 步</strong>
          </div>
          <div class="kpi-card">
            <span class="kpi-label">生成配图</span>
            <strong class="kpi-value accent tabular-nums">{{ generatedImageTotal }} 张</strong>
          </div>
        </div>

        <div class="section-caption">
          <span>各环节耗时分布</span>
          <span class="tabular-nums">共 {{ nodeMetrics.length }} 步</span>
        </div>

        <div class="metric-timeline">
          <div
            v-for="(metric, index) in nodeMetrics"
            :key="index"
            class="metric-card"
          >
            <div class="metric-head">
              <div class="metric-node">
                <span class="node-step tabular-nums">{{ index + 1 }}</span>
                <span class="node-label">{{ getStepDisplayName(metric.node_name) }}</span>
              </div>
              <span class="node-duration tabular-nums">
                {{ formatDuration(metric.duration_ms) }}
              </span>
            </div>

            <div class="duration-track" :title="`占总耗时 ${getDurationPercent(metric.duration_ms)}%`">
              <div
                class="duration-fill"
                :class="metric.node_name === 'generate_images' ? 'is-image' : 'is-text'"
                :style="{ width: `${Math.max(4, getDurationPercent(metric.duration_ms))}%` }"
              ></div>
            </div>

            <div class="metric-foot">
              <span v-if="metric.node_name === 'generate_images'" class="foot-highlight">
                产出 {{ metric.image_count || 0 }} 张竖版配图
              </span>
              <span v-else class="foot-note">
                耗时占比 {{ getDurationPercent(metric.duration_ms) }}%
              </span>

              <span v-if="metric.end_time || metric.start_time" class="time-stamp tabular-nums">
                {{ formatIsoTime(metric.end_time || metric.start_time) }}
              </span>
            </div>
          </div>
        </div>
      </template>
    </div>

    <!-- Tab 2: Clean Editorial Activity Timeline -->
    <div v-show="activeTab === 'logs'" class="inspector-body logs-body">
      <div class="logs-toolbar">
        <span class="logs-summary tabular-nums">共 {{ friendlyEvents.length }} 条动态</span>
        <button
          v-if="streamLogs.length > 0"
          type="button"
          class="mini-clear"
          @click="$emit('clear-logs')"
        >
          清空记录
        </button>
      </div>

      <div v-if="friendlyEvents.length === 0" class="ins-empty">
        <Icon name="file-text" :size="24" class="ins-empty-icon" />
        <p>暂无过程动态</p>
        <span>在选题、撰稿或配图过程中，实时进度会同步记录在这里</span>
      </div>

      <div v-else ref="logListRef" class="activity-list">
        <div
          v-for="(item, idx) in friendlyEvents"
          :key="idx"
          class="activity-item"
          :class="item.tone"
        >
          <span class="activity-dot"></span>
          <div class="activity-content">
            <div class="activity-title">{{ item.title }}</div>
            <div v-if="item.detail" class="activity-detail">{{ item.detail }}</div>
            <div class="activity-time tabular-nums">{{ item.time }}</div>
          </div>
        </div>
      </div>
    </div>

    <!-- Tab 3: Clean Note Profile -->
    <div v-show="activeTab === 'info'" class="inspector-body">
      <div v-if="!threadId" class="ins-empty">
        <Icon name="layers" :size="24" class="ins-empty-icon" />
        <p>当前未选择笔记</p>
        <span>新建创作或点击左侧历史记录即可查看笔记详情</span>
      </div>

      <div v-else class="meta-stack">
        <div class="meta-box">
          <div class="meta-label">当前状态</div>
          <span class="wf-status-pill" :class="statusClass">
            {{ friendlyStatus }}
          </span>
        </div>

        <div v-if="topicDirection" class="meta-box">
          <div class="meta-label">主题方向</div>
          <div class="meta-val">{{ topicDirection }}</div>
        </div>

        <div v-if="selectedTopic" class="meta-box">
          <div class="meta-label">选定标题</div>
          <div class="meta-val">{{ selectedTopic }}</div>
        </div>

        <div class="meta-box">
          <div class="meta-label">当前待办</div>
          <div class="meta-val muted">{{ nextActionText }}</div>
        </div>

        <div class="meta-box">
          <div class="meta-label">记录编号</div>
          <div class="meta-copy-row">
            <span class="meta-id tabular-nums" :title="threadId">{{ shortRecordId }}</span>
            <button type="button" class="copy-small" title="复制完整编号" @click="copyRecordId">
              <Icon :name="copiedId ? 'check' : 'copy'" :size="13" />
            </button>
          </div>
        </div>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'
import Icon from './Icon.vue'

const props = defineProps({
  open: {
    type: Boolean,
    default: false
  },
  activeTab: {
    type: String,
    default: 'metrics'
  },
  loading: {
    type: Boolean,
    default: false
  },
  nodeMetrics: {
    type: Array,
    default: () => []
  },
  streamLogs: {
    type: Array,
    default: () => []
  },
  threadId: {
    type: String,
    default: ''
  },
  workflowStatus: {
    type: String,
    default: ''
  },
  interruptInfo: {
    type: Object,
    default: null
  },
  topicDirection: {
    type: String,
    default: ''
  },
  selectedTopic: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['close', 'update:activeTab', 'clear-logs', 'notify'])

const logListRef = ref(null)
const copiedId = ref(false)

const totalDurationMs = computed(() =>
  props.nodeMetrics.reduce((sum, m) => sum + (m.duration_ms || 0), 0)
)

const formattedTotalDuration = computed(() => formatDuration(totalDurationMs.value))

const generatedImageTotal = computed(() => {
  const imageMetric = [...props.nodeMetrics].reverse().find(m => m.node_name === 'generate_images')
  return imageMetric?.image_count || 0
})

const shortRecordId = computed(() => {
  if (!props.threadId) return ''
  const parts = props.threadId.split('_')
  const tail = parts[parts.length - 1] || props.threadId
  return tail.length > 16 ? `${tail.slice(0, 8)}…${tail.slice(-6)}` : tail
})

const friendlyEvents = computed(() => {
  const result = []
  let tokenBurstActive = false

  for (const log of props.streamLogs) {
    const shortTime = (log.time || '').split('.')[0]

    if (log.type === 'llm_token') {
      if (!tokenBurstActive) {
        tokenBurstActive = true
        result.push({
          title: log.source === 'reject' ? '正在按修改建议重新撰写正文' : '正在实时撰写笔记正文',
          detail: '',
          time: shortTime,
          tone: 'active'
        })
      }
      continue
    }

    tokenBurstActive = false

    if (log.type === 'init' && log.data?.thread_id === 'loading...') {
      result.push({
        title: '开始策划候选标题',
        detail: '',
        time: shortTime,
        tone: 'neutral'
      })
    } else if (log.type === 'resume') {
      const actionMap = {
        select_topic: '已确认标题，准备撰写正文',
        approve: '已确认定稿，开始准备配图',
        reject: '已提交修改建议，准备重新润色'
      }
      result.push({
        title: actionMap[log.data?.action] || '继续下一步创作',
        detail: '',
        time: shortTime,
        tone: 'neutral'
      })
    } else if (log.type === 'update') {
      const node = log.data?.node || ''
      if (node === 'topic_selection' || node === 'plan_topics') {
        const count = log.data?.output?.generated_topics?.length || 0
        result.push({
          title: count > 0 ? `已生成 ${count} 个候选标题` : '候选标题已整理完成',
          detail: '',
          time: shortTime,
          tone: 'success'
        })
      } else if (node === 'extract_visuals') {
        const count = log.data?.output?.visual_points?.length || 0
        result.push({
          title: count > 0 ? `已整理 ${count} 组配图画面方案` : '配图画面方案已就绪',
          detail: '',
          time: shortTime,
          tone: 'neutral'
        })
      } else if (node === 'generate_images') {
        const urls = (log.data?.output?.image_urls || []).filter(Boolean)
        result.push({
          title: `已绘制完成 ${urls.length} 张竖版配图`,
          detail: '',
          time: shortTime,
          tone: 'success'
        })
      }
    } else if (log.type === 'done') {
      const doneTitle =
        log.source === 'start'
          ? '候选标题就绪，等待挑选'
          : log.source === 'approve'
            ? '图文成片已全部完成'
            : '正文初稿完成，等待审阅'
      result.push({
        title: doneTitle,
        detail: '',
        time: shortTime,
        tone: 'success'
      })
    } else if (log.type === 'error') {
      result.push({
        title: '处理过程出现异常',
        detail: log.data?.message || '',
        time: shortTime,
        tone: 'error'
      })
    }
  }
  return result
})

watch(
  () => friendlyEvents.value.length,
  () => {
    if (props.activeTab !== 'logs') return
    nextTick(() => {
      if (logListRef.value) {
        logListRef.value.scrollTop = logListRef.value.scrollHeight
      }
    })
  }
)

const friendlyStatus = computed(() => {
  const map = {
    started: '准备中',
    initialized: '准备中',
    topics_generated: '待挑选标题',
    draft_generated: '待审阅定稿',
    visuals_extracted: '配图制作中',
    completed: '已完成',
    error: '待处理'
  }
  return map[props.workflowStatus] || '进行中'
})

const nextActionText = computed(() => {
  if (props.workflowStatus === 'completed') return '全部创作环节已完成，可直接复制文案或下载配图'
  const action = props.interruptInfo?.action_required
  if (action === 'select_topic') return '请从候选标题中挑选一条进入正文撰写'
  if (action === 'review') return '请审阅当前正文，确认定稿或提出修改意见'
  return '当前暂无待办事项'
})

const statusClass = computed(() => {
  if (props.workflowStatus === 'completed') return 'is-done'
  if (props.workflowStatus === 'error') return 'is-err'
  return 'is-run'
})

function formatDuration(ms) {
  if (!ms) return '0s'
  if (ms < 1000) return '< 1s'
  return `${(ms / 1000).toFixed(1)}s`
}

function getDurationPercent(ms) {
  if (!totalDurationMs.value || !ms) return 0
  return Math.round((ms / totalDurationMs.value) * 100)
}

function getStepDisplayName(nodeName) {
  const nameMap = {
    plan_topics: '标题策划',
    write_draft: '正文撰写',
    extract_visuals: '画面构思',
    generate_images: '配图绘制'
  }
  return nameMap[nodeName] || '内容处理'
}

function formatIsoTime(iso) {
  if (!iso) return ''
  try {
    const d = new Date(iso)
    if (Number.isNaN(d.getTime())) return ''
    return d.toLocaleTimeString('zh-CN', { hour12: false, hour: '2-digit', minute: '2-digit' })
  } catch {
    return ''
  }
}

async function copyRecordId() {
  if (!props.threadId) return
  try {
    await navigator.clipboard.writeText(props.threadId)
    copiedId.value = true
    emit('notify', { text: '记录编号已复制', type: 'success' })
    setTimeout(() => {
      copiedId.value = false
    }, 1800)
  } catch {
    emit('notify', { text: '复制失败', type: 'error' })
  }
}
</script>

<style scoped>
.inspector {
  width: 0;
  overflow: hidden;
  background: var(--bg-surface);
  border-left: 1px solid transparent;
  display: flex;
  flex-direction: column;
  height: 100vh;
  position: sticky;
  top: 0;
  flex-shrink: 0;
  transition: width 0.22s var(--ease-out), border-color 0.2s ease;
  z-index: 25;
}

.inspector.open {
  width: var(--inspector-width);
  border-left-color: var(--border-subtle);
}

.inspector-header {
  height: var(--topbar-height);
  padding: 0 16px;
  border-bottom: 1px solid var(--border-subtle);
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-shrink: 0;
  min-width: var(--inspector-width);
}

.inspector-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  color: var(--ink-primary);
}

.live-indicator {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  font-weight: 500;
  color: var(--brand);
  background: var(--brand-soft);
  padding: 2px 8px;
  border-radius: var(--radius-pill);
}

.live-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--brand);
  animation: pulseDot 1.2s ease-in-out infinite;
}

.close-btn {
  width: 28px;
  height: 28px;
  border-radius: 6px;
  border: none;
  background: transparent;
  color: var(--ink-muted);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

.close-btn:hover {
  background: var(--bg-muted);
  color: var(--ink-primary);
}

/* Tabs */
.inspector-tabs {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 4px;
  padding: 10px 14px;
  border-bottom: 1px solid var(--border-subtle);
  flex-shrink: 0;
  min-width: var(--inspector-width);
}

.ins-tab {
  border: none;
  background: transparent;
  padding: 7px 4px;
  border-radius: 6px;
  font-size: 12.5px;
  font-weight: 500;
  color: var(--ink-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  white-space: nowrap;
  cursor: pointer;
  transition: background 0.15s ease, color 0.15s ease;
}

.ins-tab:hover {
  background: var(--bg-muted);
  color: var(--ink-primary);
}

.ins-tab.active {
  background: var(--bg-muted);
  color: var(--ink-primary);
  font-weight: 600;
}

.tab-badge {
  font-size: 11px;
  font-weight: 600;
  color: var(--ink-muted);
}

.ins-tab.active .tab-badge {
  color: var(--brand);
}

/* Body */
.inspector-body {
  flex: 1;
  overflow-y: auto;
  padding: 16px 14px 20px;
  min-width: var(--inspector-width);
}

.ins-empty {
  text-align: center;
  padding: 48px 18px;
  color: var(--ink-muted);
}

.ins-empty-icon {
  color: var(--ink-subtle);
  margin-bottom: 10px;
}

.ins-empty p {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--ink-secondary);
  margin-bottom: 5px;
}

.ins-empty span {
  font-size: 12px;
  line-height: 1.55;
  display: block;
}

/* KPI Grid */
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  margin-bottom: 18px;
}

.kpi-card {
  background: var(--bg-surface-warm);
  border: 1px solid var(--border-subtle);
  border-radius: 8px;
  padding: 10px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.kpi-label {
  font-size: 11px;
  color: var(--ink-muted);
}

.kpi-value {
  font-size: 15px;
  font-weight: 600;
  color: var(--ink-primary);
}

.kpi-value.accent {
  color: var(--brand);
}

.section-caption {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 12px;
  font-weight: 500;
  color: var(--ink-muted);
  margin-bottom: 10px;
}

/* Metric Timeline */
.metric-timeline {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.metric-card {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: 9px;
  padding: 12px 13px;
}

.metric-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 8px;
}

.metric-node {
  display: flex;
  align-items: center;
  gap: 8px;
}

.node-step {
  width: 20px;
  height: 20px;
  border-radius: 5px;
  background: var(--bg-muted);
  color: var(--ink-secondary);
  font-size: 11px;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.node-label {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--ink-primary);
}

.node-duration {
  font-size: 13px;
  font-weight: 600;
  color: var(--ink-primary);
}

.duration-track {
  height: 4px;
  background: var(--bg-muted);
  border-radius: 999px;
  overflow: hidden;
  margin-bottom: 9px;
}

.duration-fill {
  height: 100%;
  border-radius: 999px;
  transition: width 0.35s var(--ease-out);
}

.duration-fill.is-text {
  background: #6b7280;
}

.duration-fill.is-image {
  background: var(--brand);
}

.metric-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 11.5px;
  color: var(--ink-muted);
}

.foot-highlight {
  color: var(--brand);
  font-weight: 500;
}

.time-stamp {
  color: var(--ink-subtle);
}

/* Activity Timeline */
.logs-body {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.logs-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.logs-summary {
  font-size: 12px;
  color: var(--ink-muted);
}

.mini-clear {
  border: 1px solid var(--border-subtle);
  background: var(--bg-surface);
  color: var(--ink-secondary);
  font-size: 11.5px;
  padding: 3px 9px;
  border-radius: 6px;
  cursor: pointer;
}

.mini-clear:hover {
  border-color: var(--danger-border);
  color: var(--danger);
  background: var(--danger-soft);
}

.activity-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding-left: 6px;
}

.activity-item {
  position: relative;
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--border-subtle);
}

.activity-item:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.activity-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--border-strong);
  margin-top: 6px;
  flex-shrink: 0;
}

.activity-item.success .activity-dot {
  background: var(--success);
}

.activity-item.active .activity-dot {
  background: var(--brand);
}

.activity-item.error .activity-dot {
  background: var(--danger);
}

.activity-content {
  flex: 1;
  min-width: 0;
}

.activity-title {
  font-size: 13px;
  font-weight: 500;
  color: var(--ink-primary);
  line-height: 1.45;
}

.activity-detail {
  margin-top: 3px;
  font-size: 12px;
  color: var(--danger);
  line-height: 1.45;
}

.activity-time {
  margin-top: 3px;
  font-size: 11px;
  color: var(--ink-subtle);
}

/* Info Tab */
.meta-stack {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.meta-box {
  background: var(--bg-surface-warm);
  border: 1px solid var(--border-subtle);
  border-radius: 8px;
  padding: 12px 13px;
}

.meta-label {
  font-size: 11.5px;
  font-weight: 500;
  color: var(--ink-muted);
  margin-bottom: 6px;
}

.meta-val {
  font-size: 13.5px;
  font-weight: 500;
  color: var(--ink-primary);
  line-height: 1.55;
}

.meta-val.muted {
  font-weight: 400;
  font-size: 12.5px;
  color: var(--ink-secondary);
}

.wf-status-pill {
  display: inline-block;
  font-size: 12px;
  font-weight: 600;
  padding: 3px 10px;
  border-radius: var(--radius-pill);
}

.wf-status-pill.is-done {
  background: var(--success-soft);
  color: var(--success);
}

.wf-status-pill.is-run {
  background: var(--brand-soft);
  color: var(--brand);
}

.wf-status-pill.is-err {
  background: var(--danger-soft);
  color: var(--danger);
}

.meta-copy-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.meta-id {
  font-size: 12.5px;
  color: var(--ink-secondary);
}

.copy-small {
  width: 26px;
  height: 26px;
  border-radius: 6px;
  border: 1px solid var(--border-subtle);
  background: var(--bg-surface);
  color: var(--ink-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

.copy-small:hover {
  border-color: var(--brand-border);
  color: var(--brand);
}

@media (max-width: 1180px) {
  .inspector {
    position: fixed;
    right: 0;
    top: 0;
    bottom: 0;
    z-index: 45;
    width: min(350px, 92vw) !important;
    transform: translateX(100%);
    transition: transform 0.22s var(--ease-out);
    box-shadow: var(--shadow-lg);
    border-left: 1px solid var(--border-subtle);
  }

  .inspector.open {
    transform: translateX(0);
  }

  .inspector-header,
  .inspector-tabs,
  .inspector-body {
    min-width: 0;
  }
}
</style>
