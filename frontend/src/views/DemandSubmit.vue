<template>
  <div class="page">
    <div class="container">
      <div class="page-head">
        <div>
          <h1>需求中心</h1>
          <p>填写项目需求，提交后可在右侧查看运营跟进状态。</p>
        </div>
        <span class="muted-text">当前企业：{{ auth.user?.company || '—' }}</span>
      </div>

      <div class="two-col">
        <!-- 左侧：提交需求表单 -->
        <el-card shadow="never" class="panel-card">
          <template #header>
            <span class="panel-title">提交需求</span>
          </template>
          <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
            <el-form-item label="需求标题" prop="title">
              <el-input v-model="form.title" placeholder="例如：企业官网改版" maxlength="60" show-word-limit />
            </el-form-item>

            <div class="form-row">
              <el-form-item label="需求类别" prop="category">
                <el-select v-model="form.category" placeholder="请选择" style="width: 100%">
                  <el-option v-for="c in categories" :key="c" :label="c" :value="c" />
                </el-select>
              </el-form-item>
              <el-form-item label="期望交付时间" prop="deadline">
                <el-date-picker
                  v-model="form.deadline"
                  type="date"
                  value-format="YYYY-MM-DD"
                  placeholder="选择日期"
                  style="width: 100%"
                />
              </el-form-item>
            </div>

            <div class="form-row">
              <el-form-item label="预算下限（元）">
                <el-input-number v-model="form.budget_min" :min="0" :step="1000" controls-position="right" style="width: 100%" />
              </el-form-item>
              <el-form-item label="预算上限（元）">
                <el-input-number v-model="form.budget_max" :min="0" :step="1000" controls-position="right" style="width: 100%" />
              </el-form-item>
            </div>

            <el-form-item label="需求描述" prop="description">
              <el-input
                v-model="form.description"
                type="textarea"
                :rows="4"
                placeholder="请描述业务背景、核心功能和期望效果..."
              />
            </el-form-item>

            <div class="contact-block">
              <div class="contact-title">联系方式</div>
              <div class="form-row">
                <el-form-item label="联系人" prop="contact_name">
                  <el-input v-model="form.contact_name" placeholder="例如：张女士" />
                </el-form-item>
                <el-form-item label="手机号" prop="contact_phone">
                  <el-input
                    v-model="form.contact_phone"
                    placeholder="11 位手机号"
                    maxlength="11"
                    show-word-limit
                    @input="form.contact_phone = form.contact_phone.replace(/\D/g, '')"
                  />
                </el-form-item>
              </div>
              <div class="form-row">
                <el-form-item label="微信号">
                  <el-input v-model="form.contact_wechat" placeholder="选填" />
                </el-form-item>
                <el-form-item label="邮箱">
                  <el-input v-model="form.contact_email" placeholder="选填" />
                </el-form-item>
              </div>
              <p class="contact-tip">请确保联系方式务必准确，这是交付方联系您的重要方式</p>
            </div>

            <el-button type="primary" :loading="submitting" @click="submitForm">提交需求</el-button>
            <span class="submit-hint">提交后可选择意向交付人员</span>
          </el-form>
        </el-card>

        <!-- 右侧：我的需求与后台跟进状态 -->
        <el-card shadow="never" class="panel-card" v-loading="loadingMine">
          <template #header>
            <div class="panel-head">
              <span class="panel-title">我的需求</span>
              <el-button text @click="loadMine">刷新</el-button>
            </div>
          </template>

          <el-empty v-if="!mine.length" description="还没有提交过需求" :image-size="80" />
          <div v-else class="mine-list">
            <div class="mine-item" v-for="d in mine" :key="d.id">
              <div class="mine-top">
                <strong>{{ d.title }}</strong>
                <el-tag :type="statusInfo(d.status).type" size="small">{{ statusInfo(d.status).label }}</el-tag>
              </div>
              <div class="mine-meta">
                <span>{{ d.category || '未分类' }}</span>
                <span>{{ formatBudget(d.budget_min, d.budget_max) }}</span>
                <span>{{ formatDate(d.created_at) }}</span>
              </div>
              <div class="mine-remark" v-if="d.remark">运营跟进：{{ d.remark }}</div>
              <!-- 意向交付人员 -->
              <div class="mine-intents" v-if="d.intents && d.intents.length">
                <span class="mine-intents-label">意向人员</span>
                <el-tag v-for="it in d.intents" :key="it.id" size="small" effect="plain">
                  {{ it.provider_name }}
                </el-tag>
              </div>
              <el-button class="mine-intent-btn" text size="small" @click="openIntent(d)">
                {{ d.intents && d.intents.length ? '修改意向人员' : '选择意向人员' }}
              </el-button>
              <!-- 关联订单：让需求方看到交付进度并确认收货 -->
              <div class="mine-order" v-if="d.order">
                <span class="mine-order-no">{{ d.order.order_no }}</span>
                <el-tag :type="orderStatusInfo(d.order.status).type" size="small">
                  {{ orderStatusInfo(d.order.status).label }}
                </el-tag>
                <span class="mine-order-provider" v-if="d.order.provider_name">
                  接单方：{{ d.order.provider_name }}
                </span>
                <el-button
                  v-if="d.order.status === 'completed'"
                  type="primary"
                  size="small"
                  class="mine-accept-btn"
                  @click="acceptOrder(d)"
                >确认收货</el-button>
              </div>
            </div>
          </div>
        </el-card>
      </div>
    </div>

    <!-- 选择意向交付人员弹窗 -->
    <el-dialog v-model="intentVisible" title="选择意向交付人员" width="640px">
      <div class="intent-lead">
        根据您的需求内容，我们为您匹配了以下交付人员。勾选您有意向的人选后，运营团队会尽快与您联系，协助确认后续合作。
      </div>
      <div v-loading="intentLoading" class="intent-list">
        <el-empty v-if="!recommended.length && !intentLoading" description="暂无可选的交付人员" :image-size="70" />
        <div
          v-for="p in recommended"
          :key="p.id"
          class="intent-card"
          :class="{ 'is-selected': selectedIds.includes(p.id) }"
          @click="toggleIntent(p.id)"
        >
          <div class="intent-card-top">
            <el-checkbox :model-value="selectedIds.includes(p.id)" @click.stop="toggleIntent(p.id)">
              <span class="intent-card-name">{{ p.name }}</span>
            </el-checkbox>
            <el-tag v-if="p.matched" type="success" size="small" effect="plain" class="intent-match-tag">匹配您的需求</el-tag>
          </div>
          <div class="intent-card-company">{{ p.company || '独立开发者' }}</div>
          <div class="intent-card-skills">
            <el-tag v-for="s in p.skills" :key="s" size="small" effect="plain">{{ s }}</el-tag>
            <span v-if="!p.skills.length" class="muted-text">暂未填写擅长领域</span>
          </div>
        </div>
      </div>
      <template #footer>
        <span class="intent-footer-tip">可多选，也可稍后在「我的需求」中修改</span>
        <el-button @click="intentVisible = false">取消</el-button>
        <el-button type="primary" :loading="intentSaving" @click="saveIntents">提交意向</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import http from '../api/http'
