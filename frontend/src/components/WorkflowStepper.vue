<template>
  <nav class="stepper" aria-label="创作流程进度">
    <div
      v-for="(step, idx) in steps"
      :key="step.id"
      class="step-item"
      :class="{
        active: currentStep === idx,
        completed: currentStep > idx || (idx === steps.length - 1 && currentStep === idx),
        upcoming: currentStep < idx
      }"
    >
      <div class="step-pill">
        <span class="step-badge">
          <Icon
            v-if="currentStep > idx || (idx === steps.length - 1 && currentStep === idx)"
            name="check"
            :size="12"
            :stroke-width="2.6"
          />
          <span v-else class="tabular-nums">{{ idx + 1 }}</span>
        </span>
        <span class="step-label">{{ step.label }}</span>
      </div>
      <div
        v-if="idx < steps.length - 1"
        class="step-connector"
        :class="{ filled: currentStep > idx }"
      ></div>
    </div>
  </nav>
</template>

<script setup>
import Icon from './Icon.vue'

defineProps({
  currentStep: {
    type: Number,
    default: 0
  }
})

const steps = [
  { id: 'topic', label: '输入主题' },
  { id: 'select', label: '选择标题' },
  { id: 'review', label: '审阅正文' },
  { id: 'visual', label: '制作配图' },
  { id: 'done', label: '成稿预览' }
]
</script>

<style scoped>
.stepper {
  display: flex;
  align-items: center;
  gap: 3px;
  width: 100%;
  overflow-x: auto;
  scrollbar-width: none;
  container-type: inline-size;
}

.stepper::-webkit-scrollbar {
  display: none;
}

.step-item {
  display: flex;
  align-items: center;
  gap: 3px;
  flex-shrink: 0;
}

.step-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 9px 4px 5px;
  border-radius: var(--radius-pill);
  font-size: 12.5px;
  font-weight: 500;
  color: var(--ink-muted);
  white-space: nowrap;
  transition: all 0.2s ease;
}

.step-badge {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: var(--bg-muted);
  color: var(--ink-muted);
  font-size: 11px;
  font-weight: 650;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.step-item.active .step-pill {
  background: var(--obsidian);
  color: var(--obsidian-ink);
  font-weight: 500;
}

.step-item.active .step-badge {
  background: rgba(255, 255, 255, 0.16);
  color: #ffffff;
}

.step-item.completed .step-pill {
  color: var(--ink-primary);
}

.step-item.completed .step-badge {
  background: var(--success);
  color: #ffffff;
}

.step-item.active.completed .step-pill {
  background: var(--obsidian);
  color: var(--obsidian-ink);
}

.step-item.active.completed .step-badge {
  background: var(--success);
  color: #ffffff;
}

.step-connector {
  width: 12px;
  height: 1.5px;
  background: var(--border-default);
  border-radius: 2px;
  transition: background 0.25s ease;
}

.step-connector.filled {
  background: var(--success);
}

@container (max-width: 500px) {
  .step-label {
    display: none;
  }

  .step-item.active .step-label {
    display: inline;
  }

  .step-pill {
    padding: 4px 5px;
  }

  .step-item.active .step-pill {
    padding: 4px 9px 4px 5px;
  }
}

@media (max-width: 1100px) {
  .step-label {
    display: none;
  }

  .step-item.active .step-label {
    display: inline;
  }

  .step-pill {
    padding: 4px 6px;
  }

  .step-item.active .step-pill {
    padding: 5px 10px 5px 6px;
  }
}
</style>
