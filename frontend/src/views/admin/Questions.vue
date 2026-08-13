<template>
  <div class="questions">
    <el-card shadow="never">
      <div class="toolbar">
        <el-select v-model="filters.jobId" placeholder="岗位" clearable style="width:150px" @change="onJobChange">
          <el-option v-for="j in jobs" :key="j.id" :label="j.name" :value="j.id" />
        </el-select>
        <el-select v-model="filters.directionId" placeholder="方向" clearable style="width:150px">
          <el-option v-for="d in directions" :key="d.id" :label="d.name" :value="d.id" />
        </el-select>
        <el-select v-model="filters.difficulty" placeholder="难度" clearable style="width:100px">
          <el-option label="基础" :value="1" />
          <el-option label="中级" :value="2" />
          <el-option label="高级" :value="3" />
        </el-select>
        <el-select v-model="filters.source" placeholder="来源" clearable style="width:110px">
          <el-option label="人工" :value="0" />
          <el-option label="AI" :value="1" />
        </el-select>
        <el-input v-model="filters.keyword" placeholder="搜索题干/答案/关键词" clearable style="width:220px" @keyup.enter="load" />
        <el-button type="primary" @click="load">查询</el-button>
        <div style="flex:1"></div>
        <el-button type="success" @click="openGen">AI 生成题目</el-button>
        <el-button type="primary" @click="openDialog()">新增题目</el-button>
      </div>

      <el-table :data="items" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="title" label="题干" min-width="260" show-overflow-tooltip />
        <el-table-column prop="type" label="题型" width="80">
          <template #default="{ row }">{{ typeLabel(row.type) }}</template>
        </el-table-column>
        <el-table-column prop="difficulty" label="难度" width="80">
          <template #default="{ row }">{{ difficultyLabel(row.difficulty) }}</template>
        </el-table-column>
        <el-table-column prop="source" label="来源" width="70">
          <template #default="{ row }">
            <el-tag size="small" :type="row.source === 1 ? 'success' : 'info'">{{ row.source === 1 ? 'AI' : '人工' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-switch :model-value="row.status" :active-value="1" :inactive-value="0"
              @change="(v) => toggleStatus(row, v)" />
          </template>
        </el-table-column>
        <el-table-column prop="hit_count" label="被抽次数" width="90" />
        <el-table-column label="操作" width="130" fixed="right">
          <template #default="{ row }">
            <el-button size="small" link type="primary" @click="openDialog(row)">编辑</el-button>
            <el-button size="small" link type="danger" @click="onDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-model:current-page="page" :page-size="size" :total="total" layout="prev, pager, next"
        @current-change="load" style="margin-top:16px; justify-content:center" />
    </el-card>

    <!-- 新增/编辑 -->
    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑题目' : '新增题目'" width="640px">
      <el-form label-width="80px" :model="form" :rules="formRules" ref="formRef">
        <el-form-item label="岗位" prop="job_id">
          <el-select v-model="form.job_id" style="width:100%" @change="onFormJobChange">
            <el-option v-for="j in jobs" :key="j.id" :label="j.name" :value="j.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="方向">
          <el-select v-model="form.direction_id" clearable style="width:100%">
            <el-option v-for="d in formDirections" :key="d.id" :label="d.name" :value="d.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="难度/题型">
          <el-select v-model="form.difficulty" style="width:120px">
            <el-option :value="1" label="基础" /><el-option :value="2" label="中级" /><el-option :value="3" label="高级" />
          </el-select>
          <el-select v-model="form.type" style="width:140px; margin-left:10px">
            <el-option value="THEORY" label="理论题" /><el-option value="SCENE" label="场景题" />
            <el-option value="CODE" label="代码题" /><el-option value="QUIZ" label="选择题" />
          </el-select>
        </el-form-item>
        <el-form-item label="题干" prop="title">
          <el-input v-model="form.title" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="参考答案">
          <el-input v-model="form.answer" type="textarea" :rows="4" />
        </el-form-item>
        <el-form-item label="考点解析">
          <el-input v-model="form.analysis" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="form.keywords" placeholder="逗号分隔" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="onSave">确定</el-button>
      </template>
    </el-dialog>

    <!-- AI 生成 -->
    <el-dialog v-model="genVisible" title="AI 辅助生成题目" width="720px">
      <div class="toolbar">
        <el-select v-model="genForm.jobId" placeholder="岗位" style="width:140px" @change="onGenJobChange">
          <el-option v-for="j in jobs" :key="j.id" :label="j.name" :value="j.id" />
        </el-select>
        <el-select v-model="genForm.directionId" placeholder="方向" clearable style="width:140px">
          <el-option v-for="d in genDirections" :key="d.id" :label="d.name" :value="d.id" />
        </el-select>
        <el-select v-model="genForm.difficulty" style="width:100px">
          <el-option :value="1" label="基础" /><el-option :value="2" label="中级" /><el-option :value="3" label="高级" />
        </el-select>
        <el-input-number v-model="genForm.count" :min="1" :max="10" />
        <el-input v-model="genForm.topics" placeholder="指定主题(可选)" clearable style="width:180px" />
        <el-button type="primary" :loading="genLoading" @click="onGen">生成</el-button>
      </div>

      <el-empty v-if="!drafts.length" description="配置参数后点击「生成」" />
      <div v-else>
        <el-checkbox v-model="selectAll" @change="toggleAll">全选</el-checkbox>
        <div v-for="(d, i) in drafts" :key="i" class="draft">
          <el-checkbox v-model="d.checked" />
          <div class="draft-body">
            <div class="draft-title"><b>{{ i + 1 }}.</b> {{ d.title }}</div>
            <div class="draft-answer" v-if="d.answer">参考答案：{{ d.answer }}</div>
          </div>
        </div>
        <el-button type="primary" style="margin-top:12px" :disabled="!selectedCount" @click="onSaveDrafts">
          保存选中的 {{ selectedCount }} 道题
        </el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  adminListJobs, adminListDirections, adminListQuestions, adminCreateQuestion,
  adminUpdateQuestion, adminDeleteQuestion, adminSetQuestionStatus, adminAiGenerateQuestions
} from '../../api/admin'

const jobs = ref([])
const directions = ref([])
const items = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const loading = ref(false)
const filters = reactive({ jobId: null, directionId: null, difficulty: null, source: null, keyword: '' })

const dialogVisible = ref(false)
const formRef = ref()
const form = reactive({ id: null, job_id: null, direction_id: null, difficulty: 2, type: 'THEORY', title: '', answer: '', analysis: '', keywords: '' })
const formDirections = ref([])
const formRules = {
  job_id: [{ required: true, message: '请选择岗位', trigger: 'change' }],
  title: [{ required: true, message: '请输入题干', trigger: 'blur' }]
}

const genVisible = ref(false)
const genLoading = ref(false)
const drafts = ref([])
const selectAll = ref(false)
const genForm = reactive({ jobId: null, directionId: null, difficulty: 2, count: 3, topics: '' })
const genDirections = ref([])

onMounted(async () => {
  jobs.value = await adminListJobs({})
  load()
})

const typeLabel = (t) => ({ THEORY: '理论题', SCENE: '场景题', CODE: '代码题', QUIZ: '选择题' })[t] || t
const difficultyLabel = (d) => ({ 1: '基础', 2: '中级', 3: '高级' })[d] || d
const selectedCount = computed(() => drafts.value.filter((d) => d.checked).length)

async function load() {
  loading.value = true
  try {
    const data = await adminListQuestions({ page: page.value, size: size.value, ...filters })
    items.value = data.items
    total.value = data.total
  } finally {
    loading.value = false
  }
}

async function onJobChange() {
  filters.directionId = null
  directions.value = await adminListDirections(filters.jobId)
  load()
}

function openDialog(row) {
  Object.assign(form, {
    id: row?.id || null, job_id: row?.job_id || null, direction_id: row?.direction_id || null,
    difficulty: row?.difficulty || 2, type: row?.type || 'THEORY', title: row?.title || '',
    answer: row?.answer || '', analysis: row?.analysis || '', keywords: row?.keywords || ''
  })
  formDirections.value = []
  dialogVisible.value = true
  // 编辑已有题目时，异步加载该岗位的方向（jobs 列表不含 directions）
  if (form.job_id) {
    loadFormDirections(form.job_id)
  }
}

async function loadFormDirections(jobId) {
  if (!jobId) {
    formDirections.value = []
    return
  }
  try {
    formDirections.value = await adminListDirections(jobId)
  } catch {
    formDirections.value = []
  }
}

async function onFormJobChange() {
  form.direction_id = null
  await loadFormDirections(form.job_id)
}

async function onSave() {
  try {
    await formRef.value.validate()
  } catch {
    return // 校验失败不提交
  }
  const params = {
    job_id: form.job_id, direction_id: form.direction_id || null, difficulty: form.difficulty,
    type: form.type, title: form.title, answer: form.answer, analysis: form.analysis, keywords: form.keywords
  }
  try {
    if (form.id) {
      await adminUpdateQuestion(form.id, params)
    } else {
      await adminCreateQuestion(params)
    }
    ElMessage.success('保存成功')
    dialogVisible.value = false
    load()
  } catch (e) {
    // 错误已在拦截器提示
  }
}

const onDelete = async (row) => {
  await ElMessageBox.confirm('确定删除这道题吗？', '提示', { type: 'warning' })
  await adminDeleteQuestion(row.id)
  ElMessage.success('已删除')
  load()
}

const toggleStatus = async (row, v) => {
  await adminSetQuestionStatus(row.id, v)
  ElMessage.success(v ? '已上架' : '已下架')
  load()
}

const openGen = () => {
  genVisible.value = true
  drafts.value = []
  selectAll.value = false
}

async function onGenJobChange() {
  genForm.directionId = null
  genDirections.value = await adminListDirections(genForm.jobId)
}

const onGen = async () => {
  if (!genForm.jobId) {
    ElMessage.warning('请选择岗位')
    return
  }
  genLoading.value = true
  try {
    const data = await adminAiGenerateQuestions({ ...genForm })
    drafts.value = data.questions.map((q) => ({ ...q, checked: true }))
    selectAll.value = true
  } finally {
    genLoading.value = false
  }
}

const toggleAll = () => {
  drafts.value.forEach((d) => (d.checked = selectAll.value))
}

const onSaveDrafts = async () => {
  const selected = drafts.value.filter((d) => d.checked)
  let saved = 0
  for (const d of selected) {
    await adminCreateQuestion({
      job_id: genForm.jobId, direction_id: genForm.directionId, difficulty: d.difficulty,
      type: d.type, title: d.title, answer: d.answer, analysis: d.analysis, keywords: d.keywords
    })
    saved++
  }
  ElMessage.success(`已保存 ${saved} 道题`)
  genVisible.value = false
  load()
}
</script>

<style scoped>
.toolbar { display: flex; gap: 10px; margin-bottom: 16px; align-items: center; flex-wrap: wrap; }
.draft { display: flex; gap: 10px; padding: 10px; border: 1px solid #eef1f5; border-radius: 6px; margin-top: 8px; align-items: flex-start; }
.draft-body { flex: 1; }
.draft-answer { color: #909399; font-size: 13px; margin-top: 4px; }
</style>
