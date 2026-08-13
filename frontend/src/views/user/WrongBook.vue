<template>
  <div class="wrong-book">
    <el-row :gutter="16" style="margin-bottom: 16px">
      <el-col :span="8">
        <el-card shadow="never"><div class="stat"><b>{{ stats.total }}</b><span>错题总数</span></div></el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="never"><div class="stat"><b style="color:#67C23A">{{ stats.reviewed }}</b><span>已复盘</span></div></el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="never"><div class="stat"><b style="color:#E6A23C">{{ stats.pending_review }}</b><span>待复盘</span></div></el-card>
      </el-col>
    </el-row>

    <el-card shadow="never">
      <div class="toolbar">
        <el-input v-model="keyword" placeholder="搜索题干" style="width: 260px" clearable @keyup.enter="load" />
        <el-button @click="load">查询</el-button>
      </div>
      <el-table :data="items" v-loading="loading" stripe>
        <el-table-column prop="question_text" label="题目" min-width="260" show-overflow-tooltip />
        <el-table-column label="我的回答" min-width="180" show-overflow-tooltip>
          <template #default="{ row }">{{ row.my_answer || '（无）' }}</template>
        </el-table-column>
        <el-table-column label="错因" min-width="180" show-overflow-tooltip>
          <template #default="{ row }">{{ (row.reason || '')?.slice(0, 80) || '—' }}</template>
        </el-table-column>
        <el-table-column prop="score" label="得分" width="80">
          <template #default="{ row }">
            <span v-if="row.score != null" :style="{ color: row.score < 60 ? '#F56C6C' : '#E6A23C' }">{{ row.score }}</span>
            <span v-else>—</span>
          </template>
        </el-table-column>
        <el-table-column prop="review_count" label="复盘次数" width="90" />
        <el-table-column label="操作" width="170" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="success" link @click="onReview(row)">复盘打卡</el-button>
            <el-button size="small" type="danger" link @click="onDelete(row)">移除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-model:current-page="page" :page-size="size" :total="total"
        layout="prev, pager, next" @current-change="load" style="margin-top:16px; justify-content:center" />
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listWrongQuestions, deleteWrongQuestion, reviewWrongQuestion, wrongQuestionStats } from '../../api/user'

const items = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const keyword = ref('')
const loading = ref(false)
const stats = ref({ total: 0, reviewed: 0, pending_review: 0 })

onMounted(() => {
  load()
  loadStats()
})

async function load() {
  loading.value = true
  try {
    const data = await listWrongQuestions({ page: page.value, size: size.value, keyword: keyword.value })
    items.value = data.items
    total.value = data.total
  } finally {
    loading.value = false
  }
}

async function loadStats() {
  stats.value = await wrongQuestionStats()
}

const onReview = async (row) => {
  await reviewWrongQuestion(row.id)
  ElMessage.success('复盘打卡成功')
  load()
  loadStats()
}

const onDelete = async (row) => {
  await ElMessageBox.confirm('确定移出错题本吗？', '提示', { type: 'warning' })
  await deleteWrongQuestion(row.id)
  ElMessage.success('已移除')
  load()
  loadStats()
}
</script>

<style scoped>
.toolbar { display: flex; gap: 10px; margin-bottom: 16px; }
.stat { display: flex; flex-direction: column; align-items: center; padding: 6px; }
.stat b { font-size: 30px; }
.stat span { color: #909399; font-size: 13px; margin-top: 4px; }
</style>
