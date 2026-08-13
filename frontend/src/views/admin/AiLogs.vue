<template>
  <div class="ai-logs">
    <el-card shadow="never" style="margin-bottom:16px">
      <div class="stats">
        <div class="st"><b>{{ overview.total }}</b><span>总调用</span></div>
        <div class="st"><b style="color:#67C23A">{{ overview.success }}</b><span>成功</span></div>
        <div class="st"><b style="color:#F56C6C">{{ overview.fail }}</b><span>失败</span></div>
        <div class="st"><b>{{ overview.total_tokens }}</b><span>Token</span></div>
        <div class="st"><b>{{ overview.avg_latency_ms }}ms</b><span>平均耗时</span></div>
        <div class="st"><b style="color:#409EFF">{{ overview.tool_call_count }}</b><span>含工具调用</span></div>
      </div>
    </el-card>

    <el-card shadow="never">
      <div class="toolbar">
        <el-input v-model="filters.model_name" placeholder="模型名" clearable style="width:150px" @keyup.enter="load" />
        <el-select v-model="filters.scene" placeholder="场景" clearable style="width:140px" @change="load">
          <el-option v-for="s in scenes" :key="s.value" :label="s.label" :value="s.value" />
        </el-select>
        <el-select v-model="filters.success" placeholder="结果" clearable style="width:100px" @change="load">
          <el-option label="成功" :value="1" />
          <el-option label="失败" :value="0" />
        </el-select>
        <el-button type="primary" @click="load">查询</el-button>
      </div>

      <el-table :data="items" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="scene" label="场景" width="110" />
        <el-table-column prop="model_name" label="模型" width="140" />
        <el-table-column label="Token" width="130">
          <template #default="{ row }">{{ row.prompt_tokens }}+{{ row.completion_tokens }}</template>
        </el-table-column>
        <el-table-column prop="latency_ms" label="耗时(ms)" width="90" />
        <el-table-column prop="success" label="结果" width="80">
          <template #default="{ row }">
            <el-tag size="small" :type="row.success === 1 ? 'success' : 'danger'">{{ row.success === 1 ? '成功' : '失败' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="has_tool_calls" label="工具调用" width="90">
          <template #default="{ row }">
            <el-tag v-if="row.has_tool_calls === 1" size="small" type="warning">有</el-tag>
            <span v-else>—</span>
          </template>
        </el-table-column>
        <el-table-column prop="error_message" label="错误" min-width="160" show-overflow-tooltip />
        <el-table-column prop="created_at" label="时间" width="165">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="70" fixed="right">
          <template #default="{ row }">
            <el-button size="small" link type="primary" @click="onDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-model:current-page="page" :page-size="size" :total="total" layout="prev, pager, next"
        @current-change="load" style="margin-top:16px; justify-content:center" />
    </el-card>

    <el-drawer v-model="drawer" title="调用详情" size="50%">
      <el-descriptions :column="2" border v-if="detail">
        <el-descriptions-item label="模型">{{ detail.model_name }}</el-descriptions-item>
        <el-descriptions-item label="场景">{{ detail.scene }}</el-descriptions-item>
        <el-descriptions-item label="Token">{{ detail.prompt_tokens }} + {{ detail.completion_tokens }}</el-descriptions-item>
        <el-descriptions-item label="耗时">{{ detail.latency_ms }} ms</el-descriptions-item>
      </el-descriptions>
      <div v-if="detail?.request_snapshot" class="snap">
        <div class="snap-title">请求消息</div>
        <pre>{{ pretty(detail.request_snapshot) }}</pre>
      </div>
      <div v-if="detail?.response_snapshot" class="snap">
        <div class="snap-title">响应</div>
        <pre>{{ detail.response_snapshot }}</pre>
      </div>
      <div v-if="detail?.error_message" class="snap">
        <div class="snap-title" style="color:#F56C6C">错误</div>
        <pre>{{ detail.error_message }}</pre>
      </div>
    </el-drawer>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { adminListAiLogs, adminAiLogOverview, adminAiLogDetail } from '../../api/admin'

const scenes = [
  { value: 'FOLLOW_UP', label: '动态追问' }, { value: 'SCORE', label: '单题评分' },
  { value: 'REPORT', label: '整场报告' }, { value: 'QUESTION_GEN', label: 'AI 出题' },
  { value: 'STUDY_ADVICE', label: '学习建议' }, { value: 'MODEL_TEST', label: '连通性测试' }
]

const items = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const loading = ref(false)
const overview = ref({})
const drawer = ref(false)
const detail = ref(null)
const filters = reactive({ model_name: '', scene: null, success: null })

onMounted(() => {
  load()
  loadOverview()
})

async function load() {
  loading.value = true
  try {
    const data = await adminListAiLogs({ page: page.value, size: size.value, ...filters })
    items.value = data.items
    total.value = data.total
  } finally {
    loading.value = false
  }
}

async function loadOverview() {
  overview.value = await adminAiLogOverview({})
}

const formatTime = (t) => (t ? t.replace('T', ' ').slice(0, 19) : '-')
const pretty = (s) => {
  try {
    return JSON.stringify(JSON.parse(s), null, 2)
  } catch {
    return s
  }
}

const onDetail = async (row) => {
  detail.value = await adminAiLogDetail(row.id)
  drawer.value = true
}
</script>

<style scoped>
.stats { display: flex; gap: 32px; }
.st { display: flex; flex-direction: column; align-items: center; }
.st b { font-size: 22px; }
.st span { color: #909399; font-size: 12px; }
.toolbar { display: flex; gap: 10px; margin-bottom: 16px; }
.snap { margin-top: 16px; }
.snap-title { font-weight: 600; margin-bottom: 6px; }
.snap pre { background: #f6f8fa; padding: 12px; border-radius: 6px; font-size: 12px; overflow: auto; max-height: 300px; white-space: pre-wrap; word-break: break-all; }
</style>
