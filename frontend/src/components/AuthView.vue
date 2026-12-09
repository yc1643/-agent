<template>
  <div class="auth-shell">
    <!-- Left Dark Luxury Editorial Gallery -->
    <section class="auth-gallery">
      <div class="gallery-grain" aria-hidden="true"></div>
      <div class="gallery-inner">
        <header class="brand-bar">
          <span class="brand-mark">红</span>
          <span class="brand-name">红书智创</span>
          <span class="brand-sep"></span>
          <span class="brand-caption">内容创作工坊</span>
        </header>

        <div class="gallery-headline-block">
          <h1 class="gallery-title">
            好内容，<br />
            值得更优雅的表达
          </h1>
          <p class="gallery-subtitle">
            从选题策划、正文润色到 3:4 竖版氛围配图，为品牌与创作者打造的静谧创作空间。
          </p>
        </div>

        <!-- Staggered Editorial Print Cards (Real 3:4 Photography) -->
        <div class="editorial-stage">
          <!-- Back Secondary Editorial Card -->
          <figure class="editorial-card card-back">
            <div class="card-photo">
              <img src="/showcase/editorial-2.jpg" alt="晨间生活美学笔记配图" />
            </div>
            <figcaption class="card-meta">
              <div class="card-title">独居早晨｜把日常过成喜欢的小杂志</div>
              <div class="card-foot">
                <span>#生活美学</span>
                <span class="card-likes"><Icon name="heart" :size="11" /> 2.4k</span>
              </div>
            </figcaption>
          </figure>

          <!-- Front Primary Editorial Card -->
          <figure class="editorial-card card-front">
            <div class="card-photo">
              <img src="/showcase/editorial-1.jpg" alt="极简护肤笔记封面配图" />
              <span class="photo-tag">3:4 封面</span>
            </div>
            <figcaption class="card-meta">
              <div class="card-title">秋季极简护肤｜精简到 3 步后，换季皮肤稳了好多</div>
              <div class="card-foot">
                <span>#极简护肤</span>
                <span class="card-likes"><Icon name="heart" :size="11" /> 3.6k</span>
              </div>
            </figcaption>
          </figure>
        </div>

        <footer class="gallery-pillars">
          <div class="pillar">
            <span class="pillar-num tabular-nums">01</span>
            <div>
              <strong>选题策划</strong>
              <span>多组高点击备选标题</span>
            </div>
          </div>
          <div class="pillar">
            <span class="pillar-num tabular-nums">02</span>
            <div>
              <strong>深度成稿</strong>
              <span>自然口语与清晰排版</span>
            </div>
          </div>
          <div class="pillar">
            <span class="pillar-num tabular-nums">03</span>
            <div>
              <strong>竖版视觉</strong>
              <span>定制 3:4 氛围感配图</span>
            </div>
          </div>
        </footer>
      </div>
    </section>

    <!-- Right Pure Porcelain Sign-In Pane -->
    <section class="auth-pane">
      <div class="auth-box">
        <div class="mobile-brand">
          <span class="brand-mark">红</span>
          <span class="mobile-brand-name">红书智创</span>
        </div>

        <div class="auth-heading">
          <h2>{{ isLoginMode ? '欢迎回来' : '创建账号' }}</h2>
          <p>{{ isLoginMode ? '登录红书智创，进入你的专属内容工作台' : '注册后即可云端保存全部笔记草稿与高清配图' }}</p>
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
              class="field-input auth-input"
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
                class="field-input auth-input password-input"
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
            <Icon name="alert" :size="15" />
            <span>{{ error }}</span>
          </div>

          <button
            type="submit"
            class="btn btn-primary submit-btn"
            :disabled="loading"
          >
            <span v-if="loading" class="spinner spinner-sm btn-spinner"></span>
            <span>{{ loading ? '正在进入工作台...' : (isLoginMode ? '登录并进入工作台' : '注册并进入工作台') }}</span>
            <Icon v-if="!loading" name="arrow-right" :size="15" />
          </button>
        </form>

        <div class="auth-footnote">
          红书智创 · 品牌与内容团队的小红书创作空间
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import Icon from './Icon.vue'

