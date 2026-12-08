<template>
  <div class="result-stage animate-in">
    <!-- Top Delivery Action Banner -->
    <section class="delivery-bar surface-card">
      <div class="delivery-info">
        <div class="delivery-badges">
          <span class="done-badge">
            <Icon name="check-circle" :size="14" />
            <span>笔记成片已就绪</span>
          </span>
          <span class="summary-chip tabular-nums">约 {{ wordCount }} 字</span>
          <span v-if="validSlides.length > 0" class="summary-chip tabular-nums">
            {{ validSlides.length }} 张 3:4 配图
          </span>
          <span v-if="visualPoints.length > 0" class="summary-chip tabular-nums">
            {{ visualPoints.length }} 组视觉分镜
          </span>
        </div>
        <p v-if="displayWarning" class="partial-warning">
          <Icon name="alert" :size="14" />
          <span>{{ displayWarning }}</span>
        </p>
      </div>

      <div class="delivery-actions">
        <div class="mode-pills">
          <button
            type="button"
            class="mode-pill"
            :class="{ active: showcaseMode === 'xhs' }"
            @click="showcaseMode = 'xhs'"
          >
            <Icon name="smartphone" :size="14" />
            <span>小红书预览</span>
          </button>
          <button
            type="button"
            class="mode-pill"
            :class="{ active: showcaseMode === 'document' }"
            @click="showcaseMode = 'document'"
          >
            <Icon name="file-text" :size="14" />
            <span>图文资产</span>
          </button>
        </div>

        <button class="btn btn-secondary btn-sm" @click="copyXhsNote">
          <Icon :name="copiedArticle ? 'check' : 'copy'" :size="14" />
          <span>{{ copiedArticle ? '已复制文案' : '复制笔记文案' }}</span>
        </button>

        <button
          v-if="validSlides.length > 0"
          class="btn btn-secondary btn-sm"
          @click="downloadAllImages"
        >
          <Icon name="download" :size="14" />
          <span>下载配图</span>
        </button>

        <button class="btn btn-primary btn-sm" @click="$emit('reset')">
          <Icon name="plus" :size="14" />
          <span>开始新创作</span>
        </button>
      </div>
    </section>

    <!-- Mode 1: Xiaohongshu Live Preview + Visual Assets Side-by-Side -->
    <div v-if="showcaseMode === 'xhs'" class="xhs-showcase-grid">
      <!-- Left: Realistic Xiaohongshu Note Card -->
      <article class="xhs-phone-card surface-card">
        <!-- 3:4 Image Carousel -->
        <div v-if="currentSlide" class="xhs-carousel">
          <div class="carousel-stage" @click="openLightbox(activeSlide)">
            <img
              :src="currentSlide.url"
              :alt="currentSlide.label"
              class="carousel-img"
            />
            <span class="slide-badge">
              {{ currentSlide.shortLabel }}
            </span>
            <span class="slide-counter tabular-nums">
              {{ activeSlide + 1 }} / {{ validSlides.length }}
            </span>

            <button
              type="button"
              class="zoom-fab"
              title="查看大图"
              @click.stop="openLightbox(activeSlide)"
            >
              <Icon name="maximize" :size="14" />
            </button>

            <button
              v-if="validSlides.length > 1"
              type="button"
              class="carousel-nav prev"
              title="上一张"
              @click.stop="prevSlide"
            >
              <Icon name="chevron-left" :size="18" />
            </button>
            <button
              v-if="validSlides.length > 1"
              type="button"
              class="carousel-nav next"
              title="下一张"
              @click.stop="nextSlide"
            >
              <Icon name="chevron-right" :size="18" />
            </button>
          </div>

          <div v-if="validSlides.length > 1" class="carousel-thumbs">
            <button
              v-for="(slide, idx) in validSlides"
              :key="slide.slotIndex"
              type="button"
              class="thumb-btn"
              :class="{ active: activeSlide === idx }"
              @click="activeSlide = idx"
            >
              <img :src="slide.url" :alt="slide.label" />
            </button>
          </div>
        </div>

        <!-- Note Content Body -->
        <div class="xhs-note-body">
          <div class="xhs-author-row">
            <div class="xhs-avatar">{{ authorInitial }}</div>
            <div class="xhs-author-meta">
              <span class="xhs-author-name">{{ username || '红书创作者' }}</span>
              <span class="xhs-author-tag">AI 协作笔记预览</span>
            </div>
            <span class="xhs-follow-pill">关注</span>
          </div>

          <h2 class="xhs-note-title">{{ articleParts.title || selectedTopic || '小红书笔记' }}</h2>

          <div class="xhs-scroll-body md-body" v-html="noteBodyHtml"></div>

          <div class="xhs-engage-bar">
            <div class="engage-input">说点什么...</div>
            <div class="engage-icons">
              <span><Icon name="heart" :size="16" /> 1.2k</span>
              <span><Icon name="star" :size="16" /> 688</span>
              <span><Icon name="message" :size="16" /> 94</span>
            </div>
          </div>
        </div>
      </article>

      <!-- Right: Visual Assets & Storyboard Prompt Pairing -->
      <aside class="assets-column">
        <div class="surface-card assets-card">
          <div class="card-head">
            <div>
              <h3>视觉配图与分镜对照</h3>
              <p>每张 3:4 竖版配图均对应 AI 提取的视觉分镜提示词，缺失或不满意支持单张重画</p>
            </div>
            <span class="asset-count tabular-nums">{{ pairedVisuals.length }} 组</span>
          </div>

          <div v-if="pairedVisuals.length === 0" class="assets-empty">
            <Icon name="image" :size="28" />
            <p>本次创作未生成配图素材</p>
          </div>

          <div v-else class="paired-list">
            <div
              v-for="item in pairedVisuals"
              :key="item.slotIndex"
              class="paired-item"
              :class="{
                highlighted: currentSlide && currentSlide.slotIndex === item.slotIndex,
                'is-missing': !item.url && !isRegenerating(item.slotIndex)
              }"
              @click="selectSlideBySlot(item.slotIndex)"
            >
              <!-- Regenerating Shimmer Thumb -->
              <div v-if="isRegenerating(item.slotIndex)" class="paired-thumb regenerating">
                <span class="spinner spinner-sm"></span>
                <span>绘制中...</span>
              </div>

              <!-- Ready Image Thumb -->
              <div
                v-else-if="item.url"
                class="paired-thumb"
                @click.stop="openLightboxBySlot(item.slotIndex)"
              >
                <img :src="item.url" :alt="item.label" />
                <div class="thumb-hover-mask">
                  <Icon name="maximize" :size="16" />
                </div>
              </div>

              <!-- Missing Image Placeholder -->
              <button
                v-else
                type="button"
                class="paired-thumb missing"
                title="点击补画此配图"
                @click.stop="requestRegenerate(item)"
              >
                <Icon name="sparkles" :size="18" />
                <span>未生成</span>
                <span class="missing-cta">点击补画</span>
              </button>

              <div class="paired-info">
                <div class="paired-top">
                  <span class="paired-badge" :class="{ cover: item.slotIndex === 0 }">
                    {{ item.label }}
                  </span>
                  <div class="paired-btns">
                    <button
                      v-if="!item.url"
                      type="button"
                      class="mini-action primary"
                      :disabled="isRegenerating(item.slotIndex) || !item.prompt"
                      @click.stop="requestRegenerate(item)"
                    >
                      <span v-if="isRegenerating(item.slotIndex)" class="spinner mini-spinner"></span>
                      <Icon v-else name="sparkles" :size="13" />
                      <span>{{ isRegenerating(item.slotIndex) ? '绘制中...' : '生成此图' }}</span>
                    </button>

                    <button
                      v-else
                      type="button"
                      class="mini-action"
                      title="重新生成此图"
                      :disabled="isRegenerating(item.slotIndex) || !item.prompt"
                      @click.stop="requestRegenerate(item)"
                    >
                      <Icon name="refresh" :size="12" :class="{ spinning: isRegenerating(item.slotIndex) }" />
                      <span>重画</span>
                    </button>

                    <button
                      v-if="item.prompt"
                      type="button"
                      class="mini-action"
                      title="复制视觉描述"
                      @click.stop="copyPrompt(item.prompt, item.slotIndex)"
                    >
                      <Icon :name="copiedPromptIdx === item.slotIndex ? 'check' : 'copy'" :size="13" />
                      <span>{{ copiedPromptIdx === item.slotIndex ? '已复制' : '提示词' }}</span>
                    </button>

                    <a
                      v-if="item.url"
                      :href="item.url"
                      :download="getDownloadName(item.slotIndex)"
                      class="mini-action"
                      title="下载此配图"
                      @click.stop
                    >
                      <Icon name="download" :size="13" />
                      <span>下载</span>
                    </a>
                  </div>
                </div>
                <p class="paired-prompt">
                  {{ item.prompt || '已根据笔记氛围自动匹配视觉构图' }}
                </p>
              </div>
            </div>
          </div>
        </div>
      </aside>
    </div>

    <!-- Mode 2: Full Document & Gallery View -->
    <div v-else class="doc-mode-stack">
      <section class="surface-card doc-card">
        <div class="doc-toolbar">
          <div>
            <h3>最终成稿文案</h3>
            <p>{{ selectedTopic }}</p>
          </div>
          <div class="doc-toolbar-right">
            <div class="view-toggle">
              <button
                type="button"
                class="toggle-btn"
                :class="{ active: docFormat === 'preview' }"
                @click="docFormat = 'preview'"
              >
                排版视图
              </button>
              <button
                type="button"
                class="toggle-btn"
                :class="{ active: docFormat === 'raw' }"
                @click="docFormat = 'raw'"
              >
                Markdown 源码
              </button>
            </div>
            <button class="btn btn-secondary btn-sm" @click="copyXhsNote">
              <Icon :name="copiedArticle ? 'check' : 'copy'" :size="14" />
              <span>{{ copiedArticle ? '已复制' : '复制全文' }}</span>
            </button>
          </div>
        </div>

        <div class="doc-body">
          <div v-if="docFormat === 'preview'" class="md-body" v-html="fullArticleHtml"></div>
          <pre v-else class="raw-code">{{ articleContent }}</pre>
        </div>
      </section>

      <section v-if="pairedVisuals.length > 0" class="surface-card gallery-card">
        <div class="card-head">
          <div>
            <h3>高清配图画廊 (3:4)</h3>
            <p>点击任意图片可全屏放大查看，缺失配图可直接补画</p>
          </div>
        </div>
        <div class="gallery-grid">
          <div
            v-for="item in pairedVisuals"
            :key="item.slotIndex"
            class="gallery-item"
            :class="{ clickable: !!item.url }"
            @click="item.url && openLightboxBySlot(item.slotIndex)"
          >
            <div v-if="isRegenerating(item.slotIndex)" class="gallery-img-wrap placeholder">
              <span class="spinner"></span>
              <span>正在绘制 {{ item.label }}...</span>
            </div>
            <div v-else-if="item.url" class="gallery-img-wrap">
              <img :src="item.url" :alt="item.label" />
              <span class="gallery-tag">{{ item.label }}</span>
            </div>
            <div v-else class="gallery-img-wrap placeholder">
              <Icon name="image" :size="26" />
              <span>{{ item.label }}暂未生成</span>
              <button
                type="button"
                class="btn btn-primary btn-sm"
                :disabled="!item.prompt"
                @click.stop="requestRegenerate(item)"
              >
                <Icon name="sparkles" :size="13" />
                <span>生成此图</span>
              </button>
            </div>

            <div class="gallery-foot">
              <p class="gallery-caption">{{ item.prompt || item.label }}</p>
              <div class="gallery-actions">
                <button
                  v-if="item.url"
                  type="button"
                  class="mini-action"
                  :disabled="isRegenerating(item.slotIndex) || !item.prompt"
                  @click.stop="requestRegenerate(item)"
                >
                  <Icon name="refresh" :size="12" />
                  <span>重画</span>
                </button>
                <a
                  v-if="item.url"
                  :href="item.url"
                  :download="getDownloadName(item.slotIndex)"
                  class="mini-action"
                  @click.stop
                >
                  <Icon name="download" :size="13" />
                  <span>下载</span>
                </a>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>

    <!-- Fullscreen Lightbox Modal -->
    <Teleport to="body">
      <div
        v-if="lightboxSlide"
        class="lightbox-backdrop"
        @click.self="lightboxIndex = null"
      >
        <div class="lightbox-dialog animate-in">
          <button class="lightbox-close" title="关闭" @click="lightboxIndex = null">
            <Icon name="x" :size="20" />
          </button>

          <button
            v-if="validSlides.length > 1"
            class="lightbox-nav prev"
            @click="stepLightbox(-1)"
          >
            <Icon name="chevron-left" :size="22" />
          </button>

          <div class="lightbox-content">
            <img :src="lightboxSlide.url" :alt="lightboxSlide.label" />
            <div class="lightbox-bar">
              <div class="lightbox-meta">
                <span class="lightbox-pill">
                  {{ lightboxSlide.label }}
                  ({{ lightboxIndex + 1 }}/{{ validSlides.length }})
                </span>
                <p v-if="lightboxSlide.prompt">{{ lightboxSlide.prompt }}</p>
              </div>
              <a
                :href="lightboxSlide.url"
                :download="getDownloadName(lightboxSlide.slotIndex)"
                class="btn btn-primary btn-sm"
              >
                <Icon name="download" :size="14" />
                <span>下载原图</span>
              </a>
            </div>
          </div>

          <button
            v-if="validSlides.length > 1"
            class="lightbox-nav next"
            @click="stepLightbox(1)"
          >
            <Icon name="chevron-right" :size="22" />
          </button>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import Icon from './Icon.vue'
