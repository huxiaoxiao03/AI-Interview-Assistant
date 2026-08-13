<template>
  <div class="users">
    <el-card shadow="never">
      <div class="toolbar">
        <el-input v-model="keyword" placeholder="搜索用户名/昵称/邮箱" style="width: 260px" clearable @keyup.enter="load" />
        <el-select v-model="statusFilter" placeholder="状态" clearable style="width: 120px" @change="load">
          <el-option label="启用" :value="1" />
          <el-option label="禁用" :value="0" />
        </el-select>
        <el-button type="primary" @click="openCreate">新建用户</el-button>
      </div>

      <el-table :data="items" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="username" label="用户名" width="140" />
        <el-table-column prop="nickname" label="昵称" width="140" />
        <el-table-column prop="email" label="邮箱" min-width="160" />
        <el-table-column prop="role" label="角色" width="90">
          <template #default="{ row }">
            <el-tag size="small" :type="row.role === 'admin' ? 'danger' : 'info'">{{ row.role === 'admin' ? '管理员' : '用户' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">
            <el-switch :model-value="row.status" :active-value="1" :inactive-value="0"
              @change="(v) => toggleStatus(row, v)" />
          </template>
        </el-table-column>
        <el-table-column prop="last_login_at" label="最近登录" width="170">
          <template #default="{ row }">{{ formatTime(row.last_login_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" link type="primary" @click="openReset(row)">重置密码</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-model:current-page="page" :page-size="size" :total="total" layout="prev, pager, next"
        @current-change="load" style="margin-top:16px; justify-content:center" />
    </el-card>

    <el-dialog v-model="createVisible" title="新建用户" width="420px">
      <el-form :model="createForm" label-width="70px">
        <el-form-item label="用户名"><el-input v-model="createForm.username" /></el-form-item>
        <el-form-item label="昵称"><el-input v-model="createForm.nickname" /></el-form-item>
        <el-form-item label="密码"><el-input v-model="createForm.password" type="password" show-password /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" @click="onCreate">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="resetVisible" title="重置密码" width="400px">
      <el-input v-model="resetPwd" placeholder="输入新密码（至少 6 位）" show-password />
      <template #footer>
        <el-button @click="resetVisible = false">取消</el-button>
        <el-button type="primary" @click="onReset">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import {
  adminListUsers, adminCreateUser, adminSetUserStatus, adminResetPassword
} from '../../api/admin'

const items = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const keyword = ref('')
const statusFilter = ref(null)
const loading = ref(false)

const createVisible = ref(false)
const createForm = reactive({ username: '', nickname: '', password: '' })
const resetVisible = ref(false)
const resetPwd = ref('')
let resetTarget = null

onMounted(load)

async function load() {
  loading.value = true
  try {
    const data = await adminListUsers({
      page: page.value, size: size.value, keyword: keyword.value, status: statusFilter.value
    })
    items.value = data.items
    total.value = data.total
  } finally {
    loading.value = false
  }
}

const formatTime = (t) => (t ? t.replace('T', ' ').slice(0, 16) : '-')

const openCreate = () => {
  createForm.username = ''
  createForm.nickname = ''
  createForm.password = ''
  createVisible.value = true
}

const onCreate = async () => {
  await adminCreateUser({ ...createForm })
  ElMessage.success('创建成功')
  createVisible.value = false
  load()
}

const toggleStatus = async (row, v) => {
  await adminSetUserStatus(row.id, v)
  ElMessage.success(v ? '已启用' : '已禁用')
  load()
}

const openReset = (row) => {
  resetTarget = row
  resetPwd.value = ''
  resetVisible.value = true
}

const onReset = async () => {
  await adminResetPassword(resetTarget.id, resetPwd.value)
  ElMessage.success('密码已重置')
  resetVisible.value = false
}
</script>

<style scoped>
.toolbar { display: flex; gap: 10px; margin-bottom: 16px; }
</style>
