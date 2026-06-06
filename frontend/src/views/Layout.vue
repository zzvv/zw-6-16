<template>
  <el-container style="height: 100vh">
    <el-aside width="220px" style="background: #304156; color: #fff">
      <div style="padding: 16px; font-size: 18px; font-weight: bold; text-align: center">
        家政服务平台
      </div>
      <el-menu :default-active="$route.path" router background-color="#304156" text-color="#bfcbd9" active-text-color="#409EFF">
        <el-menu-item index="/dashboard">
          <el-icon><Odometer /></el-icon>
          <span>首页</span>
        </el-menu-item>
        <el-menu-item index="/services" v-if="user?.role === 'customer'">
          <el-icon><Goods /></el-icon>
          <span>服务列表</span>
        </el-menu-item>
        <el-menu-item index="/orders" v-if="user?.role === 'customer'">
          <el-icon><List /></el-icon>
          <span>我的订单</span>
        </el-menu-item>
        <el-menu-item index="/worker/orders" v-if="user?.role === 'worker'">
          <el-icon><List /></el-icon>
          <span>我的任务</span>
        </el-menu-item>
        <el-menu-item index="/worker/schedule" v-if="user?.role === 'worker'">
          <el-icon><Calendar /></el-icon>
          <span>我的排班</span>
        </el-menu-item>
        <el-sub-menu index="admin" v-if="user?.role === 'admin'">
          <template #title>
            <el-icon><Setting /></el-icon>
            <span>后台管理</span>
          </template>
          <el-menu-item index="/admin/stats">数据看板</el-menu-item>
          <el-menu-item index="/admin/users">用户管理</el-menu-item>
          <el-menu-item index="/admin/orders">订单管理</el-menu-item>
          <el-menu-item index="/admin/categories">服务分类</el-menu-item>
          <el-menu-item index="/admin/services">服务项目</el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header style="background: #fff; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 1px 4px rgba(0,0,0,0.08)">
        <span />
        <div>
          <span style="margin-right: 16px">{{ user?.real_name || user?.username }}</span>
          <el-button size="small" @click="logout">退出</el-button>
        </div>
      </el-header>
      <el-main style="background: #f5f7fa">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { Odometer, Goods, List, Calendar, Setting } from '@element-plus/icons-vue'

const store = useUserStore()
const router = useRouter()
const user = computed(() => store.user)

function logout() {
  store.logout()
  router.push('/login')
}
</script>