import {
  renderMarkdown,
  extractArticleParts,
  countArticleWords,
  toPlainXhsText
} from '../utils/markdown.js'

const props = defineProps({
  selectedTopic: {
    type: String,
    default: ''
  },
  articleContent: {
    type: String,
    default: ''
  },
  imageUrls: {
    type: Array,
    default: () => []
  },
  visualPoints: {
    type: Array,
    default: () => []
  },
  username: {
    type: String,
    default: ''
  },
  workflowError: {
    type: String,
    default: ''
  },
  regeneratingIndices: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['reset', 'regenerate-image', 'notify'])

const showcaseMode = ref('xhs') // 'xhs' | 'document'
const docFormat = ref('preview') // 'preview' | 'raw'
const activeSlide = ref(0)
const lightboxIndex = ref(null)
const copiedArticle = ref(false)
const copiedPromptIdx = ref(-1)

const authorInitial = computed(() => (props.username || '红').slice(0, 1).toUpperCase())
const wordCount = computed(() => countArticleWords(props.articleContent))
const articleParts = computed(() => extractArticleParts(props.articleContent, props.selectedTopic))
const noteBodyHtml = computed(() => renderMarkdown(articleParts.value.body || props.articleContent))
const fullArticleHtml = computed(() => renderMarkdown(props.articleContent))

const pairedVisuals = computed(() => {
  const count = Math.max(props.imageUrls.length, props.visualPoints.length)
  return Array.from({ length: count }, (_, idx) => ({
    slotIndex: idx,
    label: idx === 0 ? '封面图' : `配图 ${idx + 1}`,
    shortLabel: idx === 0 ? '封面' : `配图 ${idx + 1}`,
    url: props.imageUrls[idx] || '',
    prompt: props.visualPoints[idx] || ''
  }))
})

const validSlides = computed(() => pairedVisuals.value.filter(item => Boolean(item.url)))

const currentSlide = computed(() => {
  if (validSlides.value.length === 0) return null
  const safeIdx = Math.min(activeSlide.value, validSlides.value.length - 1)
  return validSlides.value[safeIdx] || null
})

const lightboxSlide = computed(() => {
  if (lightboxIndex.value === null) return null
  return validSlides.value[lightboxIndex.value] || null
})

const displayWarning = computed(() => {
  if (props.workflowError) return props.workflowError
  const missingCount = props.visualPoints.length - validSlides.value.length
  if (props.visualPoints.length > 0 && missingCount > 0) {
    return `有 ${missingCount} 张配图暂未生成，可在右侧对应分镜点击「生成此图」补画`
  }
  return ''
})

watch(
  () => validSlides.value.length,
  (len) => {
    if (len === 0) {
      activeSlide.value = 0
      lightboxIndex.value = null
    } else if (activeSlide.value >= len) {
      activeSlide.value = len - 1
    }
  }
)

function isRegenerating(slotIndex) {
  return props.regeneratingIndices.includes(slotIndex)
}

function requestRegenerate(item) {
  if (isRegenerating(item.slotIndex) || !item.prompt) return
  emit('regenerate-image', {
    index: item.slotIndex,
    prompt: item.prompt
  })
}

function selectSlideBySlot(slotIndex) {
  const idx = validSlides.value.findIndex(s => s.slotIndex === slotIndex)
  if (idx !== -1) {
    activeSlide.value = idx
  }
}

function openLightboxBySlot(slotIndex) {
  const idx = validSlides.value.findIndex(s => s.slotIndex === slotIndex)
  if (idx !== -1) {
    lightboxIndex.value = idx
  }
}

function prevSlide() {
  if (validSlides.value.length <= 1) return
  activeSlide.value = (activeSlide.value - 1 + validSlides.value.length) % validSlides.value.length
}

function nextSlide() {
  if (validSlides.value.length <= 1) return
  activeSlide.value = (activeSlide.value + 1) % validSlides.value.length
}

function openLightbox(idx) {
  if (!validSlides.value[idx]) return
  lightboxIndex.value = idx
}

function stepLightbox(delta) {
  if (lightboxIndex.value === null || validSlides.value.length <= 1) return
  lightboxIndex.value = (lightboxIndex.value + delta + validSlides.value.length) % validSlides.value.length
}

function getDownloadName(slotIndex) {
  return `xiaohongshu_${slotIndex === 0 ? 'cover' : `pic_${slotIndex + 1}`}.png`
}

async function copyXhsNote() {
  if (!props.articleContent) return
  try {
    const text =
      showcaseMode.value === 'document' && docFormat.value === 'raw'
        ? props.articleContent
        : toPlainXhsText(props.articleContent)
    await navigator.clipboard.writeText(text)
    copiedArticle.value = true
    emit('notify', { text: '笔记文案已复制，可直接粘贴到小红书发布', type: 'success' })
    setTimeout(() => {
      copiedArticle.value = false
    }, 2200)
  } catch {
    emit('notify', { text: '复制失败，请手动选中文本复制', type: 'error' })
  }
}

async function copyPrompt(prompt, slotIndex) {
  try {
    await navigator.clipboard.writeText(prompt)
    copiedPromptIdx.value = slotIndex
    emit('notify', { text: '视觉提示词已复制', type: 'success' })
    setTimeout(() => {
      copiedPromptIdx.value = -1
    }, 1800)
  } catch {
    emit('notify', { text: '复制失败', type: 'error' })
  }
}

function downloadAllImages() {
  validSlides.value.forEach((slide, idx) => {
    setTimeout(() => {
      const a = document.createElement('a')
      a.href = slide.url
      a.download = getDownloadName(slide.slotIndex)
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
    }, idx * 220)
  })
  emit('notify', { text: `开始下载 ${validSlides.value.length} 张高清配图`, type: 'info' })
}
</script>

<style scoped>
.result-stage {
  display: flex;
  flex-direction: column;
  gap: 18px;
  container-type: inline-size;
}

/* Delivery Bar */
.delivery-bar {
  padding: 16px 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  flex-wrap: wrap;
}

.delivery-badges {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.done-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 11px;
  border-radius: var(--radius-pill);
  background: var(--success-soft);
  color: var(--success);
  font-size: 12.5px;
  font-weight: 650;
}

.summary-chip {
  font-size: 12px;
  color: var(--ink-secondary);
  background: var(--bg-muted);
  padding: 4px 10px;
  border-radius: var(--radius-pill);
}

.partial-warning {
  margin-top: 8px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12.5px;
  color: var(--warning);
  background: var(--warning-soft);
  border: 1px solid var(--warning-border);
  padding: 4px 10px;
  border-radius: var(--radius-xs);
}

.delivery-actions {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.mode-pills {
  display: inline-flex;
  background: var(--bg-muted);
  padding: 3px;
  border-radius: 9px;
}

.mode-pill {
  border: none;
  background: transparent;
  padding: 5px 11px;
  border-radius: 6px;
  font-size: 12.5px;
  font-weight: 500;
  color: var(--ink-secondary);
  display: inline-flex;
  align-items: center;
  gap: 5px;
  cursor: pointer;
  transition: all 0.15s ease;
}

.mode-pill.active {
  background: var(--bg-surface);
  color: var(--ink-primary);
  font-weight: 600;
  box-shadow: var(--shadow-xs);
}

/* Mode 1: XHS Showcase Grid */
.xhs-showcase-grid {
  display: grid;
  grid-template-columns: minmax(260px, 340px) minmax(0, 1fr);
  gap: 18px;
  align-items: start;
}

.xhs-phone-card {
  overflow: hidden;
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-md);
}

.xhs-carousel {
  background: var(--bg-muted);
}

.carousel-stage {
  position: relative;
  width: 100%;
  aspect-ratio: 3 / 4;
  overflow: hidden;
  cursor: zoom-in;
  background: var(--bg-muted);
}

.carousel-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
  transition: transform 0.35s var(--ease-out);
}

