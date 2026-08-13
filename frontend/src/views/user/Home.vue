<template>
  <div class="home">
    <el-card shadow="never" class="hero">
      <div class="hero-title">AI 面试训练</div>
      <p class="hero-desc">选择岗位与技术方向，AI 将扮演资深面试官，为你出题、追问、评分并给出改进建议。</p>
    </el-card>

    <el-card shadow="never" style="max-width: 720px; margin: 20px auto">
      <el-form label-width="90px">
        <el-form-item label="面试岗位" required>
          <el-select v-model="form.jobId" placeholder="选择岗位" style="width: 100%" @change="onJobChange">
            <el-option v-for="j in jobs" :key="j.id" :label="j.name" :value="j.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="技术方向">
          <el-select v-model="form.directionId" placeholder="选填，不选则岗位下通用" clearable style="width: 100%">
            <el-option v-for="d in directions" :key="d.id" :label="d.name" :value="d.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="目标难度">
          <el-radio-group v-model="form.difficulty">
            <el-radio-button :value="1">基础</el-radio-button>
            <el-radio-button :value="2">中级</el-radio-button>
            <el-radio-button :value="3">高级</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="题目数量">
          <el-input-number v-model="form.count" :min="1" :max="20" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" size="large" :loading="loading" @click="onStart">
            <el-icon style="margin-right: 6px"><VideoPlay /></el-icon>开始面试训练
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getJobTree, createSession } from '../../api/user'

const router = useRouter()
const jobs = ref([])
const directions = ref([])
const loading = ref(false)

const form = reactive({ jobId: null, directionId: null, difficulty: 2, count: 3 })

onMounted(async () => {
  jobs.value = await getJobTree()
})

const onJobChange = () => {
  form.directionId = null
  const job = jobs.value.find((j) => j.id === form.jobId)
  directions.value = job?.directions || []
}

const onStart = async () => {
  if (!form.jobId) {
    ElMessage.warning('请选择面试岗位')
    return
  }
  loading.value = true
  try {
    const data = await createSession(form)
    router.push(`/user/training/${data.session.id}`)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.hero {
  text-align: center;
  background: linear-gradient(135deg, #eef4ff, #fff);
}
.hero-title { font-size: 26px; font-weight: 700; color: #1f3b73; }
.hero-desc { color: #606266; margin: 8px 0 0; }
</style>
