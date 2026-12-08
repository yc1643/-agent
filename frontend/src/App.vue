<template>
  <!-- Auth Page -->
  <AuthView
    v-if="!isLoggedIn"
    :loading="authLoading"
    :error="authError"
    @submit="handleAuth"
    @clear-error="authError = ''"
  />

  <!-- Main Studio Layout -->
  <div v-else class="studio-shell">
    <!-- Mobile Backdrop -->
    <div
      v-if="mobileSidebarOpen || (inspectorOpen && isNarrowViewport)"
      class="drawer-backdrop"
      @click="closeDrawers"
    ></div>

    <!-- Left History Sidebar -->
    <SidebarPanel
      :open="sidebarOpen"
      :mobile-open="mobileSidebarOpen"
      :threads="threadList"
      :active-thread-id="threadId"
      :loading="loadingThreads"
      :username="currentUsername"
      @toggle="toggleSidebar"
      @new-workflow="handleNewWorkflow"
      @select-thread="handleSwitchThread"
      @delete-thread="requestDeleteThread"
      @refresh="fetchThreadList"
      @logout="handleLogout"
    />

    <!-- Center Creative Workspace -->
    <div class="workspace-column">
      <!-- Sticky Top Studio Bar -->
      <header class="studio-topbar">
        <div class="topbar-left">
          <button
            class="mobile-menu-btn"
            title="历史记录"
            @click="mobileSidebarOpen = !mobileSidebarOpen"
          >
            <Icon name="panel-left" :size="18" />
          </button>
          <WorkflowStepper :current-step="currentStep" />
        </div>

        <div class="topbar-right">
          <!-- Compact Live Telemetry Summary Pill -->
          <button
            v-if="nodeMetrics.length > 0 || streamLogs.length > 0 || threadId"
            type="button"
            class="telemetry-pill"
            :class="{ active: inspectorOpen }"
            title="切换右侧执行监控与流式日志面板"
            @click="toggleInspector()"
          >
            <span v-if="loading" class="pill-live-dot"></span>
            <Icon v-else name="activity" :size="14" class="pill-icon" />

            <template v-if="nodeMetrics.length > 0">
              <span class="pill-metric tabular-nums">{{ totalDuration }}</span>
              <span class="pill-sep">·</span>
              <span class="pill-metric tabular-nums">{{ totalTokens.toLocaleString() }} tok</span>
              <span class="pill-sep">·</span>
              <span class="pill-metric tabular-nums">{{ nodeMetrics.length }} 节点</span>
            </template>
            <span v-else class="pill-metric">监控面板</span>
          </button>

          <button
            type="button"
            class="inspector-toggle-btn"
            :class="{ active: inspectorOpen }"
            :title="inspectorOpen ? '收起监控面板' : '展开监控面板'"
            @click="toggleInspector()"
          >
            <Icon name="panel-right" :size="17" />
          </button>
        </div>
      </header>

      <!-- Scrollable Creative Canvas -->
      <main class="workspace-canvas">
        <div class="canvas-inner" :class="{ wide: currentStep === 4 }">
          <!-- Context Breadcrumb Strip (visible for Steps 1..4) -->
          <div v-if="currentStep > 0 && (topicDirection || selectedTopic)" class="context-strip animate-in">
            <div v-if="topicDirection" class="ctx-item">
              <span class="ctx-label">主题方向</span>
              <span class="ctx-tag">{{ topicDirection }}</span>
            </div>
            <span v-if="topicDirection && selectedTopic" class="ctx-divider">/</span>
            <div v-if="selectedTopic" class="ctx-item grow">
              <span class="ctx-label">当前选题</span>
              <span class="ctx-topic">{{ selectedTopic }}</span>
            </div>
          </div>

          <!-- Step 0: Topic Input Launchpad -->
          <TopicInputStage
            v-if="currentStep === 0"
            v-model="topicDirection"
            :loading="loading"
            @start="handleStart"
          />

          <!-- Step 1: Select Topic -->
          <TopicSelectionStage
            v-else-if="currentStep === 1"
            :topic-direction="topicDirection"
            :topics="generatedTopics"
            :selected-topic="selectedTopic"
            :streaming-text="streamingTopicsText"
            :loading="loading"
            @select="selectedTopic = $event"
            @confirm="handleSelectTopic"
            @reset="handleReset"
          />

          <!-- Step 2: Draft Review -->
          <DraftReviewStage
            v-else-if="currentStep === 2"
            :article-content="articleContent"
            v-model:feedback="feedback"
            :revision-count="revisionCount"
            :loading="loading"
            @approve="handleApprove"
            @reject="handleReject"
            @notify="handleNotify"
          />

          <!-- Step 3: Visual Generation -->
          <VisualGeneratingStage
            v-else-if="currentStep === 3"
            :visual-points="visualPoints"
          />

          <!-- Step 4: Final Showcase -->
          <ResultShowcaseStage
            v-else-if="currentStep === 4"
            :selected-topic="selectedTopic"
            :article-content="articleContent"
            :image-urls="imageUrls"
            :visual-points="visualPoints"
            :username="currentUsername"
            :workflow-error="workflowError"
            :regenerating-indices="regeneratingImageIndices"
            @reset="handleReset"
            @regenerate-image="handleRegenerateImage"
            @notify="handleNotify"
          />
        </div>
      </main>
    </div>

    <!-- Right Collapsible Telemetry & Stream Log Inspector -->
    <TelemetryInspector
      :open="inspectorOpen"
      v-model:active-tab="inspectorTab"
      :loading="loading"
      :node-metrics="nodeMetrics"
      :stream-logs="streamLogs"
      :thread-id="threadId"
      :workflow-status="workflowStatus"
      :interrupt-info="interruptInfo"
      :topic-direction="topicDirection"
      :selected-topic="selectedTopic"
      @close="closeInspector"
      @clear-logs="clearStreamLogs"
      @notify="handleNotify"
    />

    <!-- Floating Toast Notification -->
    <Transition name="toast-slide">
      <div v-if="message" class="toast-float" :class="`toast-${messageType}`" role="status">
        <Icon
          :name="messageType === 'error' ? 'alert' : (messageType === 'success' ? 'check-circle' : 'info')"
          :size="16"
        />
        <span>{{ message }}</span>
        <button class="toast-close" @click="message = ''">
          <Icon name="x" :size="14" />
        </button>
      </div>
    </Transition>

    <!-- Delete Confirmation Modal -->
    <ConfirmModal
      :visible="!!pendingDeleteThread"
      title="删除历史创作记录？"
      :description="`确定要删除「${pendingDeleteThread?.topic_direction || '未命名主题'}」吗？删除后该线程的工作流状态与图文记录将无法恢复。`"
      @cancel="pendingDeleteThread = null"
      @confirm="confirmDeleteThread"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import {
  getWorkflowState,
  getAllThreads,
  deleteThread,
  regenerateWorkflowImage,
  streamStartWorkflow,
  streamSelectTopic,
  streamApproveArticle,
  streamRejectArticle,
  login,
  register,
  logout,
  isLoggedIn as checkLoggedIn,
  getCurrentUser
} from './api.js'

