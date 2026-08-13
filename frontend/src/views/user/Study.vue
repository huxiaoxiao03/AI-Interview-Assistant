<template>
  <div class="study">
    <el-card shadow="never" style="max-width: 900px; margin: 0 auto">
      <template #header>
        <div class="header">
          <b>AI 学习建议</b>
          <div>
            <el-button type="primary" :loading="generating" @click="onGenerate">生成最新建议</el-button>
          </div>
        </div>
      </template>

      <div class="radar">
        <RadarChart :data="radar" height="300px" />
      </div>

      <template v-if="plans.length">
        <el-divider content-position="left">最近学习计划</el-divider>
        <div v-for="p in plans" :key="p.id" class="plan-card">
          <div class="plan-title">{{ p.title }}</div>
          <MarkdownViewer :content="p.content" />
        </div>
      </template>
      <el-empty v-else description="暂无学习计划，点击右上角「生成最新建议」" />
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { radarStats, generateAdvice, listLearningPlans } from '../../api/user'
import RadarChart from '../../components/RadarChart.vue'
import MarkdownViewer from '../../components/MarkdownViewer.vue'

const radar = ref({})
const plans = ref([])
const generating = ref(false)

onMounted(async () => {
  const r = await radarStats()
  radar.value = r.radar
  const data = await listLearningPlans({ page: 1, size: 5 })
  plans.value = data.items
})

const onGenerate = async () => {
  generating.value = true
  try {
    ElMessage.success('AI 正在生成学习建议…')
    const r = await radarStats()
    radar.value = r.radar
    await generateAdvice({})
    const data = await listLearningPlans({ page: 1, size: 5 })
    plans.value = data.items
    ElMessage.success('学习建议已生成')
  } finally {
    generating.value = false
  }
}
</script>

<style scoped>
.header { display: flex; justify-content: space-between; align-items: center; }
.radar { display: flex; justify-content: center; }
.plan-card { background: #f8fafc; border: 1px solid #e6eefb; border-radius: 8px; padding: 14px; margin-bottom: 12px; }
.plan-title { font-weight: 600; margin-bottom: 6px; color: #1f3b73; }
</style>
