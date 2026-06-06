<template>
  <div>
    <h2>服务详情</h2>
    <el-row :gutter="20">
      <el-col :span="8" v-for="svc in services" :key="svc.id">
        <el-card style="margin-bottom: 20px">
          <div style="font-size: 16px; font-weight: bold">{{ svc.name }}</div>
          <div style="color: #666; margin-top: 8px">{{ svc.description }}</div>
          <div style="color: #f56c6c; font-size: 20px; margin-top: 12px">
            ¥{{ svc.price }}/{{ svc.unit }}
          </div>
          <div style="margin-top: 12px">
            <el-button type="primary" @click="openOrder(svc)">立即预约</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="dialogVisible" title="预约服务" width="400px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="服务">
          <span>{{ currentSvc?.name }}</span>
        </el-form-item>
        <el-form-item label="地址">
          <el-input v-model="form.address" />
        </el-form-item>
        <el-form-item label="联系人">
          <el-input v-model="form.contact_name" />
        </el-form-item>
        <el-form-item label="电话">
          <el-input v-model="form.contact_phone" />
        </el-form-item>
        <el-form-item label="服务时间">
          <el-date-picker v-model="form.service_date" type="datetime" style="width: 100%" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitOrder">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '../../api/request'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const services = ref([])
const dialogVisible = ref(false)
const currentSvc = ref(null)
const form = ref({ address: '', contact_name: '', contact_phone: '', service_date: '', remark: '' })

onMounted(async () => {
  services.value = await request.get('/services/categories/' + route.params.id + '/services')
})

function openOrder(svc) {
  currentSvc.value = svc
  form.value = { address: '', contact_name: '', contact_phone: '', service_date: '', remark: '' }
  dialogVisible.value = true
}

async function submitOrder() {
  await request.post('/orders', {
    service_id: currentSvc.value.id,
    address: form.value.address,
    contact_name: form.value.contact_name,
    contact_phone: form.value.contact_phone,
    service_date: form.value.service_date,
    remark: form.value.remark
  })
  ElMessage.success('预约成功')
  dialogVisible.value = false
  router.push('/orders')
}
</script>
