<template>
  <div class="prompts">
    <el-card shadow="never">
      <div class="toolbar">
        <el-select v-model="scene" @change="load">
          <el-option v-for="s in scenes" :key="s.value" :label="s.label" :value="s.value" />
        </el-select>
        <div style="flex:1"></div>
        <el-button type="primary" @click="openDialog()">新增模板</el-button>
      </div>

      <el-table :data="items" v-loading="loading" stripe>
        <el-table-column prop="name" label="模板名" width="160" />
        <el-table-column prop="version" label="版本" width="70" />
        <el-table-column label="启用" width="80">
          <template #default="{ row }">
            <el-tag v-if="row.is_active === 1" type="success" size="small">启用中</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="system_prompt" label="系统提示(预览)" min-width="200" show-overflow-tooltip />
        <el-table-column prop="user_template" label="用户模板(预览)" min-width="200" show-overflow-tooltip />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button v-if="row.is_active !== 1" size="small" link type="success" @click="onActivate(row)">启用</el-button>
            <el-button size="small" link type="primary" @click="openDialog(row)">编辑</el-button>
            <el-button size="small" link type="danger" @click="onDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑模板' : '新增模板'" width="720px">
      <el-form label-width="90px">
        <el-form-item label="模板名"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="系统提示">
          <el-input v-model="form.system_prompt" type="textarea" :rows="4" placeholder="AI 面试官人设与职责" />
        </el-form-item>
        <el-form-item label="用户模板">
          <el-input v-model="form.user_template" type="textarea" :rows="6" placeholder="含 {占位符}" />
        </el-form-item>
        <el-form-item label="占位符">
          <el-input v-model="form.params" placeholder="逗号分隔，如 question,answer,difficulty" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="onSave">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  adminListPrompts, adminCreatePrompt, adminUpdatePrompt, adminDeletePrompt, adminActivatePrompt
} from '../../api/admin'

const scenes = [
  { value: 'FOLLOW_UP', label: '动态追问' },
  { value: 'SCORE', label: '单题评分' },
  { value: 'REPORT', label: '整场报告' },
  { value: 'QUESTION_GEN', label: 'AI 出题' },
  { value: 'STUDY_ADVICE', label: '学习建议' },
  { value: 'MODEL_TEST', label: '连通性测试' }
]

const scene = ref('FOLLOW_UP')
const items = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const form = reactive({ id: null, name: '', system_prompt: '', user_template: '', params: '' })

onMounted(load)

async function load() {
  loading.value = true
  try {
    items.value = await adminListPrompts({ scene: scene.value })
  } finally {
    loading.value = false
  }
}

function openDialog(row) {
  Object.assign(form, {
    id: row?.id || null, name: row?.name || '', system_prompt: row?.system_prompt || '',
    user_template: row?.user_template || '', params: row?.params || ''
  })
  dialogVisible.value = true
}

const onSave = async () => {
  const payload = { ...form, scene: scene.value }
  if (form.id) {
    await adminUpdatePrompt(form.id, payload)
  } else {
    await adminCreatePrompt({ ...payload, is_active: 0 })
  }
  ElMessage.success('保存成功')
  dialogVisible.value = false
  load()
}

const onActivate = async (row) => {
  await adminActivatePrompt(row.id)
  ElMessage.success('已启用（同场景其他模板已停用）')
  load()
}

const onDelete = async (row) => {
  await ElMessageBox.confirm('确定删除该模板？', '提示', { type: 'warning' })
  await adminDeletePrompt(row.id)
  ElMessage.success('已删除')
  load()
}
</script>

<style scoped>
.toolbar { display: flex; align-items: center; margin-bottom: 16px; }
</style>
