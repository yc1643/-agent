<template>
  <div class="auth-shell">
    <!-- Left Editorial Showcase -->
    <section class="auth-showcase">
      <div class="showcase-glow showcase-glow-1"></div>
      <div class="showcase-glow showcase-glow-2"></div>

      <div class="showcase-inner">
        <div class="brand-pill">
          <span class="brand-mark">
            <Icon name="sparkles" :size="15" />
          </span>
          <span class="brand-label">红书智创 · LangGraph Studio</span>
        </div>

        <h1 class="showcase-title">
          从一句灵感开始<br />
          <span class="title-accent">全流程智造</span>小红书爆款图文
        </h1>

        <p class="showcase-desc">
          融合 LangGraph 多节点编排与人工审校，流式产出高互动笔记与 3:4 氛围配图，实时追踪每一步节点耗时与 Token 消耗。
        </p>

        <!-- Tactile Preview Mockup -->
        <div class="preview-board">
          <div class="preview-note">
            <div class="preview-cover">
              <div class="cover-badge">3:4 封面图</div>
              <div class="cover-art">
                <div class="art-sun"></div>
                <div class="art-card-lines">
                  <span></span>
                  <span></span>
                </div>
              </div>
            </div>
            <div class="preview-meta">
              <div class="preview-kicker">AI 爆款选题已命中</div>
              <div class="preview-headline">打工人效率翻倍！3个AI工作流让我每天早下班✨</div>
              <div class="preview-tags">
                <span>#效率神器</span>
                <span>#AI工具</span>
                <span>#打工人必备</span>
              </div>
              <div class="preview-stats">
                <span class="stat-chip"><Icon name="clock" :size="12" /> 12.6s</span>
                <span class="stat-chip"><Icon name="zap" :size="12" /> 2,418 tokens</span>
                <span class="stat-chip"><Icon name="image" :size="12" /> 3 张配图</span>
              </div>
            </div>
          </div>

          <div class="pipeline-strip">
            <div class="pipe-node done">
              <span class="pipe-dot"></span>
              <span>选题规划</span>
            </div>
            <span class="pipe-arrow">→</span>
            <div class="pipe-node done">
              <span class="pipe-dot"></span>
              <span>流式撰稿</span>
            </div>
            <span class="pipe-arrow">→</span>
            <div class="pipe-node active">
              <span class="pipe-dot"></span>
              <span>人工审校</span>
            </div>
            <span class="pipe-arrow">→</span>
            <div class="pipe-node">
              <span class="pipe-dot"></span>
              <span>视觉配图</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Right Auth Form Panel -->
    <section class="auth-form-pane">
      <div class="auth-card animate-in">
        <div class="mobile-brand">
          <span class="brand-mark">
            <Icon name="sparkles" :size="15" />
          </span>
          <span>红书智创 · AI 内容运营助手</span>
        </div>

        <div class="auth-heading">
          <h2>{{ isLoginMode ? '欢迎回来' : '创建创作账号' }}</h2>
          <p>{{ isLoginMode ? '登录你的专属内容创作工作台' : '注册后即可保存所有历史创作记录与图文资产' }}</p>
        </div>

        <div class="mode-switch" role="tablist">
          <button
            type="button"
            role="tab"
            :aria-selected="isLoginMode"
            class="mode-tab"
            :class="{ active: isLoginMode }"
            @click="switchMode(true)"
          >
            账号登录
          </button>
          <button
            type="button"
            role="tab"
            :aria-selected="!isLoginMode"
            class="mode-tab"
            :class="{ active: !isLoginMode }"
            @click="switchMode(false)"
          >
            免费注册
          </button>
        </div>

        <form class="auth-form" @submit.prevent="onSubmit">
          <div class="form-field">
            <label for="auth-username">用户名</label>
            <input
              id="auth-username"
              v-model.trim="username"
              type="text"
              class="field-input"
              placeholder="请输入用户名（至少 3 个字符）"
              required
              minlength="3"
              autocomplete="username"
            />
          </div>

          <div class="form-field">
            <label for="auth-password">密码</label>
            <div class="password-wrap">
              <input
                id="auth-password"
                v-model="password"
                :type="showPassword ? 'text' : 'password'"
                class="field-input password-input"
                placeholder="请输入密码（至少 6 个字符）"
                required
                minlength="6"
                :autocomplete="isLoginMode ? 'current-password' : 'new-password'"
              />
              <button
                type="button"
                class="password-toggle"
                :title="showPassword ? '隐藏密码' : '显示密码'"
                @click="showPassword = !showPassword"
              >
                <Icon :name="showPassword ? 'eye-off' : 'eye'" :size="16" />
              </button>
            </div>
          </div>

          <div v-if="error" class="auth-error-box">
            <Icon name="alert" :size="16" />
            <span>{{ error }}</span>
          </div>

          <button
            type="submit"
            class="btn btn-primary btn-lg submit-btn"
            :disabled="loading"
          >
            <span v-if="loading" class="spinner spinner-sm btn-spinner"></span>
            <span>{{ loading ? '正在进入工作台...' : (isLoginMode ? '进入创作工作台' : '注册并进入') }}</span>
            <Icon v-if="!loading" name="arrow-right" :size="16" />
          </button>
        </form>

        <div class="auth-footnote">
          <Icon name="cpu" :size="14" />
          <span>LangGraph · 火山引擎 Doubao · 千问 Image</span>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import Icon from './Icon.vue'

