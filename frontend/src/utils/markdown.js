/**
 * Lightweight, XSS-safe Markdown renderer tailored for Xiaohongshu content.
 * Supports headings, bold/italic, lists, blockquotes, fenced code, inline code,
 * horizontal rules, and Xiaohongshu #hashtag pills.
 */

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

function renderInline(text) {
  let out = escapeHtml(text)

  // Inline code first so contents are protected
  const codeTokens = []
  out = out.replace(/`([^`]+)`/g, (_, code) => {
    const idx = codeTokens.length
    codeTokens.push(`<code>${code}</code>`)
    return `__CODE_TOKEN_${idx}__`
  })

  // Bold & Italic
  out = out.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
  out = out.replace(/__(.+?)__/g, '<strong>$1</strong>')
  out = out.replace(/(?<!\*)\*([^*]+?)\*(?!\*)/g, '<em>$1</em>')

  // Xiaohongshu hashtags: #标签名 or #标签名[话题]#
  out = out.replace(
    /(^|[\s，。！？、])(#[^\s#<>&]{1,28}(?:\[话题\]#)?)/g,
    '$1<span class="xhs-hashtag">$2</span>'
  )

  // Restore inline code
  out = out.replace(/__CODE_TOKEN_(\d+)__/g, (_, i) => codeTokens[Number(i)])

  return out
}

export function renderMarkdown(markdown) {
  if (!markdown) return ''

  const normalized = String(markdown).replace(/\r\n/g, '\n')
  const lines = normalized.split('\n')
  const html = []

  let inCodeBlock = false
  let codeLines = []
  let listType = null // 'ul' | 'ol'
  let paragraphLines = []

  const flushParagraph = () => {
    if (paragraphLines.length === 0) return
    html.push(`<p>${paragraphLines.map(renderInline).join('<br />')}</p>`)
    paragraphLines = []
  }

  const closeList = () => {
    if (!listType) return
    html.push(`</${listType}>`)
    listType = null
  }

  for (const rawLine of lines) {
    const trimmed = rawLine.trim()

    // Fenced code blocks
    if (trimmed.startsWith('```')) {
      flushParagraph()
      closeList()
      if (!inCodeBlock) {
        inCodeBlock = true
        codeLines = []
      } else {
        html.push(`<pre><code>${escapeHtml(codeLines.join('\n'))}</code></pre>`)
        inCodeBlock = false
        codeLines = []
      }
      continue
    }

    if (inCodeBlock) {
      codeLines.push(rawLine)
      continue
    }

    // Blank line
    if (!trimmed) {
      flushParagraph()
      closeList()
      continue
    }

    // Horizontal rule
    if (/^(-{3,}|\*{3,}|_{3,})$/.test(trimmed)) {
      flushParagraph()
      closeList()
      html.push('<hr />')
      continue
    }

    // Headings (#, ##, ###)
    const headingMatch = trimmed.match(/^(#{1,3})\s+(.+)$/)
    if (headingMatch) {
      flushParagraph()
      closeList()
      const level = headingMatch[1].length
      html.push(`<h${level}>${renderInline(headingMatch[2])}</h${level}>`)
      continue
    }

    // Blockquote
    const quoteMatch = trimmed.match(/^>\s?(.*)$/)
    if (quoteMatch) {
      flushParagraph()
      closeList()
      html.push(`<blockquote>${renderInline(quoteMatch[1])}</blockquote>`)
      continue
    }

    // Unordered list
    const ulMatch = trimmed.match(/^[-*•]\s+(.+)$/)
    if (ulMatch) {
      flushParagraph()
      if (listType !== 'ul') {
        closeList()
        html.push('<ul>')
        listType = 'ul'
      }
      html.push(`<li>${renderInline(ulMatch[1])}</li>`)
      continue
    }

    // Ordered list
    const olMatch = trimmed.match(/^\d+[\.\)]\s+(.+)$/)
    if (olMatch) {
      flushParagraph()
      if (listType !== 'ol') {
        closeList()
        html.push('<ol>')
        listType = 'ol'
      }
      html.push(`<li>${renderInline(olMatch[1])}</li>`)
      continue
    }

    // Regular paragraph line
    closeList()
    paragraphLines.push(trimmed)
  }

  flushParagraph()
  closeList()
  if (inCodeBlock && codeLines.length > 0) {
    html.push(`<pre><code>${escapeHtml(codeLines.join('\n'))}</code></pre>`)
  }

  return html.join('\n')
}

/**
 * Extract article headline (first H1/H2 or fallback) and body without duplicating H1
 */
export function extractArticleParts(markdown, fallbackTitle = '') {
  if (!markdown) {
    return { title: fallbackTitle, body: '' }
  }
  const lines = String(markdown).replace(/\r\n/g, '\n').split('\n')
  const firstNonEmptyIdx = lines.findIndex(line => line.trim().length > 0)
  if (firstNonEmptyIdx === -1) {
    return { title: fallbackTitle, body: '' }
  }
  const firstLine = lines[firstNonEmptyIdx].trim()
  const h1Match = firstLine.match(/^#\s+(.+)$/)
  if (h1Match) {
    const rest = lines.slice(firstNonEmptyIdx + 1).join('\n').trim()
    return { title: h1Match[1].trim(), body: rest }
  }
  return { title: fallbackTitle, body: markdown }
}

/**
 * Count meaningful characters (excluding markdown syntax & whitespace)
 */
export function countArticleWords(markdown) {
  if (!markdown) return 0
  const plain = String(markdown)
    .replace(/```[\s\S]*?```/g, '')
    .replace(/[#*_>`~\-\[\]()]/g, '')
    .replace(/\s+/g, '')
  return plain.length
}

/**
 * Convert markdown into clean Xiaohongshu-ready plain text for one-click copy
 */
export function toPlainXhsText(markdown) {
  if (!markdown) return ''
  return String(markdown)
    .replace(/\r\n/g, '\n')
    .replace(/^#{1,3}\s+/gm, '')
    .replace(/\*\*(.+?)\*\*/g, '$1')
    .replace(/__(.+?)__/g, '$1')
    .replace(/^>\s?/gm, '「')
    .trim()
}
