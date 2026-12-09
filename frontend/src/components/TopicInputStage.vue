<template>
  <div class="launchpad animate-in">
    <header class="desk-header">
      <div class="desk-meta">
        <span class="meta-dot"></span>
        <span>红书智创 · 创作工作台</span>
      </div>
      <h1 class="desk-title">今天想创作什么主题的笔记？</h1>
      <p class="desk-subtitle">
        输入一个方向，依次完成选题策划、正文润色与 3:4 竖版配图，每一步由你亲自定稿。
      </p>
    </header>

    <!-- Elevated Studio Command Composer -->
    <section class="composer-shell">
      <div class="composer-bar">
        <input
          id="topic-direction-input"
          ref="inputRef"
          :value="modelValue"
          type="text"
          class="composer-input"
          placeholder="输入内容方向，例如：极简早晚护肤、秋冬通勤穿搭、职场沟通技巧..."
          maxlength="200"
          :disabled="loading"
          @input="$emit('update:modelValue', $event.target.value)"
          @keyup.enter="handleSubmit"
        />
        <button
          class="btn btn-primary composer-submit"
          :disabled="!modelValue.trim() || loading"
          @click="handleSubmit"
        >
          <span v-if="loading" class="spinner spinner-sm btn-spinner"></span>
          <span>{{ loading ? '构思中...' : '生成候选标题' }}</span>
          <Icon v-if="!loading" name="arrow-right" :size="15" />
        </button>
      </div>

      <div class="composer-presets">
        <span class="presets-label">灵感参考</span>
        <div class="preset-list">
          <button
            v-for="preset in presets"
            :key="preset"
            type="button"
            class="preset-item"
            :disabled="loading"
            @click="applyPreset(preset)"
          >
            {{ preset }}
          </button>
        </div>
      </div>
    </section>

    <!-- Bespoke Editorial Process Band -->
    <section class="process-band">
      <div v-for="(item, idx) in stages" :key="item.num" class="process-col">
        <div class="process-num tabular-nums">{{ item.num }}</div>
        <h3 class="process-title">{{ item.title }}</h3>
        <p class="process-desc">{{ item.desc }}</p>
        <span v-if="idx < stages.length - 1" class="process-line" aria-hidden="true"></span>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import Icon from './Icon.vue'

const props = defineProps({
  modelValue: {
    type: String,
    default: ''
  },
  loading: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue', 'start'])
const inputRef = ref(null)

const presets = [
  '极简早晚护肤',
  '秋冬通勤穿搭',
  '职场高效沟通',
  '独居居家美学',
  '自媒体涨粉干货',
  '轻食减脂食谱'
]

const stages = [
  {
    num: '01',
    title: '挑选标题',
    desc: '结合平台阅读偏好，一次给出 5 个高点击备选标题'
  },
  {
    num: '02',
    title: '撰写正文',
    desc: '生成节奏自然、结构清晰的千字图文笔记初稿'
  },
  {
    num: '03',
    title: '审阅润色',
    desc: '提出具体修改建议反复打磨，确认后再进入配图'
  },
  {
    num: '04',
    title: '定制配图',
    desc: '按正文氛围提炼画面方案，生成 3:4 竖版封面与配图'
  }
]

function applyPreset(text) {
  emit('update:modelValue', text)
  inputRef.value?.focus()
}

function handleSubmit() {
  if (!props.modelValue.trim() || props.loading) return
  emit('start')
}
</script>

<style scoped>
.launchpad {
  max-width: 820px;
  margin: 0 auto;
  padding: 52px 0 28px;
}

.desk-header {
  margin-bottom: 32px;
}

.desk-meta {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  font-weight: 500;
  letter-spacing: 0.06em;
  color: var(--ink-muted);
  margin-bottom: 14px;
}

.meta-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--brand);
}

.desk-title {
  font-size: 32px;
  font-weight: 600;
  letter-spacing: -0.025em;
  color: var(--ink-primary);
  line-height: 1.28;
  margin-bottom: 10px;
}

.desk-subtitle {
  font-size: 14.5px;
  color: var(--ink-secondary);
  line-height: 1.7;
}

/* Signature Elevated Studio Composer */
.composer-shell {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-xl);
  padding: 16px 18px 18px;
  box-shadow: var(--shadow-md);
  margin-bottom: 24px;
}

.composer-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 6px 6px 16px;
  background: var(--bg-surface-warm);
  border: 1px solid var(--border-default);
  border-radius: 12px;
  transition: border-color 0.18s ease, background 0.18s ease, box-shadow 0.18s ease;
}

.composer-bar:focus-within {
  background: var(--bg-surface);
  border-color: var(--obsidian);
  box-shadow: 0 0 0 3px var(--brand-ring);
}

.composer-input {
  flex: 1;
  min-width: 0;
  height: 44px;
  border: none;
  background: transparent;
  font-size: 15px;
  color: var(--ink-primary);
}

.composer-input:focus {
  outline: none;
}

.composer-input::placeholder {
  color: var(--ink-subtle);
}

.composer-submit {
  height: 44px;
  padding: 0 22px;
  border-radius: 9px;
  flex-shrink: 0;
  font-size: 14px;
}

.btn-spinner {
  border-color: rgba(255, 255, 255, 0.35);
  border-top-color: #ffffff;
}

.composer-presets {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 16px;
  padding: 14px 4px 0;
  border-top: 1px solid var(--border-subtle);
}

.presets-label {
  font-size: 12px;
  font-weight: 500;
  color: var(--ink-muted);
}

.preset-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.preset-item {
  border: 1px solid var(--border-subtle);
  background: var(--bg-surface);
  color: var(--ink-secondary);
  font-size: 12.5px;
  padding: 5px 12px;
  border-radius: var(--radius-pill);
  cursor: pointer;
  transition: all 0.15s ease;
}

.preset-item:hover:not(:disabled) {
  border-color: var(--obsidian);
  background: var(--obsidian);
  color: var(--obsidian-ink);
}

/* Bespoke Quiet Editorial Process Band */
.process-band {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 20px;
  padding: 24px 26px;
  background: rgba(255, 255, 255, 0.72);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
}

.process-col {
  position: relative;
  padding-right: 14px;
}

.process-num {
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.04em;
  color: var(--ink-subtle);
  margin-bottom: 10px;
}

.process-title {
  font-size: 14.5px;
  font-weight: 600;
  color: var(--ink-primary);
  margin-bottom: 6px;
}

.process-desc {
  font-size: 12.5px;
  color: var(--ink-muted);
  line-height: 1.6;
}

.process-line {
  position: absolute;
  right: 0;
  top: 6px;
  bottom: 6px;
  width: 1px;
  background: var(--border-subtle);
}

@media (max-width: 760px) {
  .launchpad {
    padding-top: 20px;
  }

  .desk-title {
    font-size: 25px;
  }

  .composer-bar {
    flex-direction: column;
    align-items: stretch;
    padding: 10px;
  }

  .composer-submit {
    width: 100%;
  }

  .process-band {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    padding: 20px;
  }

  .process-line {
    display: none;
  }
}
</style>
