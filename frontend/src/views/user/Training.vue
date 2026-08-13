<template>
  <div class="training">
    <el-card shadow="never" class="progress-bar">
      <div class="progress-info">
        <span class="title">{{ session.title }}</span>
        <el-progress :percentage="progress" style="flex: 1; max-width: 400px" />
        <span class="count">{{ session.answered_count }}/{{ session.total_count }} 题已评分</span>
      </div>
    </el-card>

    <div v-if="loading" class="center-loading">
      <el-skeleton :rows="5" animated style="max-width: 720px" />
    </div>

    <el-card v-else-if="current" shadow="never" class="question-card">
      <template #header>
        <div class="q-header">
          <div>
            <el-tag size="small" type="info">{{ typeLabel }}</el-tag>
            <el-tag size="small" style="margin-left: 6px">{{ current.difficulty_label }}</el-tag>
            <span style="margin-left: 8px; color: #909399">第 {{ current.order_no }} 题</span>
          </div>
          <div class="q-actions">
            <el-button size="small" @click="onQuit">结束训练</el-button>
          </div>
        </div>
      </template>

      <!-- 题干 -->
      <div class="question-title">
        <MarkdownViewer :content="current.question_text" />
      </div>

      <!-- 阶段一：答题 -->
      <template v-if="stage === 'question'">
        <el-input type="textarea" :rows="7" v-model="answerText" placeholder="输入你的回答，尽量结构化、有深度…" />
        <div class="actions">
          <el-button type="primary" :loading="aiLoading" @click="onSubmitAnswer">提交回答</el-button>
        </div>
      </template>

      <!-- 阶段二：追问 -->
      <template v-else-if="stage === 'followup'">
        <el-alert type="info" :closable="false" class="followup-alert">
          <template #title>
            <b><el-icon><ChatDotRound /></el-icon> 面试官追问：</b>{{ current.follow_up_text }}
          </template>
        </el-alert>
        <CollapsibleAnswer :content="current.follow_up_answer" />
        <div class="followup-intent" v-if="current.follow_up_intent">
          追问意图：{{ current.follow_up_intent }}
        </div>
        <el-input type="textarea" :rows="5" v-model="followUpText" placeholder="回答追问…" />
        <div class="actions">
          <el-button type="primary" :loading="aiLoading" @click="onSubmitFollowUp">提交追问回答</el-button>
          <el-button :disabled="aiLoading" @click="onSkipFollowUp">跳过</el-button>
        </div>
      </template>

      <!-- 阶段三：评分 -->
      <template v-else>
        <ScoreCard :q="current" />
        <div class="actions">
          <el-button @click="onAddWrong">
            <el-icon style="margin-right: 4px"><Star /></el-icon>收藏错题
          </el-button>
          <el-button type="primary" @click="onNext" :disabled="nextLoading">
            {{ hasNext ? '下一题' : '生成整场报告' }}
            <el-icon style="margin-left: 4px"><Right /></el-icon>
          </el-button>
        </div>
      </template>
    </el-card>

    <el-empty v-else description="本场训练已全部完成" style="margin-top: 60px">
      <el-button type="primary" @click="onGoReport">查看整场报告</el-button>
    </el-empty>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  getSession,
  getNextQuestion,
  submitAnswer,
  submitFollowUp,
  finishSession,
  addWrongQuestion
} from '../../api/user'
import ScoreCard from '../../components/ScoreCard.vue'
import MarkdownViewer from '../../components/MarkdownViewer.vue'
import CollapsibleAnswer from '../../components/CollapsibleAnswer.vue'

const route = useRoute()
const router = useRouter()
const sessionId = route.params.sessionId

const session = ref({ title: '', total_count: 0, answered_count: 0 })
const current = ref(null) // 当前题（含答案/追问/评分）
const stage = ref('question') // question | followup | scored
const loading = ref(true)
const aiLoading = ref(false)
const nextLoading = ref(false)

