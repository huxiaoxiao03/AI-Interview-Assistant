<template>
  <div class="history">
    <el-card shadow="never">
      <div class="toolbar">
        <el-radio-group v-model="statusFilter" @change="load">
          <el-radio-button value="">全部</el-radio-button>
          <el-radio-button value="IN_PROGRESS">进行中</el-radio-button>
          <el-radio-button value="FINISHED">已完成</el-radio-button>
        </el-radio-group>
      </div>
      <el-table :data="items" v-loading="loading" stripe>
        <el-table-column prop="title" label="训练主题" min-width="220" />
        <el-table-column prop="difficulty_label" label="难度" width="80">
          <template #default="{ row }">
            <el-tag size="small">{{ row.difficulty_label }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="answered_count" label="进度" width="110">
          <template #default="{ row }">{{ row.answered_count }}/{{ row.total_count }}</template>
        </el-table-column>
        <el-table-column label="得分" width="90">
          <template #default="{ row }">
            <b v-if="row.overall_score != null" :style="{ color: scoreColor(row.overall_score) }">{{ row.overall_score }}</b>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag size="small" :type="row.status === 'FINISHED' ? 'success' : 'warning'">
              {{ row.status === 'FINISHED' ? '已完成' : '进行中' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="开始时间" width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" link @click="$router.push(`/user/replay/${row.id}`)">回放</el-button>
            <el-button v-if="row.status === 'FINISHED'" size="small" type="success" link
              @click="$router.push(`/user/report/${row.id}`)">报告</el-button>
            <el-button v-else size="small" type="warning" link @click="onContinue(row)">继续训练</el-button>
            <el-button size="small" type="danger" link @click="onDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-model:current-page="page" :page-size="size" :total="total" layout="prev, pager, next"
        @current-change="load" style="margin-top: 16px; justify-content: center" />
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listSessions, deleteSession } from '../../api/user'

const router = useRouter()
const items = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const statusFilter = ref('')
const loading = ref(false)

onMounted(load)

async function load() {
  loading.value = true
  try {
    const data = await listSessions({ page: page.value, size: size.value, status: statusFilter.value })
    items.value = data.items
    total.value = data.total
  } finally {
    loading.value = false
  }
}

const formatTime = (t) => (t ? t.replace('T', ' ').slice(0, 16) : '')
const scoreColor = (s) => (s >= 80 ? '#67C23A' : s >= 60 ? '#E6A23C' : '#F56C6C')

const onContinue = (row) => router.push(`/user/training/${row.id}`)

const onDelete = async (row) => {
  await ElMessageBox.confirm('确定删除这场训练记录吗？', '提示', { type: 'warning' })
  await deleteSession(row.id)
  ElMessage.success('已删除')
  load()
}
</script>

<style scoped>
.toolbar { margin-bottom: 16px; }
</style>
