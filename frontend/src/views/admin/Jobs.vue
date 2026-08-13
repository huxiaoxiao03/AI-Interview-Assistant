<template>
  <div class="jobs">
    <el-row :gutter="16">
      <el-col :span="10">
        <el-card shadow="never">
          <template #header>
            <div class="card-header">
              <b>岗位列表</b>
              <el-button size="small" type="primary" @click="openJobDialog()">新增岗位</el-button>
            </div>
          </template>
          <el-table :data="jobs" v-loading="loading" highlight-current-row @current-change="onSelectJob">
            <el-table-column prop="name" label="岗位名" />
            <el-table-column prop="description" label="描述" show-overflow-tooltip />
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button size="small" link type="primary" @click.stop="openJobDialog(row)">编辑</el-button>
                <el-button size="small" link type="danger" @click.stop="onDeleteJob(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="14">
        <el-card shadow="never">
          <template #header>
            <div class="card-header">
              <b>技术方向 - {{ currentJob?.name || '未选择' }}</b>
              <el-button size="small" type="primary" :disabled="!currentJob" @click="openDirDialog()">新增方向</el-button>
            </div>
          </template>
          <el-table :data="directions" v-loading="dirLoading">
            <el-table-column prop="name" label="方向名" />
            <el-table-column prop="description" label="描述" show-overflow-tooltip />
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button size="small" link type="primary" @click="openDirDialog(row)">编辑</el-button>
                <el-button size="small" link type="danger" @click="onDeleteDir(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="jobVisible" :title="jobForm.id ? '编辑岗位' : '新增岗位'" width="420px">
      <el-form label-width="70px">
        <el-form-item label="名称"><el-input v-model="jobForm.name" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="jobForm.description" type="textarea" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="jobVisible = false">取消</el-button>
        <el-button type="primary" @click="onSaveJob">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="dirVisible" :title="dirForm.id ? '编辑方向' : '新增方向'" width="420px">
      <el-form label-width="70px">
        <el-form-item label="名称"><el-input v-model="dirForm.name" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="dirForm.description" type="textarea" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dirVisible = false">取消</el-button>
        <el-button type="primary" @click="onSaveDir">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  adminListJobs, adminCreateJob, adminUpdateJob, adminDeleteJob,
  adminListDirections, adminCreateDirection, adminUpdateDirection, adminDeleteDirection
} from '../../api/admin'

const jobs = ref([])
const directions = ref([])
const currentJob = ref(null)
const loading = ref(false)
const dirLoading = ref(false)

const jobVisible = ref(false)
const dirVisible = ref(false)
const jobForm = reactive({ id: null, name: '', description: '' })
const dirForm = reactive({ id: null, name: '', description: '' })

onMounted(loadJobs)

async function loadJobs() {
  loading.value = true
  try {
    jobs.value = await adminListJobs({})
    if (!currentJob.value && jobs.value.length) {
      currentJob.value = jobs.value[0]
      await loadDirections(currentJob.value.id)
    }
  } finally {
    loading.value = false
  }
}

async function loadDirections(jobId) {
  dirLoading.value = true
  try {
    directions.value = await adminListDirections(jobId)
  } finally {
    dirLoading.value = false
  }
}

const onSelectJob = async (row) => {
  if (!row) return
  currentJob.value = row
  await loadDirections(row.id)
}

const openJobDialog = (row) => {
  jobForm.id = row?.id || null
  jobForm.name = row?.name || ''
  jobForm.description = row?.description || ''
  jobVisible.value = true
}

const onSaveJob = async () => {
  if (jobForm.id) {
    await adminUpdateJob(jobForm.id, { name: jobForm.name, description: jobForm.description })
  } else {
    await adminCreateJob({ name: jobForm.name, description: jobForm.description })
  }
  ElMessage.success('保存成功')
  jobVisible.value = false
  loadJobs()
}

const onDeleteJob = async (row) => {
  await ElMessageBox.confirm(`确定删除岗位「${row.name}」？其下方向将一并删除`, '提示', { type: 'warning' })
  await adminDeleteJob(row.id)
  ElMessage.success('已删除')
  currentJob.value = null
  directions.value = []
  loadJobs()
}

const openDirDialog = (row) => {
  dirForm.id = row?.id || null
  dirForm.name = row?.name || ''
  dirForm.description = row?.description || ''
  dirVisible.value = true
}

const onSaveDir = async () => {
  if (dirForm.id) {
    await adminUpdateDirection(dirForm.id, { name: dirForm.name, description: dirForm.description })
  } else {
    await adminCreateDirection({ job_id: currentJob.value.id, name: dirForm.name, description: dirForm.description })
  }
  ElMessage.success('保存成功')
  dirVisible.value = false
  loadDirections(currentJob.value.id)
}

const onDeleteDir = async (row) => {
  await ElMessageBox.confirm(`确定删除方向「${row.name}」？`, '提示', { type: 'warning' })
  await adminDeleteDirection(row.id)
  ElMessage.success('已删除')
  loadDirections(currentJob.value.id)
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
</style>
