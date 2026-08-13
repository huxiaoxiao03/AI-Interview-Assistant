<template>
  <div class="md" v-html="html"></div>
</template>

<script setup>
import { computed } from 'vue'
import { marked } from 'marked'

const props = defineProps({
  content: { type: String, default: '' }
})

marked.setOptions({ breaks: true, gfm: true })

const html = computed(() => marked.parse(props.content || ''))
</script>

<style scoped>
.md { line-height: 1.7; word-break: break-word; }
.md :deep(p) { margin: 0 0 8px; }
.md :deep(ul), .md :deep(ol) { padding-left: 20px; margin: 4px 0; }
.md :deep(code) { background: #f0f2f5; padding: 2px 5px; border-radius: 3px; font-size: 13px; }
.md :deep(pre) { background: #f6f8fa; padding: 12px; border-radius: 6px; overflow-x: auto; }
.md :deep(pre code) { background: transparent; padding: 0; }
.md :deep(blockquote) { margin: 8px 0; padding: 4px 12px; border-left: 3px solid #409EFF; color: #606266; background: #f8fafc; }
.md :deep(h1), .md :deep(h2), .md :deep(h3) { margin: 10px 0 6px; }
</style>
