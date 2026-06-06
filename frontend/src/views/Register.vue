<template>
  <div class="login-wrap">
    <el-card class="login-card">
      <h2>注册账号</h2>
      <el-form :model="form">
        <el-form-item>
          <el-input v-model="form.username" placeholder="用户名" />
        </el-form-item>
        <el-form-item>
          <el-input v-model="form.password" placeholder="密码" type="password" show-password />
        </el-form-item>
        <el-form-item>
          <el-input v-model="form.real_name" placeholder="真实姓名" />
        </el-form-item>
        <el-form-item>
          <el-input v-model="form.phone" placeholder="手机号" />
        </el-form-item>
        <el-form-item>
          <el-select v-model="form.role" placeholder="角色" style="width: 100%">
            <el-option label="客户" value="customer" />
            <el-option label="家政人员" value="worker" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleRegister" style="width: 100%">注册</el-button>
        </el-form-item>
        <el-form-item>
          <el-button @click="$router.push('/login')" style="width: 100%">返回登录</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import request from '../api/request'
import { ElMessage } from 'element-plus'

const router = useRouter()
const store = useUserStore()
const form = reactive({ username: '', password: '', real_name: '', phone: '', role: 'customer' })

async function handleRegister() {
  const res = await request.post('/auth/register', form)
  store.setToken(res.token)
  store.setUser(res.user)
  ElMessage.success('注册成功')
  router.push('/')
}
</script>

<style scoped>
.login-wrap {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
.login-card {
  width: 360px;
}
</style>
