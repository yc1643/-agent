<template>
  <div class="launchpad animate-in">
    <div class="hero-block">
      <div class="hero-eyebrow">
        <Icon name="sparkles" :size="14" />
        <span>LangGraph 小红书多节点创作引擎</span>
      </div>
      <h1 class="hero-title">今天想创作什么主题的爆款笔记？</h1>
      <p class="hero-subtitle">
        输入一个主题方向，AI 将依次完成爆款选题策划、流式长文撰写与 3:4 氛围感配图制作，关键环节由你亲自拍板。
      </p>
    </div>

    <!-- Main Composer Box -->
    <div class="composer-card surface-card">
      <div class="composer-input-row">
        <span class="composer-leading-icon">
          <Icon name="wand" :size="19" />
        </span>
        <input
          ref="inputRef"
          :value="modelValue"
          type="text"
          class="composer-input"
          placeholder="输入内容方向，例如：AI效率工具、极简护肤、职场成长..."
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
          <span>{{ loading ? '构思中...' : '生成爆款选题' }}</span>
          <Icon v-if="!loading" name="arrow-right" :size="15" />
        </button>
      </div>

      <div class="composer-footer">
        <span class="presets-label">热门赛道灵感：</span>
        <div class="preset-chips">
          <button
            v-for="preset in presets"
            :key="preset"
            type="button"
            class="preset-chip"
            :disabled="loading"
            @click="applyPreset(preset)"
          >
            {{ preset }}
          </button>
        </div>
      </div>
    </div>

    <!-- 4-Stage Pipeline Preview -->
    <div class="capability-grid">
      <div v-for="item in stages" :key="item.num" class="cap-card">
        <div class="cap-top">
          <span class="cap-num tabular-nums">{{ item.num }}</span>
          <span class="cap-icon">
            <Icon :name="item.icon" :size="16" />
          </span>
        </div>
        <h3 class="cap-title">{{ item.title }}</h3>
        <p class="cap-desc">{{ item.desc }}</p>
      </div>
    </div>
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
  'AI效率神器',
  '打工人职场逆袭',
  '极简早晚护肤',
  'Python自动化办公',
  '副业自媒体起号',
  '独居治愈好物'
]

const stages = [
  {
    num: '01',
    icon: 'sparkles',
    title: '爆款选题策划',
    desc: '按小红书流量密码生成 5 个高点击候选标题'
  },
  {
    num: '02',
    icon: 'file-text',
    title: '流式长文撰写',
    desc: '逐字流式输出 800-1200 字结构化干货笔记'
  },
  {
    num: '03',
    icon: 'edit',
    title: '人工审校打磨',
    desc: '支持输入具体意见驳回重写，直到完全满意'
  },
  {
    num: '04',
    icon: 'image',
    title: '3:4 氛围配图',
    desc: '自动提炼 3 组视觉分镜并并行绘制封面与配图'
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
  padding: 28px 0 16px;
}

.hero-block {
  text-align: center;
  margin-bottom: 28px;
}

.hero-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 13px;
  border-radius: var(--radius-pill);
  background: var(--brand-soft);
  border: 1px solid var(--brand-border);
  color: var(--brand);
  font-size: 12.5px;
  font-weight: 600;
  margin-bottom: 16px;
}

.hero-title {
  font-size: 30px;
  font-weight: 750;
  letter-spacing: -0.02em;
  color: var(--ink-primary);
  line-height: 1.3;
  margin-bottom: 10px;
}

.hero-subtitle {
  font-size: 14.5px;
  color: var(--ink-secondary);
  max-width: 580px;
  margin: 0 auto;
  line-height: 1.7;
}

/* Composer */
.composer-card {
  padding: 18px 20px;
  margin-bottom: 28px;
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-md);
}

.composer-input-row {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 6px 6px 14px;
  background: var(--bg-surface-warm);
  border: 1.5px solid var(--border-default);
  border-radius: 14px;
  transition: border-color 0.18s ease, box-shadow 0.18s ease, background 0.18s ease;
}

.composer-input-row:focus-within {
  background: var(--bg-surface);
  border-color: var(--brand);
  box-shadow: 0 0 0 4px var(--brand-ring);
}

.composer-leading-icon {
  color: var(--brand);
  display: inline-flex;
  flex-shrink: 0;
}

.composer-input {
  flex: 1;
  min-width: 0;
  border: none;
  background: transparent;
  font-size: 15px;
  color: var(--ink-primary);
  padding: 8px 4px;
}

.composer-input:focus {
  outline: none;
}

.composer-input::placeholder {
  color: var(--ink-subtle);
}

.composer-submit {
  border-radius: 10px;
  padding: 11px 20px;
  flex-shrink: 0;
}

.btn-spinner {
  border-color: rgba(255, 255, 255, 0.35);
  border-top-color: #fff;
}

.composer-footer {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px dashed var(--border-subtle);
}

.presets-label {
  font-size: 12px;
  color: var(--ink-muted);
  font-weight: 500;
}

.preset-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}

.preset-chip {
  border: 1px solid var(--border-subtle);
  background: var(--bg-surface-warm);
  color: var(--ink-secondary);
  font-size: 12.5px;
  padding: 5px 12px;
  border-radius: var(--radius-pill);
  cursor: pointer;
  transition: all 0.16s ease;
}

.preset-chip:hover:not(:disabled) {
  border-color: var(--brand-border);
  background: var(--brand-soft);
  color: var(--brand);
  transform: translateY(-1px);
}

/* Capability Cards */
.capability-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

.cap-card {
  background: rgba(255, 255, 255, 0.72);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  padding: 16px;
  transition: transform 0.2s ease, box-shadow 0.2s ease, background 0.2s ease;
}

.cap-card:hover {
  background: var(--bg-surface);
  box-shadow: var(--shadow-sm);
  transform: translateY(-2px);
}

.cap-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.cap-num {
  font-size: 11.5px;
  font-weight: 700;
  color: var(--ink-subtle);
}

.cap-icon {
  width: 30px;
  height: 30px;
  border-radius: 8px;
  background: var(--brand-soft);
  color: var(--brand);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.cap-title {
  font-size: 14px;
  font-weight: 650;
  color: var(--ink-primary);
  margin-bottom: 5px;
}

.cap-desc {
  font-size: 12.5px;
  color: var(--ink-muted);
  line-height: 1.55;
}

@media (max-width: 780px) {
  .hero-title {
    font-size: 24px;
  }

  .composer-input-row {
    flex-direction: column;
    align-items: stretch;
    padding: 12px;
  }

  .composer-leading-icon {
    display: none;
  }

  .composer-submit {
    width: 100%;
  }

  .capability-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