.carousel-stage:hover .carousel-img {
  transform: scale(1.015);
}

.slide-badge {
  position: absolute;
  top: 12px;
  left: 12px;
  padding: 4px 10px;
  border-radius: var(--radius-pill);
  background: rgba(28, 25, 23, 0.68);
  backdrop-filter: blur(6px);
  color: #fff;
  font-size: 11.5px;
  font-weight: 600;
}

.slide-counter {
  position: absolute;
  top: 12px;
  right: 12px;
  padding: 4px 9px;
  border-radius: var(--radius-pill);
  background: rgba(28, 25, 23, 0.62);
  backdrop-filter: blur(6px);
  color: #fff;
  font-size: 11.5px;
  font-weight: 600;
}

.zoom-fab {
  position: absolute;
  right: 12px;
  bottom: 12px;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: none;
  background: rgba(28, 25, 23, 0.62);
  backdrop-filter: blur(6px);
  color: #fff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background 0.16s ease;
}

.zoom-fab:hover {
  background: rgba(255, 36, 66, 0.9);
}

.carousel-nav {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  width: 34px;
  height: 34px;
  border-radius: 50%;
  border: none;
  background: rgba(255, 255, 255, 0.86);
  color: var(--ink-primary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  box-shadow: var(--shadow-sm);
  transition: all 0.16s ease;
}

.carousel-nav:hover {
  background: #fff;
  transform: translateY(-50%) scale(1.06);
}

.carousel-nav.prev {
  left: 10px;
}

.carousel-nav.next {
  right: 10px;
}

.carousel-thumbs {
  display: flex;
  gap: 8px;
  padding: 10px 12px;
  background: var(--bg-surface-warm);
  border-bottom: 1px solid var(--border-subtle);
}

.thumb-btn {
  width: 48px;
  height: 60px;
  padding: 0;
  border-radius: 8px;
  overflow: hidden;
  border: 2px solid transparent;
  cursor: pointer;
  opacity: 0.65;
  transition: all 0.16s ease;
}

.thumb-btn:hover {
  opacity: 0.95;
}

.thumb-btn.active {
  border-color: var(--brand);
  opacity: 1;
}

.thumb-btn img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

/* Note Body */
.xhs-note-body {
  padding: 18px 20px 16px;
}

.xhs-author-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 14px;
}

