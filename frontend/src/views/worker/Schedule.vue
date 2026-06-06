<template>
  <div>
    <h2>我的排班</h2>
    <el-button type="primary" @click="dialogVisible = true" style="margin-bottom: 16px">新增排班</el-button>
    <el-table :data="schedules" border>
      <el-table-column prop="work_date" label="日期" width="140" />
      <el-table-column prop="start_time" label="开始时间" width="120" />
      <el-table-column prop="end_time" label="结束时间" width="120" />
      <el-table-column prop="is_available" label="是否可约" width="100">
        <template #default="{ row }">
          <el-tag :type="row.is_available ? 'success' : 'danger'">{{ row.is_available ? '可约' : '休息' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button size="small" @click="edit(row)">编辑</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑排班' : '新增排班'" width="400px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="日期">
          <el-date-picker v-model="form.work_date" type="date" style="width: 100%" />
        </el-form-item>
        <el-form-item label="开始时间">
          <el-input v-model="form.start_time" placeholder="08:00" />
        </el-form-item>
        <el-form-item label="结束时间">
          <el-input v-model="form.end_time" placeholder="18:00" />
        </el-form-item>
        <el-form-item label="可约">
          <el-switch v-model="form.is_available" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request'
import { ElMessage } from 'element-plus'

const schedules = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const form = ref({ id: null, work_date: '', start_time: '08:00', end_time: '18:00', is_available: true })

onMounted(async () => {
  schedules.value = await request.get('/worker/schedules')
})

function edit(row) {
  isEdit.value = true
  form.value = { ...row }
  dialogVisible.value = true
}

async function submit() {
  if (isEdit.value) {
    await request.put('/worker/schedules/' + form.value.id, form.value)
  } else {
    await request.post('/worker/schedules', form.value)
  }
  ElMessage.success('保存成功')
  dialogVisible.value = false
  schedules.value = await request.get('/worker/schedules')
  isEdit.value = false
  form.value = { id: null, work_date: '', start_time: '08:00', end_time: '18:00', is_available: true }
}
</script>