import Icon from './components/Icon.vue'
import AuthView from './components/AuthView.vue'
import SidebarPanel from './components/SidebarPanel.vue'
import WorkflowStepper from './components/WorkflowStepper.vue'
import TopicInputStage from './components/TopicInputStage.vue'
import TopicSelectionStage from './components/TopicSelectionStage.vue'
import DraftReviewStage from './components/DraftReviewStage.vue'
import VisualGeneratingStage from './components/VisualGeneratingStage.vue'
import ResultShowcaseStage from './components/ResultShowcaseStage.vue'
import TelemetryInspector from './components/TelemetryInspector.vue'
import ConfirmModal from './components/ConfirmModal.vue'

// ============== Authentication State ==============
const isLoggedIn = ref(false)
const authLoading = ref(false)
const authError = ref('')
const currentUsername = ref('')

async function checkAuth() {
  if (checkLoggedIn()) {
    try {
      const user = await getCurrentUser()
      currentUsername.value = user.username
      isLoggedIn.value = true
    } catch {
      isLoggedIn.value = false
    }
  }
}

async function handleAuth({ isLoginMode, username, password }) {
  authError.value = ''
  authLoading.value = true

  try {
    if (isLoginMode) {
      await login(username, password)
    } else {
      await register(username, password)
      await login(username, password)
    }
    const user = await getCurrentUser()
    currentUsername.value = user.username
    isLoggedIn.value = true
  } catch (e) {
    authError.value = e.response?.data?.detail || e.message || '操作失败，请检查账号密码'
  } finally {
    authLoading.value = false
  }
}

