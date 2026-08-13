<template>
  <div class="replay">
    <el-card shadow="never" style="max-width: 860px; margin: 0 auto">
      <template #header>
        <div class="header">
          <b>{{ session.title }}</b>
          <el-button size="small" @click="$router.push('/user/history')">返回</el-button>
        </div>
      </template>

      <div v-loading="loading">
        <el-timeline v-if="questions.length">
          <el-timeline-item
            v-for="q in questions" :key="q.id"
            :color="q.status === 'SCORED' ? '#67C23A' : '#E6A23C'"
            :timestamp="`第 ${q.order_no} 题 · ${q.status === 'SCORED' ? '已评分' : '未完成'}`"
          >
            <el-card shadow="never" class="q-card">
              <div class="q-title">
                <el-tag size="small">{{ typeLabel(q) }}</el-tag>
                <span style="font-weight:600; margin-left: 8px">
                  <MarkdownViewer :content="q.question_text" />
                </span>
              </div>

              <div class="item">
                <div class="label">我的回答</div>
                <MarkdownViewer :content="q.answer_text || '（未作答）'" />
              </div>

              <template v-if="q.follow_up_text">
                <div class="item ai">
                  <div class="label">面试官追问</div>
                  <MarkdownViewer :content="q.follow_up_text" />
                  <CollapsibleAnswer :content="q.follow_up_answer || ''" />
                </div>
                <div class="item">
                  <div class="label">追问回答</div>
                  <MarkdownViewer :content="q.follow_up_response || '（未作答）'" />
                </div>
              </template>

              <template v-if="q.status === 'SCORED'">
                <el-divider />
                <div class="score-line">
                  <span class="score" :style="{ color: scoreColor(q.score) }">{{ q.score }} 分</span>
                  <el-tag size="small">{{ q.score_grade }}</el-tag>
                </div>
                <div class="grid">
                  <div class="mini">
                    <div class="mini-title" style="color:#67C23A">优点</div>
                    <ul><li v-for="(s,i) in q.strengths" :key="i">{{ s }}</li></ul>
                  </div>
                  <div class="mini">
                    <div class="mini-title" style="color:#F56C6C">缺漏</div>
                    <ul><li v-for="(p,i) in q.problems" :key="i">{{ p }}</li></ul>
                  </div>
                  <div class="mini">
                    <div class="mini-title" style="color:#E6A23C">建议</div>
                    <ul><li v-for="(s,i) in q.suggestions" :key="i">{{ s }}</li></ul>
                  </div>
                </div>
              </template>
            </el-card>
          </el-timeline-item>
        </el-timeline>
        <el-empty v-else description="暂无题目" />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { getSession } from '../../api/user'
import MarkdownViewer from '../../components/MarkdownViewer.vue'
import CollapsibleAnswer from '../../components/CollapsibleAnswer.vue'

const route = useRoute()
const sessionId = route.params.sessionId
const session = ref({ title: '' })
const questions = ref([])
const loading = ref(true)

onMounted(async () => {
  try {
    const data = await getSession(sessionId)
    session.value = data.session
    questions.value = data.questions
  } finally {
    loading.value = false
  }
})

const typeLabel = (q) => ({ THEORY: '理论题', SCENE: '场景题', CODE: '代码题', QUIZ: '选择题' })[q.question_type] || '理论题'
const scoreColor = (s) => (s >= 85 ? '#67C23A' : s >= 70 ? '#409EFF' : s >= 60 ? '#E6A23C' : '#F56C6C')
</script>

<style scoped>
.header { display: flex; justify-content: space-between; align-items: center; }
.q-card { margin-bottom: 8px; }
.q-title { display: flex; gap: 8px; margin-bottom: 10px; }
.item { margin: 10px 0; }
.item.ai { background: #f4f8ff; padding: 10px; border-radius: 6px; }
.label { font-weight: 600; color: #606266; margin-bottom: 4px; font-size: 13px; }
.score-line { display: flex; align-items: center; gap: 10px; }
.score { font-size: 24px; font-weight: 700; }
.grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 10px; }
.mini { background: #fafafa; border-radius: 6px; padding: 8px 10px; }
.mini-title { font-weight: 600; font-size: 13px; }
.mini ul { margin: 4px 0 0; padding-left: 16px; }
.mini li { font-size: 13px; line-height: 1.7; }
</style>
