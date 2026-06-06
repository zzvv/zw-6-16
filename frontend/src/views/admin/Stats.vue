<template>
  <div>
    <h2>数据看板</h2>
    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="6"><el-card><div class="stat-label">客户数</div><div class="stat-value">{{ stats.customer_count }}</div></el-card></el-col>
      <el-col :span="6"><el-card><div class="stat-label">家政人员数</div><div class="stat-value">{{ stats.worker_count }}</div></el-card></el-col>
      <el-col :span="6"><el-card><div class="stat-label">订单总数</div><div class="stat-value">{{ stats.order_count }}</div></el-card></el-col>
      <el-col :span="6"><el-card><div class="stat-label">今日订单</div><div class="stat-value">{{ stats.today_orders }}</div></el-card></el-col>
    </el-row>
    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="6"><el-card><div class="stat-label">待处理订单</div><div class="stat-value">{{ stats.pending_orders }}</div></el-card></el-col>
      <el-col :span="6"><el-card><div class="stat-label">已完成订单</div><div class="stat-value">{{ stats.completed_orders }}</div></el-card></el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request'

const stats = ref({})
onMounted(async () => {
  stats.value = await request.get('/admin/stats')
})
</script>

<style scoped>
.stat-label { font-size: 14px; color: #666; margin-bottom: 10px; }
.stat-value { font-size: 28px; font-weight: bold; color: #667eea; }
</style>
