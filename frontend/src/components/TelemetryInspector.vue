<template>
  <aside class="inspector" :class="{ open: open }">
    <!-- Inspector Header -->
    <div class="inspector-header">
      <div class="inspector-title">
        <Icon name="activity" :size="15" class="title-icon" />
        <span>执行监控面板</span>
        <span v-if="loading" class="live-indicator">
          <span class="live-dot"></span>
          运行中
        </span>
      </div>
      <button class="close-btn" title="收起监控面板" @click="$emit('close')">
        <Icon name="x" :size="16" />
      </button>
    </div>

    <!-- Segmented Tabs -->
    <div class="inspector-tabs" role="tablist">
      <button
        type="button"
        role="tab"
        class="ins-tab"
        :class="{ active: activeTab === 'metrics' }"
        @click="$emit('update:activeTab', 'metrics')"
      >
        <Icon name="cpu" :size="13" />
        <span>节点指标</span>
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
        <Icon name="terminal" :size="13" />
        <span>流式日志</span>
        <span v-if="streamLogs.length > 0" class="tab-badge tabular-nums">
          {{ streamLogs.length }}
        </span>
      </button>

      <button
        type="button"
        role="tab"
        class="ins-tab"
        :class="{ active: activeTab === 'info' }"
        @click="$emit('update:activeTab', 'info')"
      >
        <Icon name="info" :size="13" />
        <span>工作流</span>
      </button>
    </div>

    <!-- Tab 1: Node Execution Metrics -->
    <div v-show="activeTab === 'metrics'" class="inspector-body">
      <div v-if="nodeMetrics.length === 0" class="ins-empty">
        <Icon name="cpu" :size="26" class="ins-empty-icon" />
        <p>暂无节点执行指标</p>
        <span>启动工作流后，将自动追踪每个 LangGraph 节点的耗时与 Token 消耗</span>
      </div>

      <template v-else>
        <!-- Summary KPI Grid -->
        <div class="kpi-grid">
          <div class="kpi-card">
            <span class="kpi-label">总耗时</span>
            <strong class="kpi-value tabular-nums">{{ formattedTotalDuration }}</strong>
          </div>
          <div class="kpi-card">
            <span class="kpi-label">总 Token</span>
            <strong class="kpi-value accent tabular-nums">{{ totalTokens.toLocaleString() }}</strong>
          </div>
          <div class="kpi-card">
            <span class="kpi-label">执行节点</span>
            <strong class="kpi-value tabular-nums">{{ nodeMetrics.length }}</strong>
          </div>
        </div>

        <!-- Per-Node Breakdown Cards -->
        <div class="section-caption">
          <span>节点明细与耗时分布</span>
          <span class="tabular-nums">{{ nodeMetrics.length }} 条记录</span>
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
                <span class="node-label">{{ getNodeDisplayName(metric.node_name) }}</span>
              </div>
              <span class="node-duration tabular-nums">
                {{ formatDuration(metric.duration_ms) }}
              </span>
            </div>

            <!-- Duration Proportion Bar -->
            <div class="duration-track" :title="`占总耗时 ${getDurationPercent(metric.duration_ms)}%`">
              <div
                class="duration-fill"
                :class="metric.node_name === 'generate_images' ? 'is-image' : 'is-llm'"
                :style="{ width: `${Math.max(4, getDurationPercent(metric.duration_ms))}%` }"
              ></div>
            </div>

            <!-- Node Stats -->
            <div v-if="metric.node_name === 'generate_images'" class="metric-details">
              <div class="detail-pill image-pill tabular-nums">
                <Icon name="image" :size="12" />
                <span>成功生成 {{ metric.image_count || 0 }} 张配图</span>
              </div>
              <span class="share-text tabular-nums">
                耗时占比 {{ getDurationPercent(metric.duration_ms) }}%
              </span>
            </div>

            <div v-else class="metric-token-block">
              <div class="token-numbers tabular-nums">
                <span>输入 <b>{{ (metric.input_tokens || 0).toLocaleString() }}</b></span>
                <span>输出 <b>{{ (metric.output_tokens || 0).toLocaleString() }}</b></span>
                <span class="token-total">总计 <b>{{ (metric.total_tokens || 0).toLocaleString() }}</b></span>
              </div>
              <div
                v-if="(metric.total_tokens || 0) > 0"
                class="token-split-bar"
                title="输入 Token (靛蓝) vs 输出 Token (珊瑚红)"
              >
                <div
                  class="token-in"
                  :style="{ width: `${getInputPercent(metric)}%` }"
                ></div>
                <div
                  class="token-out"
                  :style="{ width: `${100 - getInputPercent(metric)}%` }"
                ></div>
              </div>
            </div>

            <!-- Model & Time Footer -->
            <div v-if="metric.model || metric.start_time" class="metric-foot">
              <span v-if="metric.model" class="model-chip" :title="metric.model">
                {{ metric.model }}
              </span>
              <span v-if="metric.start_time" class="time-stamp tabular-nums">
                {{ formatIsoTime(metric.start_time) }}
              </span>
            </div>
          </div>
        </div>
      </template>
    </div>

    <!-- Tab 2: Graph Stream Logs -->
    <div v-show="activeTab === 'logs'" class="inspector-body logs-body">
      <div class="logs-toolbar">
        <div class="logs-stats tabular-nums">
          <span>事件 <b>{{ streamLogs.length }}</b></span>
          <span>Token <b>{{ tokenCount }}</b></span>
          <span>更新 <b>{{ updateCount }}</b></span>
        </div>

        <div class="logs-controls">
          <button
            type="button"
            class="mini-toggle"
            :class="{ active: mergeTokens }"
            title="将连续的 llm_token 合并成一段，更便于阅读"
            @click="mergeTokens = !mergeTokens"
          >
            {{ mergeTokens ? '已合并Token' : '原始逐条' }}
          </button>
          <button
            v-if="streamLogs.length > 0"
            type="button"
            class="mini-clear"
            @click="$emit('clear-logs')"
          >
            清空
          </button>
        </div>
      </div>

      <div v-if="displayLogs.length === 0" class="term-empty">
        <Icon name="terminal" :size="24" />
        <p>暂无 Graph 流式日志</p>
        <span>执行选题、撰稿或生图时，SSE 实时事件将在此展示</span>
      </div>

      <div v-else ref="logListRef" class="term-list">
        <div
          v-for="(log, idx) in displayLogs"
          :key="idx"
          class="term-row"
          :class="'row-' + log.type"
        >
          <div class="term-row-head">
            <span class="term-time tabular-nums">{{ log.time }}</span>
            <span class="term-badge" :class="'tb-' + log.type">{{ log.type }}</span>
            <span v-if="log.source" class="term-source">{{ log.source }}</span>
            <span v-if="log.mergedCount > 1" class="term-merged tabular-nums">
              ×{{ log.mergedCount }}
            </span>
          </div>

          <div class="term-row-body">
            <div v-if="log.type === 'llm_token'" class="term-token-stream">
              {{ log.content }}
            </div>
            <pre v-else-if="log.data" class="term-json">{{ formatLogData(log.data) }}</pre>
            <span v-else class="term-msg">{{ log.message }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Tab 3: Workflow Metadata -->
    <div v-show="activeTab === 'info'" class="inspector-body">
      <div v-if="!threadId" class="ins-empty">
        <Icon name="layers" :size="26" class="ins-empty-icon" />
        <p>尚未关联工作流线程</p>
        <span>启动新创作或从左侧选择历史记录即可查看线程状态与中断快照</span>
      </div>

      <div v-else class="meta-stack">
        <div class="meta-box">
          <div class="meta-label">Thread ID</div>
          <div class="meta-copy-row">
            <code class="meta-code">{{ threadId }}</code>
            <button type="button" class="copy-small" @click="copyThreadId">
              <Icon :name="copiedId ? 'check' : 'copy'" :size="13" />
            </button>
          </div>
        </div>

        <div class="meta-box">
          <div class="meta-label">当前状态</div>
          <div class="status-row">
            <span class="wf-status-pill" :class="statusClass">
              {{ friendlyStatus }}
            </span>
            <code class="raw-status">{{ workflowStatus || 'unknown' }}</code>
          </div>
        </div>

        <div v-if="topicDirection" class="meta-box">
          <div class="meta-label">主题方向</div>
          <div class="meta-val">{{ topicDirection }}</div>
        </div>

        <div v-if="selectedTopic" class="meta-box">
          <div class="meta-label">已选选题</div>
          <div class="meta-val">{{ selectedTopic }}</div>
        </div>

        <div class="meta-box">
          <div class="meta-label">Human-in-the-Loop 中断信息</div>
          <pre v-if="interruptInfo" class="interrupt-pre">{{ formatInterrupt(interruptInfo) }}</pre>
          <div v-else class="meta-muted">当前无挂起的人工中断节点</div>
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

const mergeTokens = ref(true)
const logListRef = ref(null)
const copiedId = ref(false)

const totalDurationMs = computed(() =>
  props.nodeMetrics.reduce((sum, m) => sum + (m.duration_ms || 0), 0)
)

const formattedTotalDuration = computed(() => formatDuration(totalDurationMs.value))

const totalTokens = computed(() =>
  props.nodeMetrics.reduce((sum, m) => sum + (m.total_tokens || 0), 0)
)

const tokenCount = computed(() =>
  props.streamLogs.filter(l => l.type === 'llm_token').length
)

const updateCount = computed(() =>
  props.streamLogs.filter(l => l.type === 'update').length
)

const displayLogs = computed(() => {
  if (!mergeTokens.value) return props.streamLogs
  const merged = []
  for (const log of props.streamLogs) {
    const prev = merged[merged.length - 1]
    if (log.type === 'llm_token' && prev && prev.type === 'llm_token' && prev.source === log.source) {
      prev.content += log.content
      prev.time = log.time
      prev.mergedCount = (prev.mergedCount || 1) + 1
    } else {
      merged.push({ ...log, mergedCount: 1 })
    }
  }
  return merged
})

watch(
  () => props.streamLogs.length,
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
    started: '已启动',
    initialized: '已初始化',
    topics_generated: '等待人工选题',
    draft_generated: '等待人工审稿',
    visuals_extracted: '视觉要点已提取',
    completed: '工作流已完成',
    error: '执行异常'
  }
  return map[props.workflowStatus] || props.workflowStatus || '未知'
})