function handleLogout() {
  logout()
  isLoggedIn.value = false
  currentUsername.value = ''
  handleReset()
  threadList.value = []
}

function onAuthLogout() {
  isLoggedIn.value = false
  currentUsername.value = ''
}

// ============== Layout & Drawer State ==============
const sidebarOpen = ref(true)
const mobileSidebarOpen = ref(false)
const inspectorOpen = ref(false)
const inspectorTab = ref('metrics')
const userDismissedInspector = ref(false)
const viewportWidth = ref(typeof window !== 'undefined' ? window.innerWidth : 1440)
const isNarrowViewport = computed(() => viewportWidth.value <= 1180)

function handleResize() {
  viewportWidth.value = window.innerWidth
  if (window.innerWidth > 900) {
    mobileSidebarOpen.value = false
  }
}

function toggleSidebar() {
  if (viewportWidth.value <= 900) {
    mobileSidebarOpen.value = !mobileSidebarOpen.value
  } else {
    sidebarOpen.value = !sidebarOpen.value
  }
}

function toggleInspector(tab) {
  if (tab) inspectorTab.value = tab
  inspectorOpen.value = !inspectorOpen.value
  if (!inspectorOpen.value) {
    userDismissedInspector.value = true
  }
}

function closeInspector() {
  inspectorOpen.value = false
  userDismissedInspector.value = true
}

function closeDrawers() {
  mobileSidebarOpen.value = false
  if (isNarrowViewport.value) {
    inspectorOpen.value = false
  }
}

function maybeAutoOpenInspector() {
  if (!userDismissedInspector.value && viewportWidth.value >= 1220) {
    inspectorOpen.value = true
  }
}

onMounted(() => {
  checkAuth()
  window.addEventListener('auth:logout', onAuthLogout)
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('auth:logout', onAuthLogout)
  window.removeEventListener('resize', handleResize)
})

watch(isLoggedIn, (val) => {
  if (val) {
    fetchThreadList()
  }
})

// ============== History Threads ==============
const loadingThreads = ref(false)
const threadList = ref([])
const pendingDeleteThread = ref(null)

// ============== Stream Logs ==============
const streamLogs = ref([])

function addStreamLog(type, data, source = '') {
  const now = new Date()
  const time = now.toLocaleTimeString('zh-CN', {
    hour12: false,
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    fractionalSecondDigits: 3
  })

  const log = {
    type,
    time,
    source,
    ...(type === 'llm_token' ? { content: data } : { data, message: getLogMessage(type, data) })
  }

  streamLogs.value.push(log)
  if (streamLogs.value.length > 500) {
    streamLogs.value = streamLogs.value.slice(-400)
  }
}

function getLogMessage(type, data) {
  const messages = {
    init: `工作流初始化 - Thread ID: ${data?.thread_id || ''}`,
    start: `开始执行 - 模式: ${data?.stream_mode || ''}`,
    resume: `恢复工作流 - 操作: ${data?.action || ''}`,
    update: `节点更新 - ${data?.node || ''}`,
    state: '状态快照更新',
    node_start: `节点开始 - ${data?.node || ''}`,
    node_end: `节点结束 - ${data?.node || ''}`,
    llm_start: `LLM 开始调用 - ${data?.model || ''}`,
    llm_end: 'LLM 调用结束',
    done: `执行完成 - 状态: ${data?.status || ''}`,
    error: `错误: ${data?.message || data || ''}`
  }
  return messages[type] || type
}

function clearStreamLogs() {
  streamLogs.value = []
}

// ============== Workflow State ==============
const currentStep = ref(0)
const loading = ref(false)
const message = ref('')
const messageType = ref('info')
let toastTimer = null