.xhs-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: linear-gradient(135deg, #ff2442, #ff7070);
  color: #fff;
  font-size: 13px;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.xhs-author-meta {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  line-height: 1.25;
}

.xhs-author-name {
  font-size: 13.5px;
  font-weight: 650;
  color: var(--ink-primary);
}

.xhs-author-tag {
  font-size: 11px;
  color: var(--ink-muted);
}

.xhs-follow-pill {
  font-size: 12px;
  font-weight: 600;
  color: var(--brand);
  background: var(--brand-soft);
  padding: 4px 12px;
  border-radius: var(--radius-pill);
}

.xhs-note-title {
  font-size: 18px;
  font-weight: 750;
  color: var(--ink-primary);
  line-height: 1.4;
  margin-bottom: 12px;
}

.xhs-scroll-body {
  max-height: 460px;
  overflow-y: auto;
  padding-right: 4px;
  font-size: 14.5px;
}

.xhs-engage-bar {
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px solid var(--border-subtle);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.engage-input {
  flex: 1;
  background: var(--bg-muted);
  color: var(--ink-subtle);
  font-size: 12.5px;
  padding: 6px 12px;
  border-radius: var(--radius-pill);
}

.engage-icons {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 12px;
  color: var(--ink-secondary);
}

.engage-icons span {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

/* Right Assets Column */
.assets-card {
  padding: 20px;
}

.card-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 16px;
}

.card-head h3 {
  font-size: 16px;
  font-weight: 700;
  color: var(--ink-primary);
  margin-bottom: 3px;
}

.card-head p {
  font-size: 12.5px;
  color: var(--ink-muted);
}

.asset-count {
  font-size: 12px;
  font-weight: 600;
  color: var(--ink-secondary);
  background: var(--bg-muted);
  padding: 3px 10px;
  border-radius: var(--radius-pill);
  white-space: nowrap;
  flex-shrink: 0;
}

.assets-empty {
  text-align: center;
  padding: 40px 16px;
  color: var(--ink-muted);
}

.assets-empty p {
  margin-top: 8px;
  font-size: 13.5px;
}

.paired-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.paired-item {
  display: flex;
  gap: 14px;
  padding: 12px;
  border-radius: var(--radius-md);
  border: 1.5px solid var(--border-subtle);
  background: var(--bg-surface-warm);
  cursor: pointer;
  transition: all 0.18s ease;
}

.paired-item:hover {
  border-color: var(--border-strong);
  background: var(--bg-surface);
}

.paired-item.highlighted {
  border-color: var(--brand-border);
  background: #fffafb;
  box-shadow: 0 3px 12px rgba(255, 36, 66, 0.08);
}

.paired-item.is-missing {
  border-style: dashed;
  border-color: var(--warning-border);
  background: #fffdf9;
}

.paired-thumb {
  position: relative;
  width: 82px;
  aspect-ratio: 3 / 4;
  border-radius: 9px;
  overflow: hidden;
  flex-shrink: 0;
  background: var(--bg-muted);
  border: none;
  padding: 0;
}

.paired-thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.thumb-hover-mask {
  position: absolute;
  inset: 0;
  background: rgba(28, 25, 23, 0.45);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.16s ease;
}

.paired-thumb:hover .thumb-hover-mask {
  opacity: 1;
}

.paired-thumb.missing {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4px;
  color: var(--warning);
  background: var(--warning-soft);
  border: 1px dashed var(--warning-border);
  font-size: 11px;
  cursor: pointer;
  transition: all 0.16s ease;
}

.paired-thumb.missing:hover {
  background: var(--brand-soft);
  border-color: var(--brand-border);
  color: var(--brand);
}

.missing-cta {
  font-size: 10px;
  font-weight: 600;
  opacity: 0.85;
}

.paired-thumb.regenerating {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  font-size: 11px;
  color: var(--brand);
  background: linear-gradient(110deg, #fff1f3 20%, #fffafa 45%, #fff1f3 70%);
  background-size: 220% 100%;
  animation: shimmer 1.6s infinite linear;
}

.paired-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.paired-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 8px;
  flex-wrap: wrap;
}

.paired-badge {
  font-size: 11.5px;
  font-weight: 650;
  padding: 2px 9px;
  border-radius: var(--radius-pill);
  background: var(--bg-muted);
  color: var(--ink-secondary);
}

.paired-badge.cover {
  background: var(--brand-soft);
  color: var(--brand);
}

.paired-btns {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}

.mini-action {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 8px;
  border-radius: 6px;
  border: 1px solid var(--border-subtle);
  background: var(--bg-surface);
  color: var(--ink-secondary);
  font-size: 11.5px;
  font-weight: 500;
  text-decoration: none;
  white-space: nowrap;
  flex-shrink: 0;
  cursor: pointer;
  transition: all 0.15s ease;
}

.mini-action:hover:not(:disabled) {
  border-color: var(--brand-border);
  color: var(--brand);
  background: var(--brand-soft);
}

.mini-action:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}

.mini-action.primary {
  background: var(--brand);
  border-color: var(--brand);
  color: #ffffff;
  font-weight: 600;
}

.mini-action.primary:hover:not(:disabled) {
  background: var(--brand-hover);
  border-color: var(--brand-hover);
  color: #ffffff;
}

.mini-spinner {
  width: 12px;
  height: 12px;
  border-width: 1.8px;
  border-color: rgba(255, 255, 255, 0.35);
  border-top-color: #ffffff;
}

.spinning {
  animation: spin 0.9s linear infinite;
}

.paired-prompt {
  font-size: 13px;
  line-height: 1.65;
  color: var(--ink-secondary);
}

/* Mode 2: Document & Gallery */
.doc-mode-stack {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.doc-card {
  overflow: hidden;
}

.doc-toolbar {
  padding: 16px 22px;
  border-bottom: 1px solid var(--border-subtle);
  background: var(--bg-surface-warm);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.doc-toolbar h3 {
  font-size: 16px;
  font-weight: 700;
  color: var(--ink-primary);
}

.doc-toolbar p {
  font-size: 12.5px;
  color: var(--ink-muted);
}

.doc-toolbar-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.view-toggle {
  display: inline-flex;
  background: var(--bg-muted);
  padding: 3px;
  border-radius: 8px;
}

.toggle-btn {
  border: none;
  background: transparent;
  padding: 5px 11px;
  border-radius: 6px;
  font-size: 12.5px;
  color: var(--ink-secondary);
  cursor: pointer;
}

.toggle-btn.active {
  background: var(--bg-surface);
  color: var(--ink-primary);
  font-weight: 600;
  box-shadow: var(--shadow-xs);
}

.doc-body {
  padding: 26px 28px;
}

.raw-code {
  font-family: var(--font-mono);
  font-size: 13.5px;
  line-height: 1.75;
  white-space: pre-wrap;
  word-break: break-word;
  color: var(--ink-primary);
}

.gallery-card {
  padding: 22px;
}

.gallery-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.gallery-item {
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  overflow: hidden;
  background: var(--bg-surface-warm);
  transition: transform 0.18s ease, box-shadow 0.18s ease;
}

.gallery-item.clickable {
  cursor: zoom-in;
}

.gallery-item:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.gallery-img-wrap {
  position: relative;
  aspect-ratio: 3 / 4;
  overflow: hidden;
}

.gallery-img-wrap.placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 16px;
  text-align: center;
  color: var(--ink-muted);
  font-size: 13px;
  background: var(--bg-muted);
}

.gallery-img-wrap img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.gallery-tag {
  position: absolute;
  top: 10px;
  left: 10px;
  padding: 3px 9px;
  border-radius: var(--radius-pill);
  background: rgba(28, 25, 23, 0.7);
  color: #fff;
  font-size: 11px;
  font-weight: 600;
}

.gallery-foot {
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  background: var(--bg-surface);
}

.gallery-caption {
  font-size: 12.5px;
  color: var(--ink-secondary);
  line-height: 1.55;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.gallery-actions {
  display: flex;
  align-items: center;
  gap: 6px;
}

/* Lightbox */
.lightbox-backdrop {
  position: fixed;
  inset: 0;
  z-index: 260;
  background: rgba(12, 11, 10, 0.86);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
}

.lightbox-dialog {
  position: relative;
  max-width: 820px;
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.lightbox-close {
  position: fixed;
  top: 20px;
  right: 24px;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

.lightbox-close:hover {
  background: rgba(255, 255, 255, 0.22);
}

.lightbox-nav {
  width: 42px;
  height: 42px;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(255, 255, 255, 0.12);
  color: #fff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  flex-shrink: 0;
  margin: 0 12px;
}

.lightbox-nav:hover {
  background: rgba(255, 255, 255, 0.24);
}

.lightbox-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 14px;
  max-width: 560px;
  width: 100%;
}

.lightbox-content img {
  max-height: 76vh;
  max-width: 100%;
  border-radius: var(--radius-lg);
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.5);
  object-fit: contain;
}

.lightbox-bar {
  width: 100%;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: var(--radius-md);
  padding: 12px 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  color: #fff;
}

.lightbox-meta {
  flex: 1;
  min-width: 0;
}

.lightbox-pill {
  display: inline-block;
  font-size: 11.5px;
  font-weight: 600;
  color: #ffd4db;
  margin-bottom: 4px;
}

.lightbox-meta p {
  font-size: 12.5px;
  color: rgba(255, 255, 255, 0.85);
  line-height: 1.5;
}

@container (max-width: 660px) {
  .xhs-showcase-grid {
    grid-template-columns: 1fr;
  }

  .xhs-phone-card {
    max-width: 380px;
    width: 100%;
    margin: 0 auto;
  }

  .gallery-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 640px) {
  .gallery-grid {
    grid-template-columns: 1fr;
  }

  .paired-item {
    flex-direction: column;
  }

  .paired-thumb {
    width: 100%;
    max-width: 220px;
  }
}
</style>