const statusClass = computed(() => {
  if (props.workflowStatus === 'completed') return 'is-done'
  if (props.workflowStatus === 'error') return 'is-err'
  return 'is-run'
})

function formatDuration(ms) {
  if (!ms) return '0ms'
  if (ms < 1000) return `${Math.round(ms)}ms`
  return `${(ms / 1000).toFixed(2)}s`
}

function getDurationPercent(ms) {
  if (!totalDurationMs.value || !ms) return 0
  return Math.round((ms / totalDurationMs.value) * 100)
}

function getInputPercent(metric) {
  const total = metric.total_tokens || (metric.input_tokens || 0) + (metric.output_tokens || 0)
  if (!total) return 50
  return Math.min(100, Math.max(0, Math.round(((metric.input_tokens || 0) / total) * 100)))
}

function getNodeDisplayName(nodeName) {
  const nameMap = {
    plan_topics: '选题规划',
    write_draft: '文章写作',
    extract_visuals: '提取配图要点',
    generate_images: '生成配图'
  }
  return nameMap[nodeName] || nodeName
}

function formatIsoTime(iso) {
  if (!iso) return ''
  try {
    const d = new Date(iso)
    if (Number.isNaN(d.getTime())) return ''
    return d.toLocaleTimeString('zh-CN', { hour12: false })
  } catch {
    return ''
  }
}

