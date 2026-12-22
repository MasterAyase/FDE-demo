<template>
  <div class="page">
    <div class="container">
      <div class="page-head">
        <div>
          <h1>订单大厅</h1>
          <p>浏览已发布的开发订单，选择擅长的项目接单并按时交付。</p>
        </div>
      </div>

      <el-tabs v-model="tab" class="hall-tabs" @tab-change="loadOrders">
        <el-tab-pane label="全部订单" name="hall" />
        <el-tab-pane label="我接的单" name="mine" />
      </el-tabs>

      <div class="filter-bar">
        <el-select v-model="filters.status" placeholder="全部状态" clearable style="width: 150px" @change="loadOrders">
          <el-option label="待接单" value="open" />
          <el-option label="进行中" value="in_progress" />
          <el-option label="已完成" value="completed" />
        </el-select>
        <el-input
          v-model="filters.keyword"
          placeholder="搜索订单标题 / 编号 / 类别"
          clearable
          style="width: 260px"
          @keyup.enter="loadOrders"
          @clear="loadOrders"
        />
        <el-button type="primary" plain @click="loadOrders">搜索</el-button>
      </div>

      <div v-loading="loading">
        <el-empty v-if="!loading && !orders.length" description="暂无符合条件的订单" />
        <div v-else class="order-list">
          <div class="order-card" v-for="o in orders" :key="o.id">
            <div class="order-main">
              <div class="order-head">
                <span class="order-no">{{ o.order_no }}</span>
                <span class="status-stamp" :class="stampClass(o.status)">{{ statusInfo(o.status).label }}</span>
              </div>
              <h3>{{ o.title }}</h3>
              <p class="order-desc">{{ o.description }}</p>
              <div class="order-meta">
                <span><el-icon><OfficeBuilding /></el-icon>{{ o.company || '—' }}</span>
                <span><el-icon><CollectionTag /></el-icon>{{ o.category || '未分类' }}</span>
                <span v-if="o.provider_name"><el-icon><User /></el-icon>{{ o.provider_name }}</span>
                <span><el-icon><Calendar /></el-icon>{{ formatDate(o.created_at) }}</span>
              </div>
            </div>
            <div class="order-side">
              <div class="order-amount">{{ formatMoney(o.amount) }}</div>
              <div class="order-actions">
                <el-button v-if="o.status === 'open'" type="primary" @click="take(o)">接单</el-button>
                <el-button
                  v-if="o.status === 'in_progress' && o.provider_id === auth.user?.id"
                  @click="complete(o)"
                >完成交付</el-button>
                <el-button text @click="openDetail(o)">查看详情</el-button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 订单详情抽屉 -->
    <el-drawer v-model="detailVisible" title="订单详情" size="620px" class="order-detail-drawer">
      <template v-if="detail">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="订单编号">{{ detail.order_no }}</el-descriptions-item>
          <el-descriptions-item label="订单标题">{{ detail.title }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <span class="status-stamp" :class="stampClass(detail.status)">{{ statusInfo(detail.status).label }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="发布企业">{{ detail.company || '—' }}</el-descriptions-item>
          <el-descriptions-item label="类别">{{ detail.category || '未分类' }}</el-descriptions-item>
          <el-descriptions-item label="订单金额">{{ formatMoney(detail.amount) }}</el-descriptions-item>
          <el-descriptions-item label="接单方">{{ detail.provider_name || '待接单' }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatDate(detail.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="接单时间">{{ formatDate(detail.taken_at) }}</el-descriptions-item>
          <el-descriptions-item label="完成时间">{{ formatDate(detail.completed_at) }}</el-descriptions-item>
          <el-descriptions-item label="需求描述">{{ detail.description || '—' }}</el-descriptions-item>
        </el-descriptions>

        <div class="detail-contact">
          <div class="detail-contact-title">联系方式</div>
          <el-descriptions :column="2" border size="small">
            <el-descriptions-item label="联系人">{{ detail.contact_name || '—' }}</el-descriptions-item>
            <el-descriptions-item label="手机号">{{ detail.contact_phone || '—' }}</el-descriptions-item>
            <el-descriptions-item label="微信号">{{ detail.contact_wechat || '—' }}</el-descriptions-item>
            <el-descriptions-item label="邮箱">{{ detail.contact_email || '—' }}</el-descriptions-item>
          </el-descriptions>
        </div>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import http from '../api/http'
import { useAuthStore } from '../stores/auth'
import { ORDER_STATUS, formatDate, formatMoney } from '../utils/labels'

const auth = useAuthStore()

const loading = ref(false)
const orders = ref([])
const tab = ref('hall')
const filters = reactive({ status: '', keyword: '' })

const detail = ref(null)
const detailVisible = ref(false)

function statusInfo(s) {
  return ORDER_STATUS[s] || { label: s, type: 'info' }
}

function stampClass(s) {
  return { in_progress: 'is-accent', completed: 'is-positive' }[s] || ''
}

async function loadOrders() {
  loading.value = true
  try {
    const params = {}
    if (filters.status) params.status = filters.status
    if (filters.keyword) params.keyword = filters.keyword
    if (tab.value === 'mine') params.only_mine = true
    const { data } = await http.get('/orders', { params })
    orders.value = data
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

async function take(o) {
  try {
    await ElMessageBox.confirm(
      `确认接下「${o.title}」吗？接单后请按约定时间交付。`,
      '确认接单',
      { confirmButtonText: '确认接单', cancelButtonText: '再想想', type: 'info' }
    )
  } catch {
    return
  }
  try {
    await http.post(`/orders/${o.id}/take`)
    ElMessage.success('接单成功，订单已进入“进行中”')
    loadOrders()
  } catch (e) {
    ElMessage.error(e.message)
  }
}

async function complete(o) {
  try {
    await ElMessageBox.confirm(`确认「${o.title}」已完成交付吗？`, '完成交付', {
      confirmButtonText: '确认完成',
      cancelButtonText: '取消',
      type: 'success',
    })
  } catch {
    return
  }
  try {
    await http.post(`/orders/${o.id}/complete`)
    ElMessage.success('订单已完成交付')
    loadOrders()
  } catch (e) {
    ElMessage.error(e.message)
  }
}

function openDetail(o) {
  detail.value = o
  detailVisible.value = true
}

onMounted(loadOrders)
</script>