const answerText = ref('')
const followUpText = ref('')

const progress = computed(() =>
  Math.round(((session.value.answered_count || 0) / (session.value.total_count || 1)) * 100)
)
const hasNext = computed(() => session.value.answered_count < session.value.total_count)
const typeLabel = computed(
  () => ({ THEORY: '理论题', SCENE: '场景题', CODE: '代码题', QUIZ: '选择题' })[current.value?.question_type] || '理论题'
)

onMounted(load)

async function load() {
  loading.value = true
  try {
    const data = await getSession(sessionId)
    session.value = data.session
    if (data.session.status === 'FINISHED') {
      current.value = null
      return
    }
    const q = await getNextQuestion(sessionId)
    if (!q) {
      current.value = null
      return
    }
    setCurrent(q)
  } finally {
    loading.value = false
  }
}

function setCurrent(q) {
  current.value = q
  answerText.value = q.answer_text || ''
  followUpText.value = q.follow_up_response || ''
  if (q.status === 'SCORED') {
    stage.value = 'scored'
  } else if (q.follow_up_text) {
    stage.value = 'followup'
  } else {
    stage.value = 'question'
  }
}

async function onSubmitAnswer() {
  if (!answerText.value.trim()) {
    ElMessage.warning('请先输入回答')
    return
  }
  aiLoading.value = true
  try {
    const result = await submitAnswer(sessionId, current.value.id, answerText.value)
    current.value.follow_up_text = result.follow_up_text
    current.value.follow_up_answer = result.follow_up_answer
    current.value.follow_up_intent = result.follow_up_intent
    stage.value = 'followup'
  } finally {
    aiLoading.value = false
  }
}

async function onSubmitFollowUp() {
  aiLoading.value = true
  try {
    const result = await submitFollowUp(sessionId, current.value.id, followUpText.value)
    const sq = result.score_result
    current.value.score = sq.score
    current.value.score_grade = sq.score_grade
    current.value.strengths = sq.strengths
    current.value.problems = sq.problems
    current.value.suggestions = sq.suggestions
    current.value.ability = sq.ability
    current.value.status = 'SCORED'
    session.value.answered_count += 1
    stage.value = 'scored'
  } finally {
    aiLoading.value = false
  }
}

async function onSkipFollowUp() {
  followUpText.value = '（未作答）'
  await onSubmitFollowUp()
}

async function onNext() {
  if (hasNext.value) {
    nextLoading.value = true
    try {
      const q = await getNextQuestion(sessionId)
      if (q) {
        setCurrent(q)
      } else {
        current.value = null
      }
    } finally {
      nextLoading.value = false
    }
  } else {
    await onQuit()
  }
}

async function onQuit() {
  loading.value = true
  try {
    await finishSession(sessionId)
    ElMessage.success('整场报告已生成')
    onGoReport()
  } catch (e) {
    // 报告失败也可进入历史
    router.push('/user/history')
  } finally {
    loading.value = false
  }
}

function onGoReport() {
  router.push(`/user/report/${sessionId}`)
}

async function onAddWrong() {
  await addWrongQuestion(current.value.id)
  ElMessage.success('已收藏到错题本')
}
</script>

<style scoped>
.training { max-width: 860px; margin: 0 auto; }
.progress-bar { margin-bottom: 16px; }
.progress-info { display: flex; align-items: center; gap: 20px; }
.progress-info .title { font-weight: 600; white-space: nowrap; }
.progress-info .count { color: #909399; white-space: nowrap; font-size: 13px; }
.center-loading { padding: 40px; }
.q-header { display: flex; justify-content: space-between; align-items: center; }
.question-title { font-size: 16px; font-weight: 600; margin: 8px 0 16px; }
.actions { display: flex; gap: 12px; margin-top: 16px; justify-content: flex-end; }
.followup-alert { margin-bottom: 10px; }
.followup-intent { color: #909399; font-size: 13px; margin-bottom: 8px; }
</style>
