<template>
  <Teleport to="body">
    <div v-if="visible" class="modal-backdrop" @click.self="$emit('cancel')">
      <div class="modal-card animate-in" role="dialog" aria-modal="true">
        <div class="modal-icon">
          <Icon name="trash" :size="20" />
        </div>
        <h3 class="modal-title">{{ title }}</h3>
        <p class="modal-desc">{{ description }}</p>
        <div class="modal-actions">
          <button class="btn btn-secondary" @click="$emit('cancel')">取消</button>
          <button class="btn btn-danger" @click="$emit('confirm')">确认删除</button>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import Icon from './Icon.vue'

defineProps({
  visible: {
    type: Boolean,
    default: false
  },
  title: {
    type: String,
    default: '确认删除？'
  },
  description: {
    type: String,
    default: '删除后该历史记录将无法恢复。'
  }
})

defineEmits(['confirm', 'cancel'])
</script>

<style scoped>
.modal-backdrop {
  position: fixed;
  inset: 0;
  z-index: 200;
  background: rgba(28, 25, 23, 0.42);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.modal-card {
  width: 100%;
  max-width: 390px;
  background: var(--bg-surface);
  border-radius: var(--radius-lg);
  padding: 26px;
  box-shadow: var(--shadow-lg);
  border: 1px solid var(--border-subtle);
}

.modal-icon {
  width: 42px;
  height: 42px;
  border-radius: 12px;
  background: var(--danger-soft);
  color: var(--danger);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 14px;
}

.modal-title {
  font-size: 17px;
  font-weight: 700;
  color: var(--ink-primary);
  margin-bottom: 8px;
}

.modal-desc {
  font-size: 13.5px;
  color: var(--ink-secondary);
  line-height: 1.6;
  margin-bottom: 22px;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
</style>
