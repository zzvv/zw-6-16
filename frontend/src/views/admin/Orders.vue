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
          <el-button v-if="row.status === 'pending'" size="small" type="primary" @click="openAssign(row)">智能派单</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="智能派单推荐" width="680px" :close-on-click-modal="false">
      <el-descriptions :column="2" border size="small" style="margin-bottom: 16px;">
        <el-descriptions-item label="订单号">{{ currentOrder?.order_no }}</el-descriptions-item>
        <el-descriptions-item label="服务时间">{{ formatDate(currentOrder?.service_date) }}</el-descriptions-item>
        <el-descriptions-item label="服务地址" :span="2">{{ currentOrder?.address }}</el-descriptions-item>
      </el-descriptions>

      <div v-loading="recommendLoading" style="min-height: 200px;">
        <el-divider content-position="left">
          <el-icon><Star /></el-icon>
          <span style="margin-left: 6px; font-weight: 600;">系统推荐人选</span>
        </el-divider>

        <el-empty v-if="!recommendLoading && recommendedWorkers.length === 0" description="暂无合适的推荐人选，请手动选择">
          <template #image>
            <el-empty description="暂无匹配的家政人员" />
          </template>
        </el-empty>

        <div v-else class="recommend-list">
          <div
            v-for="(worker, index) in recommendedWorkers"
            :key="worker.worker_id"
            class="recommend-card"
            :class="{ 'is-selected': workerId === worker.worker_id }"
            @click="workerId = worker.worker_id"
          >
            <div class="recommend-header">
              <div class="recommend-badge" :class="'rank-' + (index + 1)">
                {{ index === 0 ? '最优' : index === 1 ? '推荐' : '备选' }}
              </div>
              <div class="worker-name">{{ worker.real_name }}</div>
              <el-rate :model-value="worker.rating" disabled size="small" />
              <div class="match-score">
                <span>匹配度</span>
                <el-progress :percentage="Math.min(100, worker.score)" :color="getScoreColor(worker.score)" :stroke-width="10" style="width: 100px;" />
              </div>
            </div>
            <div class="recommend-body">
              <div class="worker-info">
                <span><el-icon><Phone /></el-icon> {{ worker.phone || '暂无电话' }}</span>
                <span><el-icon><Trophy /></el-icon> {{ worker.experience }}年经验</span>
                <span><el-icon><ChatDotRound /></el-icon> {{ worker.review_count }}条评价</span>
              </div>
              <div class="worker-skills" v-if="worker.skills">
                <span class="label">技能：</span>
                <el-tag v-for="s in parseSkills(worker.skills)" :key="s" size="small" type="info" effect="plain" style="margin-right: 4px;">{{ s }}</el-tag>
              </div>
              <div class="worker-area" v-if="worker.service_area">
                <span class="label">服务区域：</span>{{ worker.service_area }}
              </div>
              <div class="match-reasons">
                <div v-for="(reason, ri) in worker.match_reasons" :key="ri" class="reason-item">
                  <el-icon v-if="isPositiveReason(reason)"><CircleCheckFilled color="#67c23a" /></el-icon>
                  <el-icon v-else><WarningFilled color="#e6a23c" /></el-icon>
                  <span>{{ reason }}</span>
                </div>
              </div>
            </div>
            <div class="recommend-footer">
              <el-button type="primary" size="small" @click.stop="quickAssign(worker.worker_id)">
                <el-icon><Check /></el-icon>一键采纳
              </el-button>
            </div>
          </div>
        </div>

        <el-divider content-position="left">
          <span style="font-weight: 600;">或 手动指定</span>
        </el-divider>

        <el-select v-model="workerId" placeholder="从全部家政人员中选择" style="width: 100%;" clearable>
          <el-option v-for="w in workers" :key="w.id" :label="w.real_name + ' (' + w.username + ')'" :value="w.id" />
        </el-select>
      </div>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :disabled="!workerId" @click="submitAssign">确认分配</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request'
import { ElMessage } from 'element-plus'
import { Star, Phone, Trophy, ChatDotRound, CircleCheckFilled, WarningFilled, Check } from '@element-plus/icons-vue'

const orders = ref([])
const workers = ref([])
const dialogVisible = ref(false)
const currentOrder = ref(null)
const workerId = ref(null)
const recommendLoading = ref(false)
const recommendedWorkers = ref([])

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

function formatDate(d) {
  if (!d) return ''
  const date = new Date(d)
  return date.toLocaleString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
}

function parseSkills(skills) {
  if (!skills) return []
  return skills.split(/[,，、]/).filter(s => s.trim()).slice(0, 5)
}

function isPositiveReason(reason) {
  const negativeKeywords = ['不匹配', '无', '未', '不在']
  return !negativeKeywords.some(k => reason.includes(k))
}

function getScoreColor(score) {
  if (score >= 80) return '#67c23a'
  if (score >= 60) return '#409eff'
  if (score >= 40) return '#e6a23c'
  return '#f56c6c'
}

async function openAssign(row) {
  currentOrder.value = row
  workerId.value = null
  recommendedWorkers.value = []
  dialogVisible.value = true
  recommendLoading.value = true
  try {
    recommendedWorkers.value = await request.get(`/admin/orders/${row.id}/recommend-workers?top_k=3`)
    if (recommendedWorkers.value.length > 0) {
      workerId.value = recommendedWorkers.value[0].worker_id
    }
  } catch (e) {
    console.error(e)
  } finally {
    recommendLoading.value = false
  }
}

async function quickAssign(wid) {
  workerId.value = wid
  await submitAssign()
}

async function submitAssign() {
  if (!workerId.value) {
    ElMessage.warning('请先选择家政人员')
    return
  }
  await request.post('/admin/orders/' + currentOrder.value.id + '/assign?worker_id=' + workerId.value)
  ElMessage.success('分配成功')
  dialogVisible.value = false
  orders.value = await request.get('/admin/orders')
}
</script>

<style scoped>
.recommend-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 16px;
}
.recommend-card {
  border: 2px solid #e4e7ed;
  border-radius: 10px;
  padding: 14px;
  cursor: pointer;
  transition: all 0.2s;
  background: #fff;
}
.recommend-card:hover {
  border-color: #c0c4cc;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}
.recommend-card.is-selected {
  border-color: #409eff;
  background: #ecf5ff;
  box-shadow: 0 2px 12px rgba(64, 158, 255, 0.15);
}
.recommend-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 10px;
  border-bottom: 1px dashed #ebeef5;
}
.recommend-badge {
  padding: 2px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
  color: #fff;
}
.recommend-badge.rank-1 {
  background: linear-gradient(135deg, #ff6b6b, #ee5a24);
}
.recommend-badge.rank-2 {
  background: linear-gradient(135deg, #409eff, #1e90ff);
}
.recommend-badge.rank-3 {
  background: linear-gradient(135deg, #909399, #606266);
}
.worker-name {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}
.match-score {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #606266;
}
.recommend-body {
  padding: 10px 0;
}
.worker-info {
  display: flex;
  gap: 18px;
  font-size: 13px;
  color: #606266;
  margin-bottom: 8px;
}
.worker-info span {
  display: flex;
  align-items: center;
  gap: 4px;
}
.worker-skills,
.worker-area {
  font-size: 13px;
  color: #606266;
  margin-bottom: 8px;
}
.worker-skills .label,
.worker-area .label {
  color: #909399;
}
.match-reasons {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 14px;
  margin-top: 8px;
}
.reason-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #606266;
}
.recommend-footer {
  padding-top: 10px;
  border-top: 1px dashed #ebeef5;
  display: flex;
  justify-content: flex-end;
}
</style>
