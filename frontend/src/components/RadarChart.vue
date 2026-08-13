<template>
  <div ref="el" :style="{ height, width }"></div>
</template>

<script setup>
import { onMounted, onBeforeUnmount, watch, ref } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: { type: Object, default: () => ({}) },
  height: { type: String, default: '320px' },
  width: { type: String, default: '100%' }
})

const el = ref(null)
let chart = null

const DIMENSIONS = [
  { key: 'knowledge', name: '基础知识' },
  { key: 'depth', name: '理解深度' },
  { key: 'expression', name: '表达条理' },
  { key: 'logic', name: '逻辑思维' },
  { key: 'expansion', name: '知识拓展' }
]

const render = () => {
  if (!chart) return
  const indicators = DIMENSIONS.map((d) => ({ name: d.name, max: 100 }))
  const value = DIMENSIONS.map((d) => props.data[d.key] ?? 0)
  chart.setOption({
    radar: {
      indicator: indicators,
      radius: '62%',
      splitArea: { areaStyle: { color: ['rgba(64,158,255,.03)', 'rgba(64,158,255,.06)'] } }
    },
    series: [
      {
        type: 'radar',
        data: [
          {
            value,
            name: '能力',
            areaStyle: { color: 'rgba(64,158,255,.25)' },
            lineStyle: { color: '#409EFF', width: 2 },
            itemStyle: { color: '#409EFF' }
          }
        ]
      }
    ],
    tooltip: { trigger: 'item' }
  })
}

onMounted(() => {
  chart = echarts.init(el.value)
  render()
})

watch(() => props.data, render, { deep: true })

onBeforeUnmount(() => {
  chart?.dispose()
})
</script>