const threadId = ref('')
const workflowStatus = ref('')
const interruptInfo = ref(null)

const topicDirection = ref('')
const generatedTopics = ref([])
const selectedTopic = ref('')
const streamingTopicsText = ref('')
const articleContent = ref('')
const feedback = ref('')
const revisionCount = ref(0)
const workflowError = ref('')
const imageUrls = ref([])
const visualPoints = ref([])
const nodeMetrics = ref([])
const regeneratingImageIndices = ref([])

const totalDuration = computed(() => {
  const total = nodeMetrics.value.reduce((sum, m) => sum + (m.duration_ms || 0), 0)
  return formatDuration(total)
})

const totalTokens = computed(() => {
  return nodeMetrics.value.reduce((sum, m) => sum + (m.total_tokens || 0), 0)
})

function formatDuration(ms) {
  if (!ms) return '0ms'
  if (ms < 1000) return `${Math.round(ms)}ms`
  return `${(ms / 1000).toFixed(2)}s`
}

function showMessage(msg, type = 'info') {
  message.value = msg
  messageType.value = type
  if (toastTimer) clearTimeout(toastTimer)
  toastTimer = setTimeout(() => {
    message.value = ''
  }, 4200)
}

function handleNotify({ text, type = 'info' }) {
  showMessage(text, type)
}

function normalizeMetrics(raw) {
  if (!Array.isArray(raw)) return []
  return raw.map(m => ({
    node_name: m.node_name || '',
    duration_ms: m.duration_ms || 0,
    input_tokens: m.input_tokens || 0,
    output_tokens: m.output_tokens || 0,
    total_tokens: m.total_tokens || 0,
    start_time: m.start_time || '',
    end_time: m.end_time || '',
    model: m.model || '',
    image_count: m.image_count || 0
  }))
}

// ============== Workflow Operations ==============
async function handleStart() {
  if (!topicDirection.value.trim()) return

  loading.value = true
  message.value = ''
  generatedTopics.value = []
  selectedTopic.value = ''
  streamingTopicsText.value = ''
  workflowError.value = ''
  revisionCount.value = 0
  currentStep.value = 1

  try {
    await streamStartWorkflow(topicDirection.value, {
      onInit: (data) => {
        threadId.value = data.thread_id
        addStreamLog('init', data, 'start')
      },
      onStart: (data) => {
        addStreamLog('start', data, 'start')
      },
      onNodeStart: (data) => {
        addStreamLog('node_start', data, 'start')
      },
      onNodeEnd: (data) => {
        addStreamLog('node_end', data, 'start')
        if (data.metrics) {
          nodeMetrics.value = [...nodeMetrics.value, data.metrics]
        }
      },
      onLlmStart: (data) => {
        addStreamLog('llm_start', data, 'start')
      },
      onLlmToken: (content) => {
        addStreamLog('llm_token', content, 'start')
      },
      onLlmEnd: (data) => {
        addStreamLog('llm_end', data, 'start')
      },
      onUpdate: (node, output) => {
        addStreamLog('update', { node, output }, 'start')
        if (node === 'topic_selection' || node === 'plan_topics' || node.includes('plan_topics')) {
          if (output.generated_topics?.length > 0) {
            generatedTopics.value = output.generated_topics
          }
        }
        if (output.node_metrics) {
          nodeMetrics.value = normalizeMetrics(output.node_metrics)
        }
      },
      onState: (data) => {
        addStreamLog('state', data, 'start')
      },
      onDone: (data) => {
        addStreamLog('done', data, 'start')
        workflowStatus.value = data.status
        interruptInfo.value = data.interrupt_info

        if (data.interrupt_info?.options?.length > 0 && generatedTopics.value.length === 0) {
          generatedTopics.value = data.interrupt_info.options
        }
        if (data.values?.generated_topics?.length > 0) {
          generatedTopics.value = data.values.generated_topics
        }
        if (data.values?.node_metrics) {
          nodeMetrics.value = normalizeMetrics(data.values.node_metrics)
        }
        streamingTopicsText.value = ''
        loading.value = false
        showMessage('爆款选题已生成，请选择一个继续创作', 'success')
        fetchThreadList()
        maybeAutoOpenInspector()
      },
      onError: (errorMsg) => {
        addStreamLog('error', { message: errorMsg }, 'start')
        loading.value = false
        streamingTopicsText.value = ''
        currentStep.value = 0
        showMessage(`启动失败: ${errorMsg}`, 'error')
      }
    }, 'updates')
  } catch (error) {
    loading.value = false
    streamingTopicsText.value = ''
    currentStep.value = 0
    showMessage(`启动失败: ${error.message}`, 'error')
  }
}

