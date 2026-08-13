<template>
  <el-container style="height: 100%">
    <el-header class="header">
      <div class="brand">
        <el-icon :size="22" color="#409EFF"><Promotion /></el-icon>
        <span>AI 面试训练系统</span>
      </div>
      <el-menu mode="horizontal" :default-active="activeMenu" router class="nav">
        <el-menu-item index="/user/home">训练首页</el-menu-item>
        <el-menu-item index="/user/history">训练历史</el-menu-item>
        <el-menu-item index="/user/wrong-book">错题本</el-menu-item>
        <el-menu-item index="/user/study">学习建议</el-menu-item>
      </el-menu>
      <el-dropdown>
        <span class="user-chip">
          <el-avatar :size="28" style="background:#409EFF">{{ store.nickname[0] }}</el-avatar>
          <span>{{ store.nickname }}</span>
          <el-icon><ArrowDown /></el-icon>
        </span>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item @click="$router.push('/user/profile')">个人信息</el-dropdown-item>
            <el-dropdown-item divided @click="onLogout">退出登录</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </el-header>
    <el-main class="main">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { ElMessageBox } from 'element-plus'

const store = useUserStore()
const route = useRoute()
const router = useRouter()

const activeMenu = computed(() => {
  if (route.path.startsWith('/user/training')) return '/user/home'
  if (route.path.startsWith('/user/report')) return '/user/history'
  if (route.path.startsWith('/user/replay')) return '/user/history'
  return route.path
})

const onLogout = async () => {
  await ElMessageBox.confirm('确定退出登录吗？', '提示', { type: 'warning' })
  store.logout()
  router.push('/login')
}
</script>

<style scoped>
.header {
  display: flex;
  align-items: center;
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  gap: 24px;
  padding: 0 20px;
}
.brand {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  font-size: 17px;
  white-space: nowrap;
}
.nav {
  flex: 1;
  border-bottom: none;
}
.user-chip {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  outline: none;
}
.main {
  padding: 20px;
}
</style>
