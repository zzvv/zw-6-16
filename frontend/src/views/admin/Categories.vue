<template>
  <div>
    <h2>服务分类</h2>
    <el-button type="primary" @click="openDialog()" style="margin-bottom: 16px">新增分类</el-button>
    <el-table :data="categories" border>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="名称" />
      <el-table-column prop="description" label="描述" />
      <el-table-column prop="sort_order" label="排序" width="80" />
      <el-table-column prop="is_active" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'danger'">{{ row.is_active ? '启用' : '禁用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button size="small" @click="openDialog(row)">编辑</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑分类' : '新增分类'" width="400px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" /></el-form-item>
        <el-form-item label="图标"><el-input v-model="form.icon" /></el-form-item>
        <el-form-item label="排序"><el-input-number v-model="form.sort_order" /></el-form-item>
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

const categories = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const form = ref({ id: null, name: '', description: '', icon: '', sort_order: 0 })

onMounted(async () => {
  categories.value = await request.get('/services/categories')
})

function openDialog(row = null) {
  isEdit.value = !!row
  form.value = row ? { ...row } : { id: null, name: '', description: '', icon: '', sort_order: 0 }
  dialogVisible.value = true
}

async function submit() {
  if (isEdit.value) {
    await request.put('/admin/categories/' + form.value.id, form.value)
  } else {
    await request.post('/admin/categories', form.value)
  }
  ElMessage.success('保存成功')
  dialogVisible.value = false
  categories.value = await request.get('/services/categories')
}
</script>