async function handleSelectTopic() {
  if (!selectedTopic.value) return

  loading.value = true
  currentStep.value = 2
  articleContent.value = ''

  try {
    await streamSelectTopic(threadId.value, selectedTopic.value, {
      onResume: (data) => addStreamLog('resume', data, 'select_topic'),
      onStart: (data) => addStreamLog('start', data, 'select_topic'),
      onNodeStart: (data) => addStreamLog('node_start', data, 'select_topic'),
      onNodeEnd: (data) => addStreamLog('node_end', data, 'select_topic'),
      onLlmStart: (data) => addStreamLog('llm_start', data, 'select_topic'),
      onLlmToken: (content) => {
        articleContent.value += content
        addStreamLog('llm_token', content, 'select_topic')
      },
      onLlmEnd: (data) => addStreamLog('llm_end', data, 'select_topic'),
      onUpdate: (node, output) => {
        addStreamLog('update', { node, output }, 'select_topic')
        if (node === 'write_draft' && output.article_content) {
          articleContent.value = output.article_content
        }
        if (output.node_metrics) {
          nodeMetrics.value = normalizeMetrics(output.node_metrics)
        }
      },
      onDone: (data) => {
        addStreamLog('done', data, 'select_topic')
        workflowStatus.value = data.status
        interruptInfo.value = data.interrupt_info
        if (data.values?.article_content) {
          articleContent.value = data.values.article_content
        }
        if (typeof data.values?.revision_count === 'number') {
          revisionCount.value = data.values.revision_count
        }
        if (data.values?.node_metrics) {
          nodeMetrics.value = normalizeMetrics(data.values.node_metrics)
        }
        loading.value = false
        showMessage('文章草稿已生成，请审校', 'success')
        fetchThreadList()
      },
      onError: (errorMsg) => {
        addStreamLog('error', { message: errorMsg }, 'select_topic')
        loading.value = false
        currentStep.value = 1
        showMessage(`操作失败: ${errorMsg}`, 'error')
      }
    })
  } catch (error) {
    loading.value = false
    currentStep.value = 1
    showMessage(`操作失败: ${error.message}`, 'error')
  }
}

async function handleApprove() {
  loading.value = true
  currentStep.value = 3
  visualPoints.value = []
  imageUrls.value = []

  try {
    await streamApproveArticle(threadId.value, {
      onResume: (data) => addStreamLog('resume', data, 'approve'),
      onStart: (data) => addStreamLog('start', data, 'approve'),
      onUpdate: (node, output) => {
        addStreamLog('update', { node, output }, 'approve')
        if (output.visual_points) {
          visualPoints.value = output.visual_points
        }
        if (output.image_urls) {
          imageUrls.value = output.image_urls
        }
        if (output.node_metrics) {
          nodeMetrics.value = normalizeMetrics(output.node_metrics)
        }
      },
      onDone: (data) => {
        addStreamLog('done', data, 'approve')
        workflowStatus.value = data.status
        interruptInfo.value = data.interrupt_info || null
        if (data.is_completed) {
          articleContent.value = data.values?.article_content || articleContent.value
          imageUrls.value = data.values?.image_urls || []
          visualPoints.value = data.values?.visual_points || []
          workflowError.value = data.values?.error || ''
          if (data.values?.node_metrics) {
            nodeMetrics.value = normalizeMetrics(data.values.node_metrics)
          }
          currentStep.value = 4
          if (workflowError.value) {
            showMessage(workflowError.value, 'info')
          } else {
            showMessage('小红书笔记与配图已全部生成！', 'success')
          }
          fetchThreadList()
          maybeAutoOpenInspector()
        }
        loading.value = false
      },
      onError: (errorMsg) => {
        addStreamLog('error', { message: errorMsg }, 'approve')
        loading.value = false
        currentStep.value = 2
        showMessage(`操作失败: ${errorMsg}`, 'error')
      }
    }, 'updates')
  } catch (error) {
    loading.value = false
    currentStep.value = 2
    showMessage(`操作失败: ${error.message}`, 'error')
  }
}

