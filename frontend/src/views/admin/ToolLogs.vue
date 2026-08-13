<template>
  <div class="tool-logs">
    <el-card shadow="never" style="margin-bottom:16px">
      <div class="stats">
        <div v-for="s in statItems" :key="s.tool_name" class="st">
          <b>{{ s.count }}</b><span>{{ s.tool_name }}</span>
        </div>
        <el-empty v-if="!statItems.length" description="暂无工具调用记录" :image-size="60" />
      </div>
    </el-card>

    <el-card shadow="never">
      <div class="toolbar">
        <el-select v-model="filters.tool_name" placeholder="工具名" clearable style="width:220px" @change="load">
          <el-option value="query_question_bank" label="query_question_bank(查题库)" />
          <el-option value="save_learning_plan" label="save_learning_plan(存学习计划)" />
        </el-select>
        <el-select v-model="filters.success" placeholder="结果" clearable style="width:100px" @change="load">
          <el-option label="成功" :value="1" />
          <el-option label="失败" :value="0" />
        </el-select>
        <el-button type="primary" @click="load">查询</el-button>
      </div>

      <el-table :data="items" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="tool_name" label="工具名" width="200" />
        <el-table-column label="参数" min-width="200">
          <template #default="{ row }">{{ pretty(row.arguments) }}</template>
        </el-table-column>
        <el-table-column label="结果" min-width="220">
          <template #default="{ row }">{{ pretty(row.result) }}</template>
        </el-table-column>
        <el-table-column prop="latency_ms" label="耗时(ms)" width="90" />
        <el-table-column prop="success" label="结果" width="80">
          <template #default="{ row }">
            <el-tag size="small" :type="row.success === 1 ? 'success' : 'danger'">{{ row.success === 1 ? '成功' : '失败' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="session_id" label="会话" width="80" />
        <el-table-column prop="created_at" label="时间" width="165">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-model:current-page="page" :page-size="size" :total="total" layout="prev, pager, next"
        @current-change="load" style="margin-top:16px; justify-content:center" />
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { adminListToolLogs, adminToolLogStats } from '../../api/admin'

const items = ref([])
const statItems = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const loading = ref(false)
const filters = reactive({ tool_name: null, success: null })

onMounted(() => {
  load()
  loadStats()
})

async function load() {
  loading.value = true
  try {
    const data = await adminListToolLogs({ page: page.value, size: size.value, ...filters })
    items.value = data.items
    total.value = data.total
  } finally {
    loading.value = false
  }
}

async function loadStats() {
  statItems.value = await adminToolLogStats()
}

const formatTime = (t) => (t ? t.replace('T', ' ').slice(0, 19) : '-')
const pretty = (s) => {
  if (!s) return ''
  try {
    const parsed = JSON.parse(s)
    const str = JSON.stringify(parsed)
    return str.length > 100 ? str.slice(0, 100) + '…' : str
  } catch {
    return s.length > 100 ? s.slice(0, 100) + '…' : s
  }
}
</script>

<style scoped>
.stats { display: flex; gap: 32px; flex-wrap: wrap; }
.st { display: flex; flex-direction: column; align-items: center; }
.st b { font-size: 22px; }
.st span { color: #909399; font-size: 12px; }
.toolbar { display: flex; gap: 10px; margin-bottom: 16px; }
</style>
