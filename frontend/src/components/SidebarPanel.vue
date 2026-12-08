<template>
  <aside class="sidebar" :class="{ collapsed: !open, 'mobile-open': mobileOpen }">
    <!-- Brand & Collapse Header -->
    <div class="sidebar-top">
      <div v-if="open" class="brand-lockup" @click="$emit('new-workflow')">
        <span class="brand-icon">
          <Icon name="sparkles" :size="15" />
        </span>
        <div class="brand-text">
          <span class="brand-name">红书智创</span>
          <span class="brand-sub">AI 内容运营助手</span>
        </div>
      </div>
      <button
        class="icon-btn"
        :title="open ? '收起侧边栏' : '展开侧边栏'"
        @click="$emit('toggle')"
      >
        <Icon name="panel-left" :size="17" />
      </button>
    </div>

    <!-- Collapsed Quick Rail -->
    <div v-if="!open" class="collapsed-rail">
      <button class="rail-cta" title="新建创作" @click="$emit('new-workflow')">
        <Icon name="plus" :size="18" />
      </button>
      <div class="rail-divider"></div>
      <button class="icon-btn" title="刷新历史记录" :disabled="loading" @click="$emit('refresh')">
        <Icon name="refresh" :size="16" :class="{ spinning: loading }" />
      </button>
      <div class="rail-spacer"></div>
      <div class="user-avatar small" :title="username">{{ userInitial }}</div>
      <button class="icon-btn logout-hover" title="退出登录" @click="$emit('logout')">
        <Icon name="logout" :size="16" />
      </button>
    </div>

    <!-- Expanded Sidebar Content -->
    <template v-else>
      <div class="sidebar-actions">
        <button class="btn btn-primary new-btn" @click="$emit('new-workflow')">
          <Icon name="plus" :size="16" />
          <span>新建内容创作</span>
        </button>

        <div class="search-wrap">
          <Icon name="search" :size="14" class="search-icon" />
          <input
            v-model.trim="searchQuery"
            type="text"
            class="search-input"
            placeholder="搜索主题或选题..."
          />
          <button v-if="searchQuery" class="search-clear" @click="searchQuery = ''">
            <Icon name="x" :size="12" />
          </button>
        </div>

        <div class="filter-pills">
          <button
            v-for="tab in filterTabs"
            :key="tab.key"
            class="filter-pill"
            :class="{ active: filterStatus === tab.key }"
            @click="filterStatus = tab.key"
          >
            <span>{{ tab.label }}</span>
            <span class="pill-count tabular-nums">{{ tab.count }}</span>
          </button>
        </div>
      </div>

      <!-- History List -->
      <div class="thread-scroll">
        <div v-if="loading && threads.length === 0" class="sidebar-loading">
          <span class="spinner spinner-sm"></span>
          <span>加载历史记录...</span>
        </div>

        <div v-else-if="filteredThreads.length === 0" class="sidebar-empty">
          <Icon name="file-text" :size="26" class="empty-icon" />
          <p v-if="threads.length === 0">还没有创作记录</p>
          <p v-else>没有匹配的创作记录</p>
          <span v-if="threads.length === 0">点击上方按钮开启第一篇笔记</span>
        </div>

        <div v-else class="thread-list">
          <div
            v-for="thread in filteredThreads"
            :key="thread.thread_id"
            class="thread-card"
            :class="{ active: activeThreadId === thread.thread_id }"
            @click="$emit('select-thread', thread.thread_id)"
          >
            <div class="thread-row">
              <span
                class="status-dot"
                :class="thread.is_completed ? 'is-done' : 'is-running'"
                :title="thread.is_completed ? '已完成' : '进行中'"
              ></span>
              <span class="thread-title">{{ thread.topic_direction || '未命名主题' }}</span>
              <button
                class="thread-del"
                title="删除此记录"
                @click.stop="$emit('delete-thread', thread)"
              >
                <Icon name="trash" :size="13" />
              </button>
            </div>

            <div v-if="thread.selected_topic" class="thread-sub">
              {{ thread.selected_topic }}
            </div>
            <div v-else class="thread-sub is-placeholder">
              尚未确定具体选题
            </div>

            <div class="thread-foot">
              <span class="status-tag" :class="thread.is_completed ? 'done' : 'progress'">
                {{ formatStatus(thread.status, thread.is_completed) }}
              </span>
              <span v-if="thread.created_at" class="thread-time tabular-nums">
                {{ formatShortTime(thread.created_at) }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- Bottom User Card -->
      <div class="sidebar-footer">
        <div class="user-profile">
          <div class="user-avatar">{{ userInitial }}</div>
          <div class="user-meta">
            <div class="user-name">{{ username || '创作者' }}</div>
            <div class="user-role">已连接工作流引擎</div>
          </div>
        </div>
        <div class="footer-btns">
          <button
            class="icon-btn"
            title="刷新列表"
            :disabled="loading"
            @click="$emit('refresh')"
          >
            <Icon name="refresh" :size="15" :class="{ spinning: loading }" />
          </button>
          <button
            class="icon-btn logout-hover"
            title="退出登录"
            @click="$emit('logout')"
          >
            <Icon name="logout" :size="15" />
          </button>
        </div>
      </div>
    </template>
  </aside>
</template>

<script setup>
import { ref, computed } from 'vue'
import Icon from './Icon.vue'

const props = defineProps({
  open: {
    type: Boolean,
    default: true
  },
  mobileOpen: {
    type: Boolean,
    default: false
  },
  threads: {
    type: Array,
    default: () => []
  },
  activeThreadId: {
    type: String,
    default: ''
  },
  loading: {
    type: Boolean,
    default: false
  },
  username: {
    type: String,
    default: ''
  }
})

defineEmits(['toggle', 'new-workflow', 'select-thread', 'delete-thread', 'refresh', 'logout'])

const searchQuery = ref('')
const filterStatus = ref('all') // 'all' | 'in_progress' | 'completed'

const userInitial = computed(() => {
  return (props.username || 'U').slice(0, 1).toUpperCase()
})

const completedCount = computed(() => props.threads.filter(t => t.is_completed).length)
const inProgressCount = computed(() => props.threads.filter(t => !t.is_completed).length)

const filterTabs = computed(() => [
  { key: 'all', label: '全部', count: props.threads.length },
  { key: 'in_progress', label: '进行中', count: inProgressCount.value },
  { key: 'completed', label: '已完成', count: completedCount.value }
])

const filteredThreads = computed(() => {
  const q = searchQuery.value.toLowerCase()
  return props.threads.filter(t => {
    if (filterStatus.value === 'completed' && !t.is_completed) return false
    if (filterStatus.value === 'in_progress' && t.is_completed) return false
    if (!q) return true
    const hay = `${t.topic_direction || ''} ${t.selected_topic || ''} ${t.status || ''}`.toLowerCase()
    return hay.includes(q)
  })
})

function formatStatus(status, isCompleted) {
  if (isCompleted || status === 'completed') return '已完成'
  const map = {
    started: '已启动',
    initialized: '初始化',
    topics_generated: '待选选题',
    draft_generated: '待审稿',
    visuals_extracted: '配图中',
    error: '异常'
  }
  return map[status] || status || '进行中'
}

function formatShortTime(isoStr) {
  if (!isoStr) return ''
  try {
    const date = new Date(isoStr)
    if (Number.isNaN(date.getTime())) return ''
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const hour = String(date.getHours()).padStart(2, '0')
    const min = String(date.getMinutes()).padStart(2, '0')
    return `${month}/${day} ${hour}:${min}`
  } catch {
    return ''
  }
}
</script>

<style scoped>
.sidebar {
  width: var(--sidebar-width);
  background: var(--bg-surface-warm);
  border-right: 1px solid var(--border-subtle);
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  height: 100vh;
  position: sticky;
  top: 0;
  transition: width 0.24s var(--ease-out);
  z-index: 30;
}

.sidebar.collapsed {
  width: var(--sidebar-collapsed);
}

.sidebar-top {
  height: var(--topbar-height);
  padding: 0 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid var(--border-subtle);
  flex-shrink: 0;
}

.sidebar.collapsed .sidebar-top {
  justify-content: center;
  padding: 0;
}

.brand-lockup {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  min-width: 0;
}

.brand-icon {
  width: 30px;
  height: 30px;
  border-radius: 9px;
  background: var(--brand);
  color: #fff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 3px 10px rgba(255, 36, 66, 0.24);
  flex-shrink: 0;
}

.brand-text {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
  min-width: 0;
}

.brand-name {
  font-size: 14.5px;
  font-weight: 700;
  color: var(--ink-primary);
  letter-spacing: -0.01em;
}

.brand-sub {
  font-size: 11px;
  color: var(--ink-muted);
}

.icon-btn {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  border: 1px solid transparent;
  background: transparent;
  color: var(--ink-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.16s ease;
  flex-shrink: 0;
}

.icon-btn:hover:not(:disabled) {
  background: var(--bg-muted);
  color: var(--ink-primary);
}

.icon-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.logout-hover:hover:not(:disabled) {
  background: var(--danger-soft);
  color: var(--danger);
}

.spinning {
  animation: spin 0.9s linear infinite;
}

/* Collapsed Rail */
.collapsed-rail {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 14px 0 16px;
  gap: 10px;
}

.rail-cta {
  width: 38px;
  height: 38px;
  border-radius: 10px;
  border: none;
  background: var(--brand);
  color: #fff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  box-shadow: 0 3px 10px rgba(255, 36, 66, 0.26);
  transition: transform 0.16s ease, background 0.16s ease;
}

.rail-cta:hover {
  background: var(--brand-hover);
  transform: translateY(-1px);
}

.rail-divider {
  width: 24px;
  height: 1px;
  background: var(--border-subtle);
  margin: 4px 0;
}

.rail-spacer {
  flex: 1;
}

/* Expanded Controls */
.sidebar-actions {
  padding: 14px 14px 10px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex-shrink: 0;
}

.new-btn {
  width: 100%;
  border-radius: 10px;
  padding: 10px 14px;
}

.search-wrap {
  position: relative;
  display: flex;
  align-items: center;
}

.search-icon {
  position: absolute;
  left: 10px;
  color: var(--ink-subtle);
  pointer-events: none;
}

.search-input {
  width: 100%;
  padding: 7px 28px 7px 30px;
  font-size: 12.5px;
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: 8px;
  color: var(--ink-primary);
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.search-input:focus {
  outline: none;
  border-color: var(--brand-border);
  box-shadow: 0 0 0 2px var(--brand-ring);
}

.search-input::placeholder {
  color: var(--ink-subtle);
}

.search-clear {
  position: absolute;
  right: 6px;
  background: transparent;
  border: none;
  color: var(--ink-subtle);
  cursor: pointer;
  padding: 3px;
  display: inline-flex;
  border-radius: 4px;
}

.search-clear:hover {
  color: var(--ink-primary);
  background: var(--bg-muted);
}

.filter-pills {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 4px;
  background: var(--bg-muted);
  padding: 3px;
  border-radius: 8px;
}

.filter-pill {
  border: none;
  background: transparent;
  padding: 5px 4px;
  border-radius: 6px;
  font-size: 11.5px;
  color: var(--ink-secondary);
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  transition: all 0.15s ease;
}

.filter-pill.active {
  background: var(--bg-surface);
  color: var(--ink-primary);
  font-weight: 600;
  box-shadow: var(--shadow-xs);
}

.pill-count {
  font-size: 10.5px;
  color: var(--ink-muted);
}

.filter-pill.active .pill-count {
  color: var(--brand);
}

/* Thread Scroll */
.thread-scroll {
  flex: 1;
  overflow-y: auto;
  padding: 4px 12px 12px;
}

.sidebar-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 36px 12px;
  color: var(--ink-muted);
  font-size: 12.5px;
}

.sidebar-empty {
  text-align: center;
  padding: 40px 16px;
  color: var(--ink-muted);
}

.empty-icon {
  color: var(--ink-subtle);
  margin-bottom: 8px;
  opacity: 0.7;
}

.sidebar-empty p {
  font-size: 13.5px;
  font-weight: 500;
  color: var(--ink-secondary);
  margin-bottom: 4px;
}

.sidebar-empty span {
  font-size: 12px;
  color: var(--ink-subtle);
}

.thread-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.thread-card {
  position: relative;
  padding: 11px 12px;
  border-radius: 10px;
  border: 1px solid transparent;
  background: transparent;
  cursor: pointer;
  transition: all 0.16s ease;
}

.thread-card:hover {
  background: var(--bg-surface);
  border-color: var(--border-subtle);
  box-shadow: var(--shadow-xs);
}

.thread-card.active {
  background: var(--bg-surface);
  border-color: var(--brand-border);
  box-shadow: 0 2px 10px rgba(255, 36, 66, 0.08);
}

.thread-card.active::before {
  content: '';
  position: absolute;
  left: 0;
  top: 10px;
  bottom: 10px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--brand);
}

.thread-row {
  display: flex;
  align-items: center;
  gap: 7px;
  margin-bottom: 4px;
}

.status-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  flex-shrink: 0;
}

