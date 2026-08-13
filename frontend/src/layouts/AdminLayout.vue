<template>
  <el-container style="height: 100%">
    <el-aside width="220px" class="aside">
      <div class="logo">AI 面试训练系统</div>
      <el-menu :default-active="activeMenu" router background-color="#001529" text-color="#c5c8ce"
        active-text-color="#fff" style="border-right: none">
        <el-menu-item index="/admin/dashboard"><el-icon><Odometer /></el-icon><span>概览</span></el-menu-item>
        <el-menu-item index="/admin/users"><el-icon><User /></el-icon><span>用户管理</span></el-menu-item>
        <el-menu-item index="/admin/jobs"><el-icon><Suitcase /></el-icon><span>岗位与方向</span></el-menu-item>
        <el-menu-item index="/admin/questions"><el-icon><Collection /></el-icon><span>题库管理</span></el-menu-item>
        <el-menu-item index="/admin/models"><el-icon><Cpu /></el-icon><span>模型配置</span></el-menu-item>
        <el-menu-item index="/admin/prompts"><el-icon><Document /></el-icon><span>Prompt 模板</span></el-menu-item>
        <el-menu-item index="/admin/ai-logs"><el-icon><DataLine /></el-icon><span>AI 调用日志</span></el-menu-item>
        <el-menu-item index="/admin/tool-logs"><el-icon><Operation /></el-icon><span>工具调用日志</span></el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <span class="title">{{ route.meta.title }}</span>
        <el-dropdown>
          <span class="user-chip">
            <el-avatar :size="28" style="background:#409EFF">{{ store.nickname[0] }}</el-avatar>
            <span>{{ store.nickname }}</span>
            <el-icon><ArrowDown /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="onGoUser">进入用户端</el-dropdown-item>
              <el-dropdown-item divided @click="onLogout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </el-header>
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>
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

const activeMenu = computed(() => route.path)

const onGoUser = () => router.push('/user/home')
const onLogout = async () => {
  await ElMessageBox.confirm('确定退出登录吗？', '提示', { type: 'warning' })
  store.logout()
  router.push('/login')
}
</script>

<style scoped>
.aside {
  background: #001529;
}
.logo {
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 600;
  font-size: 15px;
}
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
}
.title {
  font-size: 16px;
  font-weight: 600;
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
  background: #f5f7fa;
}
</style>
