<template>
  <div>
    <h2>服务项目</h2>
    <el-button type="primary" @click="openDialog()" style="margin-bottom: 16px">新增服务</el-button>
    <el-table :data="services" border>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="名称" />
      <el-table-column prop="category_name" label="分类" />
      <el-table-column prop="price" label="价格" />
      <el-table-column prop="unit" label="单位" />
      <el-table-column prop="duration" label="时长(分钟)" />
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

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑服务' : '新增服务'" width="400px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="分类">
          <el-select v-model="form.category_id" style="width: 100%">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" /></el-form-item>
        <el-form-item label="价格"><el-input-number v-model="form.price" :precision="2" /></el-form-item>
        <el-form-item label="单位"><el-input v-model="form.unit" /></el-form-item>
        <el-form-item label="时长"><el-input-number v-model="form.duration" /></el-form-item>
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

const services = ref([])
const categories = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const form = ref({ id: null, category_id: null, name: '', description: '', price: 0, unit: '次', duration: 60 })

onMounted(async () => {
  categories.value = await request.get('/services/categories')
  services.value = await request.get('/services/search')
})

function openDialog(row = null) {
  isEdit.value = !!row
  form.value = row ? { ...row } : { id: null, category_id: categories.value[0]?.id, name: '', description: '', price: 0, unit: '次', duration: 60 }
  dialogVisible.value = true
}

async function submit() {
  if (isEdit.value) {
    await request.put('/admin/services/' + form.value.id, form.value)
  } else {
    await request.post('/admin/services', form.value)
  }
  ElMessage.success('保存成功')
  dialogVisible.value = false
  services.value = await request.get('/services/search')
}
</script>