.status-dot.is-done {
  background: var(--success);
}

.status-dot.is-running {
  background: var(--brand);
}

.thread-title {
  flex: 1;
  font-size: 13.5px;
  font-weight: 600;
  color: var(--ink-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.thread-del {
  width: 22px;
  height: 22px;
  border-radius: 6px;
  border: none;
  background: transparent;
  color: var(--ink-subtle);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  opacity: 0;
  transition: all 0.15s ease;
  flex-shrink: 0;
}

.thread-card:hover .thread-del,
.thread-card.active .thread-del {
  opacity: 1;
}

.thread-del:hover {
  background: var(--danger-soft);
  color: var(--danger);
}

.thread-sub {
  font-size: 12px;
  color: var(--ink-secondary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  padding-left: 14px;
  margin-bottom: 6px;
}

.thread-sub.is-placeholder {
  color: var(--ink-subtle);
}

.thread-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-left: 14px;
  gap: 6px;
}

.status-tag {
  font-size: 10.5px;
  font-weight: 500;
  padding: 1px 7px;
  border-radius: var(--radius-pill);
}

.status-tag.done {
  background: var(--success-soft);
  color: var(--success);
}

.status-tag.progress {
  background: var(--brand-soft);
  color: var(--brand);
}

.thread-time {
  font-size: 11px;
  color: var(--ink-subtle);
}

/* Footer User Strip */
.sidebar-footer {
  padding: 12px 14px;
  border-top: 1px solid var(--border-subtle);
  background: var(--bg-surface);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-shrink: 0;
}

.user-profile {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.user-avatar {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: linear-gradient(135deg, #ff2442, #ff6b6b);
  color: #fff;
  font-size: 13.5px;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.user-avatar.small {
  width: 32px;
  height: 32px;
  font-size: 12.5px;
}

.user-meta {
  min-width: 0;
  line-height: 1.25;
}

.user-name {
  font-size: 13px;
  font-weight: 600;
  color: var(--ink-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.user-role {
  font-size: 11px;
  color: var(--ink-muted);
}

.footer-btns {
  display: flex;
  align-items: center;
  gap: 2px;
}

@media (max-width: 900px) {
  .sidebar {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    z-index: 45;
    transform: translateX(-100%);
    width: var(--sidebar-width) !important;
    box-shadow: var(--shadow-lg);
    transition: transform 0.24s var(--ease-out);
  }

  .sidebar.mobile-open {
    transform: translateX(0);
  }
}
</style>
