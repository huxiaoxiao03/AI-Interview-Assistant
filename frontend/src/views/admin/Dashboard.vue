<template>
  <div class="dashboard">
    <el-row :gutter="16">
      <el-col :span="6">
        <el-card shadow="never" class="stat-card"><div class="s-num">{{ overview.total }}</div><div>AI 调用总数</div></el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="never" class="stat-card"><div class="s-num success">{{ overview.success_rate }}%</div><div>成功率</div></el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="never" class="stat-card"><div class="s-num warn">{{ overview.total_tokens }}</div><div>Token 消耗</div></el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="never" class="stat-card"><div class="s-num info">{{ overview.tool_call_count }}</div><div>工具调用次数</div></el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="14">
        <el-card shadow="never">
          <template #header><b>AI 调用趋势</b></template>
          <div ref="trendEl" style="height: 320px"></div>
        </el-card>
      </el-col>
      <el-col :span="10">
        <el-card shadow="never">
          <template #header><b>按模型统计</b></template>
          <div ref="modelEl" style="height: 320px"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import * as echarts from 'echarts'
import { adminAiLogOverview, adminAiLogTrend, adminAiLogByModel } from '../../api/admin'

const overview = ref({ total: 0, success_rate: 0, total_tokens: 0, tool_call_count: 0 })
const trendEl = ref(null)
const modelEl = ref(null)
let chart1 = null
let chart2 = null

onMounted(async () => {
  overview.value = await adminAiLogOverview({})
  const trend = await adminAiLogTrend({ range: 'hour' })
  const byModel = await adminAiLogByModel({})

  chart1 = echarts.init(trendEl.value)
  chart1.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['调用次数', 'Token'] },
    grid: { left: 50, right: 50, top: 40, bottom: 30 },
    xAxis: { type: 'category', data: trend.map((t) => t.bucket) },
    yAxis: [{ type: 'value', name: '次数' }, { type: 'value', name: 'Token' }],
    series: [
      { name: '调用次数', type: 'line', smooth: true, data: trend.map((t) => t.count), areaStyle: { opacity: 0.15 } },
      { name: 'Token', type: 'bar', yAxisIndex: 1, data: trend.map((t) => t.tokens) }
    ]
  })

  chart2 = echarts.init(modelEl.value)
  chart2.setOption({
    tooltip: { trigger: 'item' },
    series: [
      {
        type: 'pie',
        radius: ['35%', '62%'],
        label: { formatter: '{b}\n{d}%' },
        data: byModel.map((m) => ({ name: m.model_name, value: m.count }))
      }
    ]
  })
})

onBeforeUnmount(() => {
  chart1?.dispose()
  chart2?.dispose()
})
</script>

<style scoped>
.stat-card { text-align: center; padding: 10px; }
.s-num { font-size: 30px; font-weight: 700; color: #1f3b73; }
.s-num.success { color: #67C23A; }
.s-num.warn { color: #E6A23C; }
.s-num.info { color: #409EFF; }
</style>
