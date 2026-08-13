<template>
  <div class="collapsible-answer">
    <el-button link type="primary" size="small" @click="show = !show">
      <el-icon style="margin-right: 4px">
        <component :is="show ? 'ArrowUp' : 'ArrowDown'" />
      </el-icon>
      {{ show ? '收起参考答案' : '查看参考答案' }}
    </el-button>
    <transition name="el-fade-in">
      <div v-if="show" class="answer-box">
        <MarkdownViewer :content="content" />
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import MarkdownViewer from './MarkdownViewer.vue'

defineProps({
  content: { type: String, default: '' }
})

const show = ref(false)
</script>

<style scoped>
.answer-box {
  margin-top: 8px;
  padding: 12px 14px;
  background: #f8fafc;
  border: 1px dashed #d9e4f2;
  border-radius: 6px;
}
</style>
