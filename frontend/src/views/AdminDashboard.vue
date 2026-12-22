<template>
  <div class="page">
    <div class="container">
      <div class="page-head">
        <div>
          <h1>运营后台</h1>
          <p>订单、需求、开发者与社群</p>
        </div>
        <el-button text :loading="loading" @click="refreshAll">刷新数据</el-button>
      </div>

      <template v-if="d">
        <!-- 统计带：紧凑数字，不做成同款卡片 -->
        <div class="metrics-strip">
          <div class="metric">
            <div class="metric-label">订单总数</div>
            <div class="metric-value">{{ d.orders.total }}<small>单</small></div>
            <div class="metric-sub">待接单 {{ d.orders.open }} · 进行中 {{ d.orders.in_progress }} · 已完成 {{ d.orders.completed }}</div>
          </div>
          <div class="metric">
            <div class="metric-label">交付金额</div>
            <div class="metric-value">{{ (d.orders.completed_amount / 10000).toFixed(1) }}<small>万元</small></div>
            <div class="metric-sub">仅统计已完成订单</div>
          </div>
          <div class="metric">
            <div class="metric-label">需求总数</div>
            <div class="metric-value">{{ d.demands.total }}<small>条</small></div>
            <div class="metric-sub">待跟进 {{ d.demands.pending }} · 跟进中 {{ d.demands.following }} · 已匹配 {{ d.demands.matched }}</div>
          </div>
          <div class="metric">
            <div class="metric-label">社群成员</div>
            <div class="metric-value">{{ d.communities.members }}<small>人</small></div>
            <div class="metric-sub">共 {{ d.communities.total }} 个社群</div>
          </div>
        </div>

        <!-- 一张主图 + 一组细条排名，不再放三张等大的饼图 -->
        <div class="analytics-grid">
          <div class="main-chart-card">
            <div class="chart-title">近 7 天累计新增订单</div>
            <div class="chart-note">按创建时间逐日累计，含全部状态</div>
            <div ref="trendChartRef" class="chart"></div>
          </div>
          <div class="side-panel">
            <div class="chart-title">开发者构成</div>
            <div class="chart-note">按认证类型统计</div>
            <div class="dev-figure">
              <strong>{{ d.developers.opc }}</strong>
              <span>OPC 独立开发者</span>
              <em>01</em>
            </div>
            <div class="dev-figure">
              <strong>{{ d.developers.fde }}</strong>
              <span>FDE 前沿部署工程师</span>
              <em>02</em>
            </div>
            <div class="dev-bar">
              <span class="dev-bar-seg" :style="{ width: opcShare + '%' }"></span>
              <span class="dev-bar-seg" :style="{ width: (100 - opcShare) + '%' }"></span>
            </div>
            <div class="legend-row">
              <span>OPC {{ opcShare }}%</span>
              <span>FDE {{ 100 - opcShare }}%</span>
            </div>
            <div class="community-note">
              社群 {{ d.communities.total }} 个 · 成员 <strong>{{ d.communities.members }}</strong> 人
            </div>
          </div>
        </div>

        <!-- 活跃度：月度双序列主图 + 近 30 天指标清单 -->
        <div class="activity-grid">
          <div class="main-chart-card">
            <div class="chart-title">近 6 个月需求与入驻趋势</div>
            <div class="chart-note">需求提交与开发者入驻按月对比，看供需两端同步增长</div>
            <div ref="activityChartRef" class="chart"></div>
          </div>
          <div class="side-panel">
            <div class="chart-title">平台活跃度</div>
            <div class="chart-note">近 30 天口径</div>
            <dl class="act-list">
              <div class="act-row">
                <dt>新增需求</dt>
                <dd>{{ a.demand_30d }}<small>条</small></dd>
              </div>
              <div class="act-row">
                <dt>新增入驻</dt>
                <dd>{{ a.onboard_30d }}<small>位</small></dd>
              </div>
              <div class="act-row">
                <dt>派单量</dt>
                <dd>{{ a.dispatch_count }}<small>单</small></dd>
              </div>
              <div class="act-row">
                <dt>匹配推荐调用</dt>
                <dd>{{ a.match_calls }}<small>次</small></dd>
              </div>
              <div class="act-row">
                <dt>活跃交付方占比</dt>
                <dd>{{ a.active_opc_pct }}<small>%</small></dd>
              </div>
              <div class="act-row">
                <dt>平均匹配时长</dt>
                <dd>{{ a.avg_match_days }}<small>天</small></dd>
              </div>
              <div class="act-row">
                <dt>需求响应时效</dt>
                <dd>{{ a.review_hours }}<small>小时</small></dd>
              </div>
              <div class="act-row">
                <dt>复派单率</dt>
                <dd>{{ a.redispatch_rate }}<small>%</small></dd>
              </div>
            </dl>
          </div>
        </div>
      </template>

      <!-- 明细标签页 -->
      <el-tabs v-model="tab" class="admin-tabs">
        <el-tab-pane :label="`意向待办 (${intents.length})`" name="intents">
          <div class="intent-todo-head">
            <span>需求方发布需求后选择的意向交付人员，请尽快联系需求方确认合作。</span>
            <el-button text size="small" @click="loadIntents">刷新</el-button>
          </div>
          <el-table :data="intents" stripe style="width: 100%" v-loading="intentsLoading">
            <el-table-column label="需求标题" min-width="170">
              <template #default="{ row }">{{ row.demand_title }}</template>
            </el-table-column>
            <el-table-column prop="demand_category" label="类别" width="110" />
            <el-table-column label="需求方" min-width="130">
              <template #default="{ row }">
                {{ row.requester_name }}<span class="muted-text"> · {{ row.requester_company }}</span>
              </template>
            </el-table-column>
            <el-table-column label="意向交付人员" min-width="150">
              <template #default="{ row }">
                {{ row.provider_name }}<span class="muted-text"> · {{ row.provider_company }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="provider_skills" label="擅长领域" min-width="150" show-overflow-tooltip />
            <el-table-column label="标记时间" width="130">
              <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <el-tab-pane :label="`需求跟进 (${demands.length})`" name="demands">
          <div class="filter-bar">
            <el-select v-model="demandFilter.status" placeholder="全部状态" clearable style="width: 150px" @change="loadDemands">
              <el-option label="待跟进" value="pending" />
              <el-option label="跟进中" value="following" />
              <el-option label="已匹配" value="matched" />
              <el-option label="已关闭" value="closed" />
            </el-select>
            <el-input
              v-model="demandFilter.keyword"
              placeholder="搜索需求标题 / 企业"
              clearable
              style="width: 240px"
              @keyup.enter="loadDemands"
              @clear="loadDemands"
            />
            <el-button type="primary" plain @click="loadDemands">查询</el-button>
          </div>

          <el-table :data="demands" stripe style="width: 100%">
            <el-table-column prop="title" label="需求标题" min-width="170" />
            <el-table-column prop="company" label="企业" min-width="130" />
            <el-table-column prop="category" label="类别" width="110" />
            <el-table-column label="预算" width="180">
              <template #default="{ row }">{{ formatBudget(row.budget_min, row.budget_max) }}</template>
            </el-table-column>
            <el-table-column label="状态" width="95">
              <template #default="{ row }">
                <el-tag :type="demandStatus(row.status).type" size="small">{{ demandStatus(row.status).label }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="remark" label="跟进备注" min-width="180" show-overflow-tooltip />
            <el-table-column label="提交时间" width="115">
              <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
            </el-table-column>
            <el-table-column label="操作" width="80" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" link @click="openFollow(row)">跟进</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <el-tab-pane :label="`订单管理 (${orders.length})`" name="orders">
          <div class="filter-bar">
            <el-select v-model="orderFilter.status" placeholder="全部状态" clearable style="width: 150px" @change="loadOrders">
              <el-option label="待接单" value="open" />
              <el-option label="进行中" value="in_progress" />
              <el-option label="已完成" value="completed" />
            </el-select>
          </div>

          <el-table :data="orders" stripe style="width: 100%">
            <el-table-column prop="order_no" label="订单编号" width="135" />
            <el-table-column prop="title" label="订单标题" min-width="170" />
            <el-table-column prop="company" label="企业" min-width="130" />
            <el-table-column prop="category" label="类别" width="115" />
            <el-table-column label="金额" width="115">
              <template #default="{ row }">{{ formatMoney(row.amount) }}</template>
            </el-table-column>
            <el-table-column label="状态" width="95">
              <template #default="{ row }">
                <el-tag :type="orderStatus(row.status).type" size="small">{{ orderStatus(row.status).label }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="provider_name" label="接单方" width="90" />
            <el-table-column label="创建时间" width="115">
              <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
            </el-table-column>
            <el-table-column label="操作" width="100" fixed="right">
              <template #default="{ row }">
                <el-button v-if="row.status === 'in_progress'" type="primary" link @click="adminComplete(row)">标记完成</el-button>
                <span v-else class="muted-text">—</span>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <el-tab-pane label="开发者与社群" name="ecosystem">
          <div class="eco-grid">
            <div>
              <div class="sub-title">
                开发者社群（{{ eco.communities.length }} 个）
                <el-button type="primary" link size="small" @click="communityDialogVisible = true">+ 新增社群</el-button>
              </div>
              <el-table :data="eco.communities" stripe size="small">
                <el-table-column prop="name" label="社群名称" min-width="130" />
                <el-table-column prop="city" label="城市" width="64" />
                <el-table-column prop="member_count" label="成员数" width="72" />
                <el-table-column prop="description" label="简介" min-width="130" show-overflow-tooltip />
                <el-table-column label="操作" width="60" fixed="right">
                  <template #default="{ row }">
                    <el-button type="danger" link size="small" @click="removeCommunity(row)">删除</el-button>
                  </template>
                </el-table-column>
              </el-table>
              <p class="muted-text eco-hint">新增社群后，首页「社群」数字会自动更新。开发者数字来自已注册的接单方账号。</p>
            </div>
            <div>
              <div class="sub-title">
                开发者（{{ eco.developers.length }} 人）
              </div>
              <el-table :data="eco.developers" stripe size="small" max-height="340">
                <el-table-column prop="name" label="姓名" width="76" />
                <el-table-column label="类型" width="74">
                  <template #default="{ row }">
                    <el-tag size="small" :type="row.dev_type === 'FDE' ? 'warning' : 'info'">{{ row.dev_type }}</el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="skills" label="技能" min-width="140" />
                <el-table-column prop="city" label="城市" width="66" />
                <el-table-column label="经验" width="64">
                  <template #default="{ row }">{{ row.years }} 年</template>
                </el-table-column>
                <el-table-column prop="rating" label="评分" width="58" />
              </el-table>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>

    <!-- 新增社群弹窗 -->
    <el-dialog v-model="communityDialogVisible" title="新增社群" width="480px">
      <el-form ref="communityFormRef" :model="communityForm" :rules="communityRules" label-position="top">
        <el-form-item label="社群名称" prop="name">
          <el-input v-model="communityForm.name" placeholder="例如：杭州 Vue 开发者群" maxlength="100" />
        </el-form-item>
        <div class="form-row">
          <el-form-item label="城市">
            <el-input v-model="communityForm.city" placeholder="选填" />
          </el-form-item>
          <el-form-item label="成员数">
            <el-input-number v-model="communityForm.member_count" :min="0" style="width: 100%" />
          </el-form-item>
        </div>
        <el-form-item label="简介">
          <el-input v-model="communityForm.description" type="textarea" :rows="3" placeholder="选填" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="communityDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="communitySaving" @click="saveCommunity">保存</el-button>
      </template>
    </el-dialog>

    <!-- 需求跟进弹窗 -->
    <el-dialog v-model="followVisible" title="需求跟进" width="520px">
      <el-form label-position="top">
        <el-form-item label="需求标题">
          <div class="dialog-title-text">{{ followForm.title }}</div>
        </el-form-item>
        <el-form-item label="跟进状态">
          <el-select v-model="followForm.status" style="width: 100%">
            <el-option label="待跟进" value="pending" />
            <el-option label="跟进中" value="following" />
            <el-option label="已匹配" value="matched" />
            <el-option label="已关闭" value="closed" />
          </el-select>
        </el-form-item>
        <el-form-item label="跟进备注（需求方可见）">
          <el-input
            v-model="followForm.remark"
            type="textarea"
            :rows="4"
            placeholder="例如：已电话沟通，确认需求范围，下周给出报价方案"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="followVisible = false">取消</el-button>
        <el-button type="primary" :loading="followSaving" @click="saveFollow">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import * as echarts from 'echarts'
import { ElMessage, ElMessageBox } from 'element-plus'
import http from '../api/http'
import { DEMAND_STATUS, ORDER_STATUS, formatBudget, formatDate, formatMoney } from '../utils/labels'

const loading = ref(false)
const tab = ref('demands')
const d = ref(null)
const demands = ref([])
const orders = ref([])
const eco = ref({ communities: [], developers: [] })
const intents = ref([])
const intentsLoading = ref(false)

const demandFilter = reactive({ status: '', keyword: '' })
const orderFilter = reactive({ status: '' })

// 跟进弹窗
const followVisible = ref(false)
const followSaving = ref(false)
const followForm = reactive({ id: null, title: '', status: 'pending', remark: '' })

// 新增社群弹窗
const communityDialogVisible = ref(false)
const communitySaving = ref(false)
const communityFormRef = ref()
const communityForm = reactive({ name: '', city: '', member_count: 0, description: '' })
const communityRules = {
  name: [{ required: true, message: '请填写社群名称', trigger: 'blur' }],
}

async function saveCommunity() {
  if (!communityFormRef.value) return
  const valid = await communityFormRef.value.validate().catch(() => false)
  if (!valid) return
  communitySaving.value = true
  try {
    await http.post('/admin/communities', { ...communityForm })
    ElMessage.success('社群已新增，首页数字已更新')
    communityDialogVisible.value = false
    communityFormRef.value.resetFields()
    await Promise.all([loadDashboard(), loadEco()])
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    communitySaving.value = false
  }
}

async function removeCommunity(row) {
  try {
    await ElMessageBox.confirm(`确认删除社群「${row.name}」吗？`, '删除社群', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning',
    })
  } catch {
    return
  }
  try {
    await http.delete(`/admin/communities/${row.id}`)
    ElMessage.success('社群已删除')
    await Promise.all([loadDashboard(), loadEco()])
  } catch (e) {
    ElMessage.error(e.message)
  }
}

// 图表
const trendChartRef = ref(null)
const activityChartRef = ref(null)
let charts = []

const a = computed(() => d.value?.activity || {
  demand_30d: 0, onboard_30d: 0, dispatch_count: 0, match_calls: 0,
  active_opc_pct: 0, avg_match_days: 0, review_hours: 0, redispatch_rate: 0,
})

const opcCount = computed(() => eco.value.developers.filter((x) => x.dev_type === 'OPC').length)
const fdeCount = computed(() => eco.value.developers.filter((x) => x.dev_type === 'FDE').length)
const opcShare = computed(() => {
  const total = opcCount.value + fdeCount.value
  return total ? Math.round((opcCount.value / total) * 100) : 0
})

function demandStatus(s) {
  return DEMAND_STATUS[s] || { label: s, type: 'info' }
}

function orderStatus(s) {
  return ORDER_STATUS[s] || { label: s, type: 'info' }
}

// ---------- 数据加载 ----------
async function loadDashboard() {
  const { data } = await http.get('/admin/dashboard')
  d.value = data
  await nextTick()
  initCharts()
}

async function loadDemands() {
  const params = {}
  if (demandFilter.status) params.status = demandFilter.status
  if (demandFilter.keyword) params.keyword = demandFilter.keyword
  const { data } = await http.get('/admin/demands', { params })
  demands.value = data
}

async function loadOrders() {
  const params = {}
  if (orderFilter.status) params.status = orderFilter.status
  const { data } = await http.get('/admin/orders', { params })
  orders.value = data
}

async function loadEco() {
  const { data } = await http.get('/admin/ecosystem')
  eco.value = data
}

async function loadIntents() {
  intentsLoading.value = true
  try {
    const { data } = await http.get('/admin/intents')
    intents.value = data
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    intentsLoading.value = false
  }
}

async function refreshAll() {
  loading.value = true
  try {
    await Promise.all([loadDashboard(), loadDemands(), loadOrders(), loadEco(), loadIntents()])
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

// ---------- 跟进 / 完成订单 ----------
function openFollow(row) {
  followForm.id = row.id
  followForm.title = row.title
  followForm.status = row.status
  followForm.remark = row.remark || ''
  followVisible.value = true
}

async function saveFollow() {
  followSaving.value = true
  try {
    await http.patch(`/admin/demands/${followForm.id}`, {
      status: followForm.status,
      remark: followForm.remark,
    })
    ElMessage.success('跟进信息已更新')
    followVisible.value = false
    await Promise.all([loadDashboard(), loadDemands()])
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    followSaving.value = false
  }
}

async function adminComplete(row) {
  try {
    await http.patch(`/admin/orders/${row.id}`, { status: 'completed' })
    ElMessage.success('订单已标记完成')
    await Promise.all([loadDashboard(), loadOrders()])
  } catch (e) {
    ElMessage.error(e.message)
  }
}

// ---------- 图表 ----------
function disposeCharts() {
  charts.forEach((c) => c.dispose())
  charts = []
}

function initCharts() {
  if (!d.value || !trendChartRef.value) return
  disposeCharts()

  const val = d.value
  const cumulative = []
  val.trend.forEach((t) => {
    cumulative.push((cumulative[cumulative.length - 1] || 0) + t.count)
  })
  const chart = echarts.init(trendChartRef.value)
  chart.setOption({
    grid: { left: 32, right: 16, top: 24, bottom: 28 },
    tooltip: {
      trigger: 'axis',
      backgroundColor: '#ffffff',
      borderColor: 'rgba(21, 42, 56, 0.22)',
      textStyle: { color: '#152a38', fontSize: 12 },
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: val.trend.map((t) => t.date),
      axisLine: { lineStyle: { color: 'rgba(21, 42, 56, 0.22)' } },
      axisTick: { show: false },
      axisLabel: { color: '#8296a2', fontSize: 11, fontFamily: 'monospace' },
    },
    yAxis: {
      type: 'value',
      minInterval: 1,
      axisLine: { show: false },
      axisTick: { show: false },
      splitLine: { lineStyle: { color: 'rgba(21, 42, 56, 0.08)' } },
      axisLabel: { color: '#8296a2', fontSize: 11, fontFamily: 'monospace' },
    },
    series: [
      {
        name: '累计订单',
        type: 'line',
        smooth: 0.3,
        symbol: 'circle',
        symbolSize: 6,
        lineStyle: { color: '#1e4e6b', width: 2 },
        itemStyle: { color: '#1e4e6b' },
        areaStyle: { color: 'rgba(30, 78, 107, 0.10)' },
        data: cumulative,
      },
    ],
  })
  charts.push(chart)

  // 活跃度主图：近 6 个月需求 vs 入驻，双折线
  if (activityChartRef.value && val.activity?.monthly?.length) {
    const act = echarts.init(activityChartRef.value)
    const mk = val.activity.monthly
    act.setOption({
      grid: { left: 32, right: 16, top: 40, bottom: 28 },
      legend: {
        top: 4, right: 0, itemWidth: 14, itemHeight: 2, icon: 'rect',
        textStyle: { color: '#8296a2', fontSize: 11 },
      },
      tooltip: {
        trigger: 'axis',
        backgroundColor: '#ffffff',
        borderColor: 'rgba(21, 42, 56, 0.22)',
        textStyle: { color: '#152a38', fontSize: 12 },
      },
      xAxis: {
        type: 'category',
        boundaryGap: false,
        data: mk.map((x) => x.month),
        axisLine: { lineStyle: { color: 'rgba(21, 42, 56, 0.22)' } },
        axisTick: { show: false },
        axisLabel: { color: '#8296a2', fontSize: 11, fontFamily: 'monospace' },
      },
      yAxis: {
        type: 'value',
        minInterval: 1,
        axisLine: { show: false },
        axisTick: { show: false },
        splitLine: { lineStyle: { color: 'rgba(21, 42, 56, 0.08)' } },
        axisLabel: { color: '#8296a2', fontSize: 11, fontFamily: 'monospace' },
      },
      series: [
        {
          name: '新增需求',
          type: 'line',
          smooth: 0.3,
          symbol: 'circle',
          symbolSize: 5,
          lineStyle: { color: '#1e4e6b', width: 2 },
          itemStyle: { color: '#1e4e6b' },
          areaStyle: { color: 'rgba(30, 78, 107, 0.09)' },
          data: mk.map((x) => x.demands),
        },
        {
          name: '新增入驻',
          type: 'line',
          smooth: 0.3,
          symbol: 'circle',
          symbolSize: 5,
          lineStyle: { color: '#c4452d', width: 2, type: 'dashed' },
          itemStyle: { color: '#c4452d' },
          data: mk.map((x) => x.onboards),
        },
      ],
    })
    charts.push(act)
  }
}

function handleResize() {
  charts.forEach((c) => c.resize())
}

onMounted(() => {
  window.addEventListener('resize', handleResize)
  refreshAll()
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  disposeCharts()
})
</script>