async function handleReject() {
  loading.value = true
  articleContent.value = ''
  const currentFeedback = feedback.value
  feedback.value = ''

  try {
    await streamRejectArticle(threadId.value, currentFeedback, {
      onResume: (data) => addStreamLog('resume', data, 'reject'),
      onStart: (data) => addStreamLog('start', data, 'reject'),
      onNodeStart: (data) => addStreamLog('node_start', data, 'reject'),
      onNodeEnd: (data) => addStreamLog('node_end', data, 'reject'),
      onLlmStart: (data) => addStreamLog('llm_start', data, 'reject'),
      onLlmToken: (content) => {
        articleContent.value += content
        addStreamLog('llm_token', content, 'reject')
      },
      onLlmEnd: (data) => addStreamLog('llm_end', data, 'reject'),
      onUpdate: (node, output) => {
        addStreamLog('update', { node, output }, 'reject')
        if (node === 'write_draft' && output.article_content) {
          articleContent.value = output.article_content
        }
        if (output.node_metrics) {
          nodeMetrics.value = normalizeMetrics(output.node_metrics)
        }
      },
      onDone: (data) => {
        addStreamLog('done', data, 'reject')
        workflowStatus.value = data.status
        interruptInfo.value = data.interrupt_info
        if (data.values?.article_content) {
          articleContent.value = data.values.article_content
        }
        if (typeof data.values?.revision_count === 'number') {
          revisionCount.value = data.values.revision_count
        }
        if (data.values?.node_metrics) {
          nodeMetrics.value = normalizeMetrics(data.values.node_metrics)
        }
        loading.value = false
        showMessage('文章已按意见重写，请重新审校', 'info')
      },
      onError: (errorMsg) => {
        addStreamLog('error', { message: errorMsg }, 'reject')
        loading.value = false
        showMessage(`操作失败: ${errorMsg}`, 'error')
      }
    })
  } catch (error) {
    loading.value = false
    showMessage(`操作失败: ${error.message}`, 'error')
  }
}

function handleReset() {
  currentStep.value = 0
  threadId.value = ''
  workflowStatus.value = ''
  interruptInfo.value = null
  topicDirection.value = ''
  generatedTopics.value = []
  selectedTopic.value = ''
  streamingTopicsText.value = ''
  articleContent.value = ''
  feedback.value = ''
  revisionCount.value = 0
  workflowError.value = ''
  imageUrls.value = []
  visualPoints.value = []
  nodeMetrics.value = []
  regeneratingImageIndices.value = []
  message.value = ''
  streamLogs.value = []
  inspectorOpen.value = false
}

function handleNewWorkflow() {
  handleReset()
  mobileSidebarOpen.value = false
  fetchThreadList()
}

async function fetchThreadList() {
  loadingThreads.value = true
  try {
    const result = await getAllThreads()
    threadList.value = result.threads || []
  } catch (error) {
    console.error('获取历史记录失败:', error)
  } finally {
    loadingThreads.value = false
  }
}

async function handleSwitchThread(targetThreadId) {
  mobileSidebarOpen.value = false
  if (targetThreadId === threadId.value) return

  loading.value = true
  message.value = ''

  try {
    const state = await getWorkflowState(targetThreadId)

    threadId.value = targetThreadId
    workflowStatus.value = state.status
    interruptInfo.value = state.interrupt_info

    const values = state.values || {}
    topicDirection.value = values.topic_direction || ''
    generatedTopics.value = values.generated_topics || []
    selectedTopic.value = values.selected_topic || ''
    articleContent.value = values.article_content || ''
    imageUrls.value = values.image_urls || []
    visualPoints.value = values.visual_points || []
    revisionCount.value = values.revision_count || 0
    workflowError.value = values.error || ''
    feedback.value = ''
    streamingTopicsText.value = ''
    streamLogs.value = []

    const rawMetrics = state.node_metrics || values.node_metrics || []
    nodeMetrics.value = normalizeMetrics(rawMetrics)

    currentStep.value = determineCurrentStep(state)
    if (nodeMetrics.value.length > 0) {
      maybeAutoOpenInspector()
    }
    showMessage('已切换到历史创作记录', 'success')
  } catch (error) {
    showMessage(`切换失败: ${error.response?.data?.detail || error.message}`, 'error')
  } finally {
    loading.value = false
  }
}

