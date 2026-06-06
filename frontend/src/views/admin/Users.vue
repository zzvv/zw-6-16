<template>
  <div>
    <h2>用户管理</h2>
    <el-tabs v-model="tab">
      <el-tab-pane label="客户" name="customer"></el-tab-pane>
      <el-tab-pane label="家政人员" name="worker"></el-tab-pane>
    </el-tabs>
    <el-table :data="users" border>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="username" label="用户名" />
      <el-table-column prop="real_name" label="姓名" />
      <el-table-column prop="phone" label="电话" />
      <el-table-column prop="role" label="角色" />
      <el-table-column prop="is_active" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'danger'">{{ row.is_active ? '正常' : '禁用' }}</el-tag>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import request from '../../api/request'

const tab = ref('customer')
const users = ref([])

async function load() {
  users.value = await request.get('/admin/users?role=' + tab.value)
}

watch(tab, load)
onMounted(load)
</script>
