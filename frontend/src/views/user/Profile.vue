<template>
  <div class="profile">
    <el-card shadow="never" style="max-width: 560px; margin: 0 auto">
      <template #header><b>个人信息</b></template>
      <el-form :model="form" label-width="80px">
        <el-form-item label="用户名">
          <el-input :model-value="store.user?.username" disabled />
        </el-form-item>
        <el-form-item label="角色">
          <el-tag>{{ store.user?.role === 'admin' ? '管理员' : '普通用户' }}</el-tag>
        </el-form-item>
        <el-form-item label="昵称">
          <el-input v-model="form.nickname" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="saving" @click="onSave">保存</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="never" style="max-width: 560px; margin: 20px auto">
      <template #header><b>修改密码</b></template>
      <el-form :model="pwd" label-width="80px">
        <el-form-item label="原密码">
          <el-input v-model="pwd.old_password" type="password" show-password />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="pwd.new_password" type="password" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="savingPwd" @click="onChangePwd">修改密码</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { updateProfile, changePassword } from '../../api/auth'
import { useUserStore } from '../../stores/user'

const store = useUserStore()
const saving = ref(false)
const savingPwd = ref(false)

const form = reactive({
  nickname: store.user?.nickname || '',
  email: store.user?.email || ''
})
const pwd = reactive({ old_password: '', new_password: '' })

const onSave = async () => {
  saving.value = true
  try {
    const user = await updateProfile({ nickname: form.nickname, email: form.email })
    store.setUser(user)
    ElMessage.success('保存成功')
  } finally {
    saving.value = false
  }
}

const onChangePwd = async () => {
  savingPwd.value = true
  try {
    await changePassword({ ...pwd })
    ElMessage.success('密码修改成功')
    pwd.old_password = ''
    pwd.new_password = ''
  } finally {
    savingPwd.value = false
  }
}
</script>