function determineCurrentStep(state) {
  const values = state.values || {}
  const info = state.interrupt_info
  if (state.is_completed) return 4
  if (info) {
    if (info.action_required === 'select_topic') return 1
    if (info.action_required === 'review') return 2
  }
  if (values.image_urls && values.image_urls.some(Boolean)) return 4
  if (values.article_content) return 2
  if (values.generated_topics && values.generated_topics.length > 0) return 1
  return 0
}

async function handleRegenerateImage({ index, prompt }) {
  if (regeneratingImageIndices.value.includes(index)) return
  const targetPrompt = (prompt || visualPoints.value[index] || '').trim()
  if (!targetPrompt) {
    showMessage('缺少该分镜的视觉描述，无法生成配图', 'error')
    return
  }

  regeneratingImageIndices.value = [...regeneratingImageIndices.value, index]
  showMessage(`正在绘制${index === 0 ? '封面图' : `配图 ${index + 1}`}，预计耗时 30~80 秒...`, 'info')

  try {
    const res = await regenerateWorkflowImage(threadId.value, index, targetPrompt)
    if (res.success && res.url) {
      if (Array.isArray(res.image_urls) && res.image_urls.length > 0) {
        imageUrls.value = res.image_urls
      } else {
        const slotCount = Math.max(imageUrls.value.length, visualPoints.value.length, index + 1)
        const nextUrls = Array.from({ length: slotCount }, (_, i) => imageUrls.value[i] || '')
        nextUrls[index] = res.url
        imageUrls.value = nextUrls
      }

      if (typeof res.error === 'string') {
        workflowError.value = res.error
      } else {
        const filled = imageUrls.value.filter(Boolean).length
        workflowError.value = filled >= visualPoints.value.length ? '' : workflowError.value
      }

      if (Array.isArray(res.node_metrics) && res.node_metrics.length > 0) {
        nodeMetrics.value = normalizeMetrics(res.node_metrics)
      }

      showMessage(
        `${index === 0 ? '封面图' : `配图 ${index + 1}`}已生成${res.persisted ? '并保存' : '（重启后端后可持久化保存）'}`,
        'success'
      )
    } else {
      showMessage(`${index === 0 ? '封面图' : `配图 ${index + 1}`}生成失败，请稍后重试`, 'error')
    }
  } catch (error) {
    showMessage(`补生成失败: ${error.response?.data?.detail || error.message}`, 'error')
  } finally {
    regeneratingImageIndices.value = regeneratingImageIndices.value.filter(i => i !== index)
  }
}

function requestDeleteThread(thread) {
  pendingDeleteThread.value = thread
}

async function confirmDeleteThread() {
  const target = pendingDeleteThread.value
  if (!target) return
  pendingDeleteThread.value = null

  try {
    await deleteThread(target.thread_id)
    if (target.thread_id === threadId.value) {
      handleReset()
    }
    await fetchThreadList()
    showMessage('历史记录已删除', 'success')
  } catch (error) {
    showMessage(`删除失败: ${error.response?.data?.detail || error.message}`, 'error')
  }
}
</script>

<style scoped>
.studio-shell {
  display: flex;
  min-height: 100vh;
  background: var(--bg-canvas);
}

.drawer-backdrop {
  position: fixed;
  inset: 0;
  z-index: 38;
  background: rgba(28, 25, 23, 0.22);
}

/* Center Workspace */
.workspace-column {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.studio-topbar {
  height: var(--topbar-height);
  padding: 0 24px;
  background: rgba(255, 255, 255, 0.84);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border-subtle);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  position: sticky;
  top: 0;
  z-index: 15;
}

.topbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
  min-width: 0;
}

.mobile-menu-btn {
  display: none;
  width: 34px;
  height: 34px;
  border-radius: 8px;
  border: 1px solid var(--border-subtle);
  background: var(--bg-surface);
  color: var(--ink-secondary);
  align-items: center;
  justify-content: center;
  cursor: pointer;
  flex-shrink: 0;
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.telemetry-pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 6px 12px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--border-subtle);
  background: var(--bg-surface-warm);
  color: var(--ink-secondary);
  font-size: 12px;
  font-weight: 550;
  cursor: pointer;
  transition: all 0.16s ease;
}

.telemetry-pill:hover {
  border-color: var(--telemetry-border);
  background: var(--telemetry-soft);
  color: var(--telemetry);
}

.telemetry-pill.active {
  border-color: var(--telemetry-border);
  background: var(--telemetry-soft);
  color: var(--telemetry);
}

.pill-icon {
  color: var(--telemetry);
}

.pill-live-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--brand);
  animation: pulseDot 1.2s ease-in-out infinite;
}

.pill-sep {
  color: var(--ink-subtle);
}

.inspector-toggle-btn {
  width: 34px;
  height: 34px;
  border-radius: 8px;
  border: 1px solid var(--border-subtle);
  background: var(--bg-surface);
  color: var(--ink-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.16s ease;
}

.inspector-toggle-btn:hover,
.inspector-toggle-btn.active {
  border-color: var(--telemetry-border);
  background: var(--telemetry-soft);
  color: var(--telemetry);
}

/* Main Scroll Canvas */
.workspace-canvas {
  flex: 1;
  padding: 24px 28px 48px;
}

.canvas-inner {
  max-width: 920px;
  margin: 0 auto;
}

.canvas-inner.wide {
  max-width: 1080px;
}

/* Context Breadcrumb Strip */
.context-strip {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  padding: 10px 16px;
  margin-bottom: 18px;
  background: rgba(255, 255, 255, 0.78);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
}

.ctx-item {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.ctx-item.grow {
  flex: 1;
}

.ctx-label {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--ink-muted);
  flex-shrink: 0;
}

.ctx-tag {
  font-size: 12.5px;
  font-weight: 650;
  color: var(--brand);
  background: var(--brand-soft);
  padding: 2px 10px;
  border-radius: var(--radius-pill);
}

.ctx-divider {
  color: var(--border-strong);
  font-size: 13px;
}

.ctx-topic {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--ink-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* Floating Toast */
.toast-float {
  position: fixed;
  bottom: 24px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 220;
  display: inline-flex;
  align-items: center;
  gap: 9px;
  padding: 10px 14px 10px 16px;
  border-radius: var(--radius-pill);
  font-size: 13.5px;
  font-weight: 550;
  box-shadow: var(--shadow-lg);
  border: 1px solid transparent;
  max-width: min(92vw, 520px);
}

.toast-success {
  background: #ffffff;
  border-color: var(--success-border);
  color: var(--success);
}

.toast-info {
  background: #ffffff;
  border-color: var(--telemetry-border);
  color: var(--telemetry);
}

.toast-error {
  background: #ffffff;
  border-color: var(--danger-border);
  color: var(--danger);
}

.toast-close {
  border: none;
  background: transparent;
  color: inherit;
  opacity: 0.65;
  cursor: pointer;
  display: inline-flex;
  padding: 2px;
}

.toast-close:hover {
  opacity: 1;
}

.toast-slide-enter-active,
.toast-slide-leave-active {
  transition: all 0.22s var(--ease-out);
}

.toast-slide-enter-from,
.toast-slide-leave-to {
  opacity: 0;
  transform: translate(-50%, 10px);
}

@media (max-width: 900px) {
  .mobile-menu-btn {
    display: inline-flex;
  }

  .studio-topbar {
    padding: 0 14px;
  }

  .workspace-canvas {
    padding: 16px 14px 36px;
  }

  .telemetry-pill .pill-sep,
  .telemetry-pill .pill-metric:not(:first-of-type) {
    display: none;
  }
}
</style>
