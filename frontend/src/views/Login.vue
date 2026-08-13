<template>
  <div class="login-page">
    <el-card class="login-card">
      <div class="logo">
        <el-icon :size="34" color="#409EFF"><Promotion /></el-icon>
        <h2>AI 面试训练系统</h2>
        <p>AI 扮演面试官 · 动态追问 · 结构化评分 · 能力雷达</p>
      </div>
      <el-form :model="form" :rules="rules" ref="formRef" @keyup.enter="onLogin" label-position="top">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="请输入用户名" :prefix-icon="User" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" show-password placeholder="请输入密码" :prefix-icon="Lock" />
        </el-form-item>
        <el-button type="primary" style="width: 100%" :loading="loading" @click="onLogin">登 录</el-button>
        <div class="footer">
          没有账号？<router-link to="/register">立即注册</router-link>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'
import { login } from '../api/auth'
import { useUserStore } from '../stores/user'

const router = useRouter()
const store = useUserStore()
const formRef = ref()
const loading = ref(false)

const form = reactive({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const onLogin = async () => {
  await formRef.value.validate()
  loading.value = true
  try {
    const data = await login({ ...form })
    store.setLogin(data.token, data.user)
    ElMessage.success('登录成功')
    router.push(data.user.role === 'admin' ? '/admin/dashboard' : '/user/home')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #1f3b73 0%, #2c5fa8 50%, #409EFF 100%);
}
.login-card { width: 400px; padding: 10px 8px; }
.logo { text-align: center; margin-bottom: 24px; }
.logo h2 { margin: 8px 0 4px; color: #303133; }
.logo p { margin: 0; color: #909399; font-size: 13px; }
.footer { text-align: center; margin-top: 14px; color: #909399; font-size: 13px; }
.footer a { color: #409EFF; text-decoration: none; }
</style>
