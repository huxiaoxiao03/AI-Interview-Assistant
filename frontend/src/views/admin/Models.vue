<template>
  <div class="models">
    <el-card shadow="never">
      <div class="toolbar">
        <b>AI 模型配置（OpenAI 兼容）</b>
        <div style="flex:1"></div>
        <el-button type="primary" @click="openDialog()">新增模型</el-button>
      </div>
      <el-table :data="items" v-loading="loading" stripe>
        <el-table-column prop="name" label="配置名" width="150" />
        <el-table-column prop="provider" label="服务商" width="90" />
        <el-table-column prop="base_url" label="Base URL" min-width="200" show-overflow-tooltip />
        <el-table-column prop="model_name" label="模型名" width="150" />
        <el-table-column label="API Key" width="120">
          <template #default="{ row }">{{ row.api_key }}</template>
        </el-table-column>
        <el-table-column label="默认" width="70">
          <template #default="{ row }">
            <el-tag v-if="row.is_default === 1" type="success" size="small">默认</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="启用" width="80">
          <template #default="{ row }">
            <el-switch :model-value="row.status" :active-value="1" :inactive-value="0" @change="(v) => toggle(row, v)" />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="230" fixed="right">
          <template #default="{ row }">
            <el-button size="small" link type="success" @click="onTest(row)">{{ row.testing ? '测试中…' : '测试连接' }}</el-button>
            <el-button size="small" link type="warning" @click="onSetDefault(row)">设为默认</el-button>
            <el-button size="small" link type="primary" @click="openDialog(row)">编辑</el-button>
            <el-button size="small" link type="danger" @click="onDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑模型' : '新增模型'" width="560px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="配置名"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="服务商">
          <el-select v-model="form.provider" style="width:100%">
            <el-option value="deepseek" label="DeepSeek" />
            <el-option value="openai" label="OpenAI" />
            <el-option value="qwen" label="通义千问" />
            <el-option value="ollama" label="Ollama 本地" />
            <el-option value="custom" label="自定义" />
          </el-select>
        </el-form-item>
        <el-form-item label="Base URL"><el-input v-model="form.base_url" placeholder="https://api.deepseek.com" /></el-form-item>
        <el-form-item label="API Key">
          <el-input v-model="form.api_key" type="password" show-password :placeholder="form.id ? '留空表示不修改' : 'sk-...'" />
        </el-form-item>
        <el-form-item label="模型名"><el-input v-model="form.model_name" placeholder="deepseek-chat" /></el-form-item>
        <el-form-item label="温度">
          <el-slider v-model="form.temperature" :min="0" :max="2" :step="0.1" />
        </el-form-item>
        <el-form-item label="Max Tokens">
          <el-input-number v-model="form.max_tokens" :min="256" :max="32768" :step="256" />
        </el-form-item>
        <el-form-item label="超时(秒)"><el-input-number v-model="form.timeout_sec" :min="5" :max="600" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="form.remark" type="textarea" /></el-form-item>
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
  adminListModels, adminCreateModel, adminUpdateModel, adminDeleteModel,
  adminSetDefaultModel, adminTestModel
} from '../../api/admin'

const items = ref([])
const loading = ref(false)
const dialogVisible = ref(false)

const emptyForm = () => ({
  id: null, name: '', provider: 'deepseek', base_url: 'https://api.deepseek.com', api_key: '',
  model_name: 'deepseek-chat', temperature: 0.7, max_tokens: 2048, timeout_sec: 60, remark: ''
})
const form = reactive(emptyForm())

onMounted(load)

async function load() {
  loading.value = true
  try {
    items.value = await adminListModels()
  } finally {
    loading.value = false
  }
}

function openDialog(row) {
  Object.assign(form, emptyForm())
  if (row) {
    Object.assign(form, { ...row, api_key: '' })
  }
  dialogVisible.value = true
}

const onSave = async () => {
  const payload = { ...form, temperature: Number(form.temperature) }
  if (form.id) {
    await adminUpdateModel(form.id, payload)
  } else {
    await adminCreateModel(payload)
  }
  ElMessage.success('保存成功')
  dialogVisible.value = false
  load()
}

const onDelete = async (row) => {
  await ElMessageBox.confirm(`确定删除模型「${row.name}」？`, '提示', { type: 'warning' })
  await adminDeleteModel(row.id)
  ElMessage.success('已删除')
  load()
}

const toggle = async (row, v) => {
  await adminUpdateModel(row.id, { status: v })
  load()
}

const onSetDefault = async (row) => {
  await adminSetDefaultModel(row.id)
  ElMessage.success('已设为默认模型')
  load()
}

const onTest = async (row) => {
  row.testing = true
  try {
    await adminTestModel(row.id)
    ElMessage.success('连通性测试通过')
  } catch (e) {
    // 错误信息已在拦截器中提示
  } finally {
    row.testing = false
  }
}
</script>

<style scoped>
.toolbar { display: flex; align-items: center; margin-bottom: 16px; }
</style>
