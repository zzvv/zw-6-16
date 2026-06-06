<template>
  <div>
    <h2>订单管理</h2>
    <el-table :data="orders" border>
      <el-table-column prop="order_no" label="订单号" width="180" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)">{{ statusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="address" label="地址" />
      <el-table-column prop="service_date" label="服务时间" width="160" />
      <el-table-column prop="customer_id" label="客户ID" width="80" />
      <el-table-column prop="worker_id" label="工人ID" width="80" />
      <el-table-column label="操作" width="160">
        <template #default="{ row }">
          <el-button v-if="row.status === 'pending'" size="small" type="primary" @click="openAssign(row)">分配</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="分配工人" width="400px">
      <el-select v-model="workerId" placeholder="选择工人" style="width: 100%">
        <el-option v-for="w in workers" :key="w.id" :label="w.real_name + ' (' + w.username + ')'" :value="w.id" />
      </el-select>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAssign">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request'
import { ElMessage } from 'element-plus'

const orders = ref([])
const workers = ref([])
const dialogVisible = ref(false)
const currentOrder = ref(null)
const workerId = ref(null)

onMounted(async () => {
  orders.value = await request.get('/admin/orders')
  workers.value = await request.get('/admin/users?role=worker')
})

function statusType(s) {
  const map = { pending: 'warning', assigned: 'info', accepted: 'primary', in_service: '', completed: 'success', cancelled: 'danger' }
  return map[s] || 'info'
}
function statusLabel(s) {
  const map = { pending: '待分配', assigned: '已分配', accepted: '已接受', in_service: '服务中', completed: '已完成', cancelled: '已取消' }
  return map[s] || s
}

function openAssign(row) {
  currentOrder.value = row
  workerId.value = null
  dialogVisible.value = true
}

async function submitAssign() {
  await request.post('/admin/orders/' + currentOrder.value.id + '/assign?worker_id=' + workerId.value)
  ElMessage.success('分配成功')
  dialogVisible.value = false
  orders.value = await request.get('/admin/orders')
}
</script>
