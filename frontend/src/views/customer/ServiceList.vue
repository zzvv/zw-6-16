<template>
  <div>
    <h2>服务列表</h2>
    <el-row :gutter="20">
      <el-col :span="6" v-for="cat in categories" :key="cat.id">
        <el-card style="margin-bottom: 20px; cursor: pointer" @click="goCat(cat.id)">
          <div style="font-size: 18px; font-weight: bold">{{ cat.name }}</div>
          <div style="color: #666; margin-top: 8px">{{ cat.description }}</div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '../../api/request'

const router = useRouter()
const categories = ref([])

onMounted(async () => {
  categories.value = await request.get('/services/categories')
})

function goCat(id) {
  router.push('/services/' + id)
}
</script>