defineProps({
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
  grid-template-columns: minmax(0, 1.18fr) minmax(0, 0.82fr);
  background: var(--bg-surface);
}

/* Left Warm Sunlit Editorial Gallery */
.auth-gallery {
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48px 56px;
  background:
    radial-gradient(ellipse 75% 60% at 24% 18%, rgba(255, 255, 255, 0.72) 0%, transparent 70%),
    linear-gradient(150deg, #f5f0e8 0%, #ede6db 100%);
  border-right: 1px solid rgba(28, 24, 20, 0.08);
  color: #1c1917;
}

.gallery-grain {
  position: absolute;
  inset: 0;
  pointer-events: none;
  background-image:
    linear-gradient(rgba(28, 24, 20, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(28, 24, 20, 0.03) 1px, transparent 1px);
  background-size: 64px 64px;
  mask-image: radial-gradient(ellipse 85% 85% at 50% 50%, black 25%, transparent 100%);
}

.gallery-inner {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 540px;
  display: flex;
  flex-direction: column;
}

.brand-bar {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 34px;
}

.brand-mark {
  width: 28px;
  height: 28px;
  border-radius: 7px;
  background: var(--brand);
  color: #ffffff;
  font-size: 14px;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.brand-name {
  font-size: 16px;
  font-weight: 600;
  letter-spacing: -0.01em;
  color: #1c1917;
}

.brand-sep {
  width: 1px;
  height: 13px;
  background: rgba(28, 24, 20, 0.16);
}

.brand-caption {
  font-size: 12.5px;
  color: #78716c;
  letter-spacing: 0.04em;
}

.gallery-headline-block {
  margin-bottom: 30px;
}

.gallery-title {
  font-size: 36px;
  line-height: 1.28;
  font-weight: 600;
  letter-spacing: -0.025em;
  color: #1c1917;
  margin-bottom: 12px;
}

.gallery-subtitle {
  font-size: 14.5px;
  line-height: 1.7;
  color: #57534e;
  max-width: 440px;
}

/* Staggered Masonry Editorial Showcase (No Text Overlap) */
.editorial-stage {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 18px;
  align-items: start;
  margin-bottom: 30px;
}

.editorial-card {
  background: #ffffff;
  border-radius: 14px;
  overflow: hidden;
  border: 1px solid rgba(28, 24, 20, 0.08);
  box-shadow: 0 2px 6px rgba(28, 24, 20, 0.04), 0 18px 40px -12px rgba(28, 24, 20, 0.14);
}

.card-front {
  order: 1;
}

.card-back {
  order: 2;
  margin-top: 28px;
}

.card-photo {
  position: relative;
  width: 100%;
  aspect-ratio: 4 / 4.4;
  overflow: hidden;
  background: #e9e4dc;
}

.card-photo img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.photo-tag {
  position: absolute;
  top: 10px;
  left: 10px;
  padding: 3px 8px;
  border-radius: 5px;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(8px);
  color: #1c1917;
  font-size: 10.5px;
  font-weight: 600;
  letter-spacing: 0.02em;
}

.card-meta {
  padding: 12px 14px 13px;
  color: var(--ink-primary);
}

.card-title {
  font-size: 13px;
  font-weight: 600;
  line-height: 1.45;
  color: #1c1917;
  margin-bottom: 8px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 11.5px;
  color: #85837d;
}

.card-likes {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  font-variant-numeric: tabular-nums;
}

/* Editorial Bottom Pillars */
.gallery-pillars {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  padding-top: 22px;
  border-top: 1px solid rgba(28, 24, 20, 0.1);
}

.pillar {
  display: flex;
  align-items: flex-start;
  gap: 9px;
}

.pillar-num {
  font-size: 11px;
  font-weight: 600;
  color: #a8a29e;
  padding-top: 2px;
}

.pillar strong {
  display: block;
  font-size: 13px;
  font-weight: 600;
  color: #1c1917;
  margin-bottom: 2px;
}

.pillar span {
  display: block;
  font-size: 11.5px;
  color: #78716c;
  line-height: 1.45;
}

/* Right Clean Sign-In Pane */
.auth-pane {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48px 40px;
  background: var(--bg-surface);
}

.auth-box {
  width: 100%;
  max-width: 364px;
}

.mobile-brand {
  display: none;
  align-items: center;
  gap: 9px;
  margin-bottom: 28px;
}

.mobile-brand-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--ink-primary);
}

.auth-heading {
  margin-bottom: 26px;
}

.auth-heading h2 {
  font-size: 26px;
  font-weight: 600;
  color: var(--ink-primary);
  margin-bottom: 7px;
  letter-spacing: -0.02em;
}

.auth-heading p {
  font-size: 13.5px;
  color: var(--ink-muted);
  line-height: 1.6;
}

.mode-switch {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4px;
  padding: 4px;
  background: var(--bg-muted);
  border-radius: 9px;
  margin-bottom: 24px;
}

.mode-tab {
  border: none;
  background: transparent;
  padding: 9px 12px;
  border-radius: 6px;
  font-size: 13.5px;
  font-weight: 500;
  color: var(--ink-secondary);
  cursor: pointer;
  transition: background 0.16s ease, color 0.16s ease, box-shadow 0.16s ease;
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
  font-weight: 500;
  color: var(--ink-secondary);
  margin-bottom: 7px;
}

.auth-input {
  height: 46px;
  padding: 0 14px;
  border-radius: 9px;
}

.auth-input:-webkit-autofill,
.auth-input:-webkit-autofill:hover,
.auth-input:-webkit-autofill:focus {
  -webkit-box-shadow: 0 0 0 1000px #ffffff inset;
  -webkit-text-fill-color: var(--ink-primary);
  transition: background-color 5000s ease-in-out 0s;
}

.password-wrap {
  position: relative;
}

.password-input {
  padding-right: 42px;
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
  padding: 5px;
  display: inline-flex;
  border-radius: 6px;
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
  height: 46px;
  margin-top: 6px;
  border-radius: 9px;
  font-size: 14.5px;
}

.btn-spinner {
  border-color: rgba(255, 255, 255, 0.35);
  border-top-color: #ffffff;
}

.auth-footnote {
  margin-top: 30px;
  padding-top: 18px;
  border-top: 1px solid var(--border-subtle);
  text-align: center;
  font-size: 12px;
  color: var(--ink-muted);
}

@media (max-width: 1020px) {
  .auth-shell {
    grid-template-columns: 1fr;
    background: var(--bg-canvas);
  }

  .auth-gallery {
    display: none;
  }

  .auth-pane {
    background: var(--bg-canvas);
    padding: 24px 16px;
  }

  .auth-box {
    max-width: 404px;
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: 34px 28px;
    box-shadow: var(--shadow-md);
  }

  .mobile-brand {
    display: flex;
  }
}
</style>