import { useAuthStore } from '../stores/auth'
import { DEMAND_STATUS, ORDER_STATUS, formatBudget, formatDate } from '../utils/labels'

const auth = useAuthStore()

const formRef = ref()
const submitting = ref(false)
const loadingMine = ref(false)
const mine = ref([])

// 意向选人弹窗
const intentVisible = ref(false)
const intentLoading = ref(false)
const intentSaving = ref(false)
const currentDemandId = ref(null)
const recommended = ref([])
const selectedIds = ref([])

const categories = [
  '网站开发', '小程序开发', '移动端开发', '数据可视化',
  'AI 开发', '物联网', 'Web 系统', '工业软件', '其他',
  // FDE 平台三条初始业务条线（设计文档第 9 节），排在传统外包口径之后
  '数字员工（AI Agent）', '业务流程数字化与自动化', '企业专属 AI 应用与系统研发',
]

const form = reactive({
  title: '',
  category: '',
  description: '',
  budget_min: null,
  budget_max: null,
  deadline: '',
  company: auth.user?.company || '',
  contact_name: auth.user?.name || '',
  contact_phone: auth.user?.phone || '',
  contact_wechat: '',
  contact_email: '',
})

const rules = {
  title: [{ required: true, message: '请填写需求标题', trigger: 'blur' }],
  category: [{ required: true, message: '请选择需求类别', trigger: 'change' }],
  description: [{ required: true, message: '请简单描述一下需求', trigger: 'blur' }],
  contact_name: [{ required: true, message: '请填写联系人', trigger: 'blur' }],
  contact_phone: [
    { required: true, message: '请填写手机号', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value && !/^\d{11}$/.test(value)) {
          callback(new Error('手机号需为 11 位数字'))
        } else {
          callback()
        }
      },
      trigger: 'blur',
    },
  ],
}

function statusInfo(s) {
  return DEMAND_STATUS[s] || { label: s, type: 'info' }
}

function orderStatusInfo(s) {
  return ORDER_STATUS[s] || { label: s, type: 'info' }
}

function toggleIntent(id) {
  const i = selectedIds.value.indexOf(id)
  if (i >= 0) selectedIds.value.splice(i, 1)
  else selectedIds.value.push(id)
}

async function openIntent(d) {
  currentDemandId.value = d.id
  intentVisible.value = true
  intentLoading.value = true
  selectedIds.value = []
  try {
    // 并行加载推荐名单和已选意向
    const [recRes, intentRes] = await Promise.all([
      http.get(`/demands/${d.id}/recommended`),
      http.get(`/demands/${d.id}/intents`),
    ])
    recommended.value = recRes.data
    selectedIds.value = intentRes.data.map((i) => i.provider_id)
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    intentLoading.value = false
  }
}

async function saveIntents() {
  intentSaving.value = true
  try {
    await http.post(`/demands/${currentDemandId.value}/intents`, {
      provider_ids: selectedIds.value,
    })
    ElMessage.success('意向已提交，运营团队会尽快与您联系')
    intentVisible.value = false
    await loadMine()
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    intentSaving.value = false
  }
}

async function acceptOrder(d) {
  try {
    await http.post(`/orders/${d.order.id}/accept`)
    ElMessage.success('已确认收货，需求已结案')
    loadMine()
  } catch (e) {
    ElMessage.error(e.message)
  }
}

async function loadMine() {
  loadingMine.value = true
  try {
    const { data } = await http.get('/demands/mine')
    mine.value = data
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loadingMine.value = false
  }
}

async function submitForm() {
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    const { data: created } = await http.post('/demands', { ...form })
    ElMessage.success('需求已提交，请选择意向交付人员')
    // 重置表单：字段回到初始值，同时清除校验状态（联系人保持预填）
    formRef.value?.resetFields()
    await loadMine()
    // 提交成功后自动弹出选人步骤
    await openIntent(created)
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    submitting.value = false
  }
}

onMounted(loadMine)
</script>
