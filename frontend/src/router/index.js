import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

const routes = [
  { path: '/', redirect: '/login' },
  {
    path: '/login',
    component: () => import('../views/Login.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/register',
    component: () => import('../views/Register.vue'),
    meta: { title: '注册' }
  },
  {
    path: '/user',
    component: () => import('../layouts/UserLayout.vue'),
    meta: { requiresAuth: true, role: 'user' },
    redirect: '/user/home',
    children: [
      { path: 'home', component: () => import('../views/user/Home.vue'), meta: { title: '训练首页' } },
      { path: 'training/:sessionId', component: () => import('../views/user/Training.vue'), meta: { title: '面试训练' } },
      { path: 'report/:sessionId', component: () => import('../views/user/Report.vue'), meta: { title: '训练报告' } },
      { path: 'history', component: () => import('../views/user/History.vue'), meta: { title: '训练历史' } },
      { path: 'replay/:sessionId', component: () => import('../views/user/Replay.vue'), meta: { title: '回放' } },
      { path: 'wrong-book', component: () => import('../views/user/WrongBook.vue'), meta: { title: '错题本' } },
      { path: 'study', component: () => import('../views/user/Study.vue'), meta: { title: '学习建议' } },
      { path: 'profile', component: () => import('../views/user/Profile.vue'), meta: { title: '个人信息' } }
    ]
  },
  {
    path: '/admin',
    component: () => import('../layouts/AdminLayout.vue'),
    meta: { requiresAuth: true, role: 'admin' },
    redirect: '/admin/dashboard',
    children: [
      { path: 'dashboard', component: () => import('../views/admin/Dashboard.vue'), meta: { title: '概览' } },
      { path: 'users', component: () => import('../views/admin/Users.vue'), meta: { title: '用户管理' } },
      { path: 'jobs', component: () => import('../views/admin/Jobs.vue'), meta: { title: '岗位与方向' } },
      { path: 'questions', component: () => import('../views/admin/Questions.vue'), meta: { title: '题库管理' } },
      { path: 'models', component: () => import('../views/admin/Models.vue'), meta: { title: '模型配置' } },
      { path: 'prompts', component: () => import('../views/admin/Prompts.vue'), meta: { title: 'Prompt 模板' } },
      { path: 'ai-logs', component: () => import('../views/admin/AiLogs.vue'), meta: { title: 'AI 调用日志' } },
      { path: 'tool-logs', component: () => import('../views/admin/ToolLogs.vue'), meta: { title: '工具调用日志' } }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - AI 面试训练系统` : 'AI 面试训练系统'
  const store = useUserStore()
  if (to.meta.requiresAuth) {
    if (!store.isLogin) {
      return next('/login')
    }
    if (to.meta.role === 'admin' && !store.isAdmin) {
      return next('/user/home')
    }
    if (to.meta.role === 'user' && store.isAdmin) {
      return next('/admin/dashboard')
    }
  }
  next()
})

export default router