const props = defineProps({
  loading: {
    type: Boolean,
    default: false
  },
  error: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['submit', 'clear-error'])

const isLoginMode = ref(true)
const username = ref('')
const password = ref('')
const showPassword = ref(false)

function switchMode(loginMode) {
  if (isLoginMode.value === loginMode) return
  isLoginMode.value = loginMode
  emit('clear-error')
}

function onSubmit() {
  emit('submit', {
    isLoginMode: isLoginMode.value,
    username: username.value,
    password: password.value
  })
}
</script>

<style scoped>
.auth-shell {
  min-height: 100vh;
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.95fr);
  background: var(--bg-canvas);
}

/* Left Showcase */
.auth-showcase {
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 56px 64px;
  background: linear-gradient(145deg, #fffaf8 0%, #f7f1ea 55%, #f3ece4 100%);
  border-right: 1px solid var(--border-subtle);
}

.showcase-glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  pointer-events: none;
}

.showcase-glow-1 {
  width: 360px;
  height: 360px;
  background: rgba(255, 36, 66, 0.12);
  top: -80px;
  left: -60px;
}

.showcase-glow-2 {
  width: 320px;
  height: 320px;
  background: rgba(245, 158, 11, 0.11);
  bottom: -90px;
  right: -40px;
}

.showcase-inner {
  position: relative;
  z-index: 1;
  max-width: 520px;
  width: 100%;
}

.brand-pill {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 6px 14px 6px 8px;
  background: rgba(255, 255, 255, 0.85);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-pill);
  box-shadow: var(--shadow-xs);
  margin-bottom: 28px;
}

.brand-mark {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  background: var(--brand);
  color: #fff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 3px 10px rgba(255, 36, 66, 0.28);
}

.brand-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--ink-primary);
  letter-spacing: 0.01em;
}

.showcase-title {
  font-size: 38px;
  line-height: 1.24;
  font-weight: 750;
  letter-spacing: -0.02em;
  color: var(--ink-primary);
  margin-bottom: 18px;
}

.title-accent {
  color: var(--brand);
}

.showcase-desc {
  font-size: 15px;
  line-height: 1.75;
  color: var(--ink-secondary);
  margin-bottom: 36px;
}

/* Mockup Board */
.preview-board {
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.9);
  box-shadow: var(--shadow-md);
  border-radius: var(--radius-xl);
  padding: 20px;
}

.preview-note {
  display: flex;
  gap: 18px;
  align-items: center;
  margin-bottom: 18px;
}