function formatLogData(data) {
  if (!data) return ''
  try {
    const str = JSON.stringify(data, null, 2)
    return str.length > 900 ? str.slice(0, 900) + '\n... (数据已截断)' : str
  } catch {
    return String(data)
  }
}

function formatInterrupt(info) {
  try {
    return JSON.stringify(info, null, 2)
  } catch {
    return String(info)
  }
}

async function copyThreadId() {
  if (!props.threadId) return
  try {
    await navigator.clipboard.writeText(props.threadId)
    copiedId.value = true
    emit('notify', { text: 'Thread ID 已复制', type: 'success' })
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
  background: var(--bg-surface-warm);
  border-left: 1px solid transparent;
  display: flex;
  flex-direction: column;
  height: 100vh;
  position: sticky;
  top: 0;
  flex-shrink: 0;
  transition: width 0.24s var(--ease-out), border-color 0.2s ease;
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
  font-weight: 700;
  color: var(--ink-primary);
}

.title-icon {
  color: var(--telemetry);
}

.live-indicator {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  font-weight: 600;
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
  width: 30px;
  height: 30px;
  border-radius: 8px;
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
  border-radius: 8px;
  font-size: 12px;
  font-weight: 500;
  color: var(--ink-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  white-space: nowrap;
  cursor: pointer;
  transition: all 0.15s ease;
}

.ins-tab:hover {
  background: var(--bg-muted);
  color: var(--ink-primary);
}

.ins-tab.active {
  background: var(--bg-surface);
  color: var(--ink-primary);
  font-weight: 650;
  box-shadow: var(--shadow-xs);
}

.tab-badge {
  font-size: 10.5px;
  font-weight: 650;
  padding: 1px 6px;
  border-radius: var(--radius-pill);
  background: var(--telemetry-soft);
  color: var(--telemetry);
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
  opacity: 0.7;
}

.ins-empty p {
  font-size: 14px;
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
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: 10px;
  padding: 11px 10px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.kpi-label {
  font-size: 11px;
  color: var(--ink-muted);
}

.kpi-value {
  font-size: 16px;
  font-weight: 700;
  color: var(--ink-primary);
  letter-spacing: -0.01em;
}

.kpi-value.accent {
  color: var(--telemetry);
}

.section-caption {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 12px;
  font-weight: 600;
  color: var(--ink-muted);
  margin-bottom: 10px;
  padding: 0 2px;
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
  border-radius: 12px;
  padding: 13px 14px;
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
  border-radius: 6px;
  background: var(--telemetry-soft);
  color: var(--telemetry);
  font-size: 11px;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.node-label {
  font-size: 13.5px;
  font-weight: 650;
  color: var(--ink-primary);
}

.node-duration {
  font-size: 13px;
  font-weight: 700;
  color: var(--ink-primary);
}

.duration-track {
  height: 5px;
  background: var(--bg-muted);
  border-radius: 999px;
  overflow: hidden;
  margin-bottom: 10px;
}

.duration-fill {
  height: 100%;
  border-radius: 999px;
  transition: width 0.4s var(--ease-out);
}

.duration-fill.is-llm {
  background: linear-gradient(90deg, #6366f1, #4f46e5);
}

.duration-fill.is-image {
  background: linear-gradient(90deg, #ff5e73, #ff2442);
}

.metric-details {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.detail-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 12px;
  font-weight: 600;
  padding: 3px 9px;
  border-radius: var(--radius-pill);
}

.image-pill {
  background: var(--brand-soft);
  color: var(--brand);
}

.share-text {
  font-size: 11.5px;
  color: var(--ink-muted);
}

.metric-token-block {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.token-numbers {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 11.5px;
  color: var(--ink-muted);
}

.token-numbers b {
  color: var(--ink-primary);
  font-weight: 600;
}

.token-total b {
  color: var(--telemetry);
}

.token-split-bar {
  display: flex;
  height: 4px;
  border-radius: 999px;
  overflow: hidden;
  gap: 2px;
}

.token-in {
  background: #6366f1;
}

.token-out {
  background: #ff5e73;
}

.metric-foot {
  margin-top: 9px;
  padding-top: 8px;
  border-top: 1px dashed var(--border-subtle);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.model-chip {
  font-family: var(--font-mono);
  font-size: 10.5px;
  color: var(--ink-secondary);
  background: var(--bg-muted);
  padding: 2px 7px;
  border-radius: 5px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 210px;
}

.time-stamp {
  font-size: 11px;
  color: var(--ink-subtle);
  flex-shrink: 0;
}

/* Logs Tab */
.logs-body {
  display: flex;
  flex-direction: column;
  gap: 10px;
  overflow: hidden;
}

.logs-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}

.logs-stats {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 11.5px;
  color: var(--ink-muted);
}

.logs-stats b {
  color: var(--ink-primary);
  font-weight: 650;
}

.logs-controls {
  display: flex;
  align-items: center;
  gap: 6px;
}

.mini-toggle,
.mini-clear {
  border: 1px solid var(--border-subtle);
  background: var(--bg-surface);
  color: var(--ink-secondary);
  font-size: 11px;
  font-weight: 500;
  padding: 3px 8px;
  border-radius: 6px;
  cursor: pointer;
}

.mini-toggle.active {
  border-color: var(--telemetry-border);
  background: var(--telemetry-soft);
  color: var(--telemetry);
}

.mini-clear:hover {
  border-color: var(--danger-border);
  color: var(--danger);
  background: var(--danger-soft);
}

.term-empty {
  flex: 1;
  background: var(--term-bg);
  color: var(--term-muted);
  border-radius: 12px;
  padding: 40px 18px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
}

.term-empty p {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--term-ink);
}

.term-empty span {
  font-size: 12px;
  line-height: 1.5;
}

.term-list {
  flex: 1;
  overflow-y: auto;
  background: var(--term-bg);
  color: var(--term-ink);
  border-radius: 12px;
  padding: 10px;
  font-family: var(--font-mono);
  font-size: 11.5px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.term-row {
  padding: 8px 9px;
  border-radius: 7px;
  background: var(--term-surface);
  border-left: 2.5px solid #475569;
}

.row-init,
.row-done {
  border-left-color: #10b981;
}

.row-start,
.row-node_start,
.row-node_end {
  border-left-color: #60a5fa;
}

.row-resume,
.row-update {
  border-left-color: #a78bfa;
}

.row-llm_start,
.row-llm_end {
  border-left-color: #f59e0b;
}

.row-llm_token {
  border-left-color: #34d399;
}

.row-error {
  border-left-color: #f87171;
  background: rgba(248, 113, 113, 0.12);
}

.term-row-head {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 5px;
  flex-wrap: wrap;
}

.term-time {
  font-size: 10px;
  color: var(--term-muted);
}

.term-badge {
  font-size: 9.5px;
  font-weight: 700;
  text-transform: uppercase;
  padding: 1px 6px;
  border-radius: 4px;
  background: rgba(255, 255, 255, 0.1);
  color: #e2e8f0;
}

.tb-init,
.tb-done { background: rgba(16, 185, 129, 0.22); color: #6ee7b7; }
.tb-start,
.tb-node_start,
.tb-node_end { background: rgba(96, 165, 250, 0.22); color: #93c5fd; }
.tb-resume,
.tb-update { background: rgba(167, 139, 250, 0.22); color: #c4b5fd; }
.tb-llm_start,
.tb-llm_end { background: rgba(245, 158, 11, 0.22); color: #fcd34d; }
.tb-llm_token { background: rgba(52, 211, 153, 0.22); color: #6ee7b7; }
.tb-error { background: rgba(248, 113, 113, 0.26); color: #fca5a5; }

.term-source {
  font-size: 10px;
  color: var(--term-muted);
  background: rgba(255, 255, 255, 0.06);
  padding: 1px 5px;
  border-radius: 4px;
}

.term-merged {
  margin-left: auto;
  font-size: 10px;
  color: #6ee7b7;
}

.term-token-stream {
  color: #a7f3d0;
  white-space: pre-wrap;
  word-break: break-word;
  line-height: 1.55;
  max-height: 160px;
  overflow-y: auto;
}

.term-json {
  margin: 0;
  padding: 6px 8px;
  background: rgba(0, 0, 0, 0.28);
  border-radius: 5px;
  color: #cbd5e1;
  font-size: 10.5px;
  line-height: 1.5;
  white-space: pre-wrap;
  word-break: break-all;
  max-height: 140px;
  overflow-y: auto;
}

.term-msg {
  color: #cbd5e1;
  word-break: break-word;
}

/* Info Tab */
.meta-stack {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.meta-box {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: 10px;
  padding: 12px 13px;
}

.meta-label {
  font-size: 11px;
  font-weight: 600;
  color: var(--ink-muted);
  text-transform: uppercase;
  letter-spacing: 0.03em;
  margin-bottom: 6px;
}

.meta-copy-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.meta-code {
  flex: 1;
  font-family: var(--font-mono);
  font-size: 11.5px;
  color: var(--ink-primary);
  background: var(--bg-muted);
  padding: 5px 8px;
  border-radius: 6px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.copy-small {
  width: 28px;
  height: 28px;
  border-radius: 6px;
  border: 1px solid var(--border-subtle);
  background: var(--bg-surface-warm);
  color: var(--ink-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  flex-shrink: 0;
}

.copy-small:hover {
  border-color: var(--brand-border);
  color: var(--brand);
}

.status-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}

.wf-status-pill {
  font-size: 12px;
  font-weight: 650;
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

.raw-status {
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--ink-muted);
}

.meta-val {
  font-size: 13.5px;
  font-weight: 500;
  color: var(--ink-primary);
  line-height: 1.5;
}

.meta-muted {
  font-size: 12.5px;
  color: var(--ink-subtle);
}

.interrupt-pre {
  font-family: var(--font-mono);
  font-size: 11px;
  background: var(--term-bg);
  color: #cbd5e1;
  padding: 10px;
  border-radius: 8px;
  overflow-x: auto;
  white-space: pre-wrap;
  word-break: break-all;
  max-height: 220px;
  overflow-y: auto;
}

@media (max-width: 1180px) {
  .inspector {
    position: fixed;
    right: 0;
    top: 0;
    bottom: 0;
    z-index: 45;
    width: min(370px, 92vw) !important;
    transform: translateX(100%);
    transition: transform 0.24s var(--ease-out);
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
