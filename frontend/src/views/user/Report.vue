<template>
  <div class="report">
    <el-card shadow="never" style="max-width: 900px; margin: 0 auto">
      <template #header>
        <div class="header">
          <div>
            <b>{{ report?.session?.title }}</b>
            <div class="sub">训练总结报告</div>
          </div>
          <el-button @click="$router.push('/user/history')">返回历史</el-button>
        </div>
      </template>

      <div v-if="!report" class="loading"><el-skeleton :rows="5" animated /></div>

      <template v-else-if="!report.report">
        <el-empty description="报告尚未生成" />
      </template>

      <template v-else>
        <div class="summary">
          <div class="big-score">{{ report.report.overall_score }}</div>
          <div class="grade">
            <el-tag :color="gradeColor" style="color:#fff;border:none" size="large">{{ report.report.grade }}</el-tag>
          </div>
          <div class="summary-text">
            <MarkdownViewer :content="report.report.summary" />
          </div>
        </div>

        <el-divider content-position="left">能力雷达</el-divider>
        <div class="radar-box">
          <RadarChart :data="report.radar || {}" height="340px" />
        </div>

        <template v-if="report.report.dimensions?.length">
          <el-divider content-position="left">分维度评估</el-divider>
          <div class="dims">
            <div v-for="d in report.report.dimensions" :key="d.name" class="dim">
              <span>{{ d.name }}</span>
              <el-progress :percentage="Number(d.score) || 0" style="flex:1" />
              <b>{{ d.score }}</b>
            </div>
          </div>
        </template>

        <template v-if="report.report.weaknesses?.length">
          <el-divider content-position="left">薄弱环节</el-divider>
          <ul class="weak">
            <li v-for="(w, i) in report.report.weaknesses" :key="i">{{ w }}</li>
          </ul>
        </template>

        <template v-if="report.report.next_steps?.length">
          <el-divider content-position="left">下一步建议</el-divider>
          <ul class="next">
            <li v-for="(n, i) in report.report.next_steps" :key="i">{{ n }}</li>
          </ul>
        </template>

        <div class="actions">
          <el-button type="primary" @click="onGoReplay">回放答题过程</el-button>
          <el-button @click="onGenerateAdvice">AI 生成学习建议</el-button>
        </div>
      </template>
    </el-card>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getSessionReport, generateAdvice } from '../../api/user'
import RadarChart from '../../components/RadarChart.vue'
import MarkdownViewer from '../../components/MarkdownViewer.vue'

const route = useRoute()
const router = useRouter()
const sessionId = route.params.sessionId
const report = ref(null)

const gradeColor = computed(() => {
  const g = report.value?.report?.grade
  if (g === '优') return '#67C23A'
  if (g === '良') return '#409EFF'
  if (g === '中') return '#E6A23C'
  return '#F56C6C'
})

onMounted(async () => {
  report.value = await getSessionReport(sessionId)
})

const onGoReplay = () => router.push(`/user/replay/${sessionId}`)

const onGenerateAdvice = async () => {
  ElMessage.success('正在生成学习建议…')
  await generateAdvice({ session_id: sessionId })
  ElMessage.success('学习建议已生成，可在「学习建议」页查看')
  router.push('/user/study')
}
</script>

<style scoped>
.header { display: flex; justify-content: space-between; align-items: center; }
.sub { color: #909399; font-size: 13px; margin-top: 2px; }
.summary { display: flex; align-items: center; gap: 24px; }
.big-score { font-size: 56px; font-weight: 800; color: #1f3b73; }
.summary-text { flex: 1; }
.radar-box { display: flex; justify-content: center; }
.dims { display: flex; flex-direction: column; gap: 14px; }
.dim { display: flex; align-items: center; gap: 12px; }
.dim span { width: 90px; text-align: right; }
.dim b { width: 40px; text-align: left; }
.weak, .next { padding-left: 20px; line-height: 1.9; }
.actions { display: flex; justify-content: center; gap: 12px; margin-top: 24px; }
</style>
