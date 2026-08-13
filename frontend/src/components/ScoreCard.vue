<template>
  <div class="score-card">
    <el-card shadow="never">
      <div class="score-header">
        <div class="score-main">
          <div class="score-num" :style="{ color: color }">{{ q.score }}</div>
          <div class="score-label">
            <el-tag :color="color" style="color:#fff;border:none">{{ q.score_grade }}</el-tag>
            <span>结构化评分</span>
          </div>
        </div>
        <div v-if="q.ability" class="score-radar">
          <RadarChart :data="q.ability" height="200px" width="220px" />
        </div>
      </div>
      <el-divider />
      <div class="block">
        <div class="block-title"><el-icon color="#67C23A"><CircleCheckFilled /></el-icon> 回答优点</div>
        <ul v-if="q.strengths?.length"><li v-for="(s, i) in q.strengths" :key="i">{{ s }}</li></ul>
        <el-empty v-else description="暂无" :image-size="50" />
      </div>
      <div class="block">
        <div class="block-title"><el-icon color="#F56C6C"><WarningFilled /></el-icon> 存在的缺漏</div>
        <ul v-if="q.problems?.length"><li v-for="(p, i) in q.problems" :key="i">{{ p }}</li></ul>
        <el-empty v-else description="暂无" :image-size="50" />
      </div>
      <div class="block">
        <div class="block-title"><el-icon color="#E6A23C"><TrendCharts /></el-icon> 改进建议</div>
        <ul v-if="q.suggestions?.length"><li v-for="(s, i) in q.suggestions" :key="i">{{ s }}</li></ul>
        <el-empty v-else description="暂无" :image-size="50" />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import RadarChart from './RadarChart.vue'

const props = defineProps({
  q: { type: Object, required: true }
})

const color = computed(() => {
  const s = Number(props.q.score) || 0
  if (s >= 85) return '#67C23A'
  if (s >= 70) return '#409EFF'
  if (s >= 60) return '#E6A23C'
  return '#F56C6C'
})
</script>

<style scoped>
.score-header { display: flex; align-items: center; gap: 24px; }
.score-main { display: flex; align-items: baseline; gap: 12px; }
.score-num { font-size: 44px; font-weight: 700; }
.score-label { display: flex; flex-direction: column; gap: 6px; color: #909399; }
.score-radar { margin-left: auto; }
.block { margin-top: 12px; }
.block-title { display: flex; align-items: center; gap: 6px; font-weight: 600; margin-bottom: 6px; }
.block ul { margin: 0; padding-left: 20px; }
.block li { line-height: 1.8; }
</style>