.preview-cover {
  width: 112px;
  aspect-ratio: 3 / 4;
  flex-shrink: 0;
  border-radius: 12px;
  background: linear-gradient(155deg, #ffe5d9 0%, #ffd6e0 55%, #fff0d9 100%);
  padding: 10px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  position: relative;
  border: 1px solid rgba(255, 36, 66, 0.12);
}

.cover-badge {
  align-self: flex-start;
  font-size: 10px;
  font-weight: 600;
  color: var(--brand);
  background: rgba(255, 255, 255, 0.92);
  padding: 2px 7px;
  border-radius: var(--radius-pill);
}

.cover-art {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.art-sun {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: linear-gradient(135deg, #ff7a59, #ffb347);
  opacity: 0.85;
}

.art-card-lines {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.art-card-lines span {
  display: block;
  height: 6px;
  border-radius: 4px;
  background: rgba(255, 255, 255, 0.85);
}

.art-card-lines span:last-child {
  width: 68%;
}

.preview-meta {
  flex: 1;
  min-width: 0;
}

.preview-kicker {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--brand);
  margin-bottom: 6px;
}

.preview-headline {
  font-size: 15px;
  font-weight: 700;
  line-height: 1.45;
  color: var(--ink-primary);
  margin-bottom: 10px;
}

.preview-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 12px;
}

.preview-tags span {
  font-size: 11.5px;
  color: #1d4ed8;
  background: #eff6ff;
  padding: 2px 8px;
  border-radius: var(--radius-pill);
}

.preview-stats {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.stat-chip {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 11.5px;
  color: var(--ink-secondary);
  background: var(--bg-muted);
  padding: 3px 8px;
  border-radius: 6px;
  font-variant-numeric: tabular-nums;
}

.pipeline-strip {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 14px;
  border-top: 1px dashed var(--border-default);
  font-size: 12px;
  color: var(--ink-muted);
}

.pipe-node {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-weight: 500;
}

.pipe-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--border-strong);
}

.pipe-node.done {
  color: var(--ink-primary);
}

.pipe-node.done .pipe-dot {
  background: var(--success);
}

.pipe-node.active {
  color: var(--brand);
}

.pipe-node.active .pipe-dot {
  background: var(--brand);
  box-shadow: 0 0 0 3px var(--brand-soft);
}

.pipe-arrow {
  color: var(--ink-subtle);
  font-size: 11px;
}

/* Right Auth Form */
.auth-form-pane {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 32px;
}

.auth-card {
  width: 100%;
  max-width: 420px;
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-xl);
  padding: 38px 36px;
  box-shadow: var(--shadow-md);
}

.mobile-brand {
  display: none;
  align-items: center;
  gap: 10px;
  margin-bottom: 24px;
  font-size: 14px;
  font-weight: 650;
  color: var(--ink-primary);
}

.auth-heading {
  margin-bottom: 24px;
}

.auth-heading h2 {
  font-size: 24px;
  font-weight: 700;
  color: var(--ink-primary);
  margin-bottom: 6px;
  letter-spacing: -0.015em;
}

.auth-heading p {
  font-size: 13.5px;
  color: var(--ink-muted);
}

.mode-switch {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4px;
  padding: 4px;
  background: var(--bg-muted);
  border-radius: 10px;
  margin-bottom: 24px;
}

.mode-tab {
  border: none;
  background: transparent;
  padding: 8px 12px;
  border-radius: 7px;
  font-size: 13.5px;
  font-weight: 500;
  color: var(--ink-secondary);
  cursor: pointer;
  transition: all 0.18s ease;
}

.mode-tab.active {
  background: var(--bg-surface);
  color: var(--ink-primary);
  font-weight: 600;
  box-shadow: var(--shadow-xs);
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.form-field label {
  display: block;
  font-size: 13px;
  font-weight: 600;
  color: var(--ink-secondary);
  margin-bottom: 7px;
}

.password-wrap {
  position: relative;
}

.password-input {
  padding-right: 40px;
}

.password-toggle {
  position: absolute;
  right: 10px;
  top: 50%;
  transform: translateY(-50%);
  background: transparent;
  border: none;
  color: var(--ink-muted);
  cursor: pointer;
  padding: 4px;
  display: inline-flex;
  border-radius: 6px;
  transition: color 0.15s ease, background 0.15s ease;
}

.password-toggle:hover {
  color: var(--ink-primary);
  background: var(--bg-muted);
}

.auth-error-box {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 10px 12px;
  border-radius: var(--radius-sm);
  background: var(--danger-soft);
  border: 1px solid var(--danger-border);
  color: var(--danger);
  font-size: 13px;
  line-height: 1.5;
}

.submit-btn {
  width: 100%;
  margin-top: 4px;
}

.btn-spinner {
  border-color: rgba(255, 255, 255, 0.35);
  border-top-color: #fff;
}

.auth-footnote {
  margin-top: 24px;
  padding-top: 18px;
  border-top: 1px solid var(--border-subtle);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  font-size: 11.5px;
  color: var(--ink-muted);
}

@media (max-width: 980px) {
  .auth-shell {
    grid-template-columns: 1fr;
  }

  .auth-showcase {
    display: none;
  }

  .mobile-brand {
    display: flex;
  }
}

@media (max-width: 480px) {
  .auth-form-pane {
    padding: 20px 16px;
  }

  .auth-card {
    padding: 28px 22px;
  }
}
</style>
