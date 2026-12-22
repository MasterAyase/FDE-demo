<template>
  <div class="home" v-loading="loading">
    <!-- 顶部主视觉：文字在安静的一侧，右侧是唯一承载颜色的工单预览 -->
    <section class="hero">
      <div class="container hero-inner">
        <div class="hero-copy">
          <h1 v-reveal>让每一条企业需求<br />有人接、有人跟、有结果</h1>
          <p class="hero-sub" v-reveal="80">
            提交需求，匹配您专属的 FDE 前沿部署工程师
          </p>
          <div class="hero-actions" v-reveal="150">
            <el-button type="primary" size="large" @click="goWithRole('/demand', 'demander', '发布需求请使用需求方账号登录')">
              发布需求
            </el-button>
            <a class="hero-text-link" href="#" @click.prevent="goWithRole('/orders', 'provider', '查看订单请使用接单方账号登录')">
              查看订单大厅
            </a>
          </div>
        </div>

        <div class="hero-visual" v-reveal="120">
          <div class="work-order">
            <div class="wo-top">
              <span class="wo-no">{{ workOrderNo }}</span>
              <span class="status-stamp">已交付</span>
            </div>
            <div class="wo-body">
              <!-- 动态区：每个案例切换时重播入场动画（:key 触发重新挂载） -->
              <div class="wo-dynamic" :key="activeCase">
                <h2 class="wo-title">{{ preview.title }}</h2>
                <dl class="wo-meta">
                  <div>
                    <dt>企业</dt>
                    <dd>{{ preview.company }}</dd>
                  </div>
                  <div>
                    <dt>类别</dt>
                    <dd>{{ preview.category }}</dd>
                  </div>
                </dl>
                <div class="wo-figure">
                  <span>交付结果</span>
                  <strong>{{ preview.result }}</strong>
                </div>
              </div>
              <div class="wo-rail">
                <div
                  v-for="(step, i) in ['需求提交', '开发者匹配', '项目交付', '验收完成']"
                  :key="step"
                  class="wo-rail-step"
                  :class="{ 'is-done': i < 3 }"
                >
                  <span class="wo-rail-node"></span>
                  {{ step }}
                </div>
              </div>
            </div>
            <div class="wo-foot">
              <span>OPC / FDE 协同交付</span>
              <!-- 工单式分段指示器：点击切换案例，自动轮播时同步高亮 -->
              <div class="wo-dots" role="tablist" aria-label="交付案例轮播">
                <button
                  v-for="(c, i) in previewCases"
                  :key="c.id"
                  class="wo-dot"
                  :class="{ 'is-on': i === activeCase }"
                  role="tab"
                  :aria-selected="i === activeCase"
                  :aria-label="`第 ${i + 1} 单：${c.title}`"
                  @click="setCase(i)"
                ></button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 总体数字：一条数据带，数字从 0 滚动到目标值 -->
    <section class="stats-band">
      <div class="container stats-grid">
        <div class="stat-item" v-for="(item, i) in statCards" :key="item.label" v-reveal="i * 60">
          <div class="stat-value">{{ formatStat(i) }}<span class="stat-unit">{{ item.unit }}</span></div>
          <div class="stat-label">{{ item.label }}</div>
        </div>
      </div>
    </section>

    <!-- 供需丰富度：内容收窄居中，三组分布各用一种图表样式 -->
    <section class="section section-alt richness">
      <div class="container">
        <div class="section-head">
          <h2>供需丰富度</h2>
          <p>平台已沉淀的需求、交付方与能力分布，一眼看清供需两端。</p>
        </div>
        <div class="richness-inner" v-if="richness">
          <!-- 六项计数：一条紧凑索引带 -->
          <div class="richness-counts">
            <div class="rc-item" v-for="item in richnessCounts" :key="item.label">
              <div class="rc-value">{{ item.value }}<span class="rc-unit">{{ item.unit }}</span></div>
              <div class="rc-label">{{ item.label }}</div>
            </div>
          </div>
          <!-- 三种图表：环形（认证）/ 柱状（预算）/ 横条（地域） -->
          <div class="richness-charts">
            <div class="chart-panel">
              <div class="chart-panel-head">
                <span class="chart-title">认证等级</span>
                <span class="chart-note">按交付方评分分档</span>
              </div>
              <div class="donut-wrap">
                <svg viewBox="0 0 100 100" class="donut" aria-hidden="true">
                  <circle cx="50" cy="50" r="42" fill="none" stroke="var(--raised)" stroke-width="10" />
                  <circle
                    v-for="s in certRing" :key="s.label"
                    cx="50" cy="50" r="42" fill="none"
                    :stroke="s.color" stroke-width="10"
                    :stroke-dasharray="s.dash" :stroke-dashoffset="s.offset"
                    transform="rotate(-90 50 50)"
                  />
                </svg>
                <div class="donut-center">
                  <strong>{{ certTotal }}</strong>
                  <span>位交付方</span>
                </div>
              </div>
              <div class="donut-legend">
                <span v-for="s in certRing" :key="s.label">
                  <i :style="{ background: s.color }"></i>{{ s.label }} <b>{{ s.count }}</b>
                </span>
              </div>
            </div>

            <div class="chart-panel">
              <div class="chart-panel-head">
                <span class="chart-title">预算分层</span>
                <span class="chart-note">按需求预算中值</span>
              </div>
              <div class="bar-chart">
                <div class="bar-col" v-for="row in budgetBars" :key="row.label">
                  <span class="bar-num">{{ row.count }}</span>
                  <div class="bar-track"><i :style="{ height: row.pct + '%' }"></i></div>
                  <span class="bar-label">{{ row.label }}</span>
                </div>
              </div>
            </div>

            <div class="chart-panel">
              <div class="chart-panel-head">
                <span class="chart-title">地域分布</span>
                <span class="chart-note">交付方 TOP 5</span>
              </div>
              <div class="hbar-chart">
                <div class="hbar-row" v-for="row in cityRows" :key="row.label">
                  <span class="hbar-label">{{ row.label }}</span>
                  <span class="hbar-track"><i :style="{ width: row.pct + '%' }"></i></span>
                  <span class="hbar-num">{{ row.count }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 业务流程：一条交付轨道 -->
    <section class="section">
      <div class="container process-layout">
        <div class="process-intro" v-reveal>
          <h2>需求如何走到交付</h2>
          <p>提交、梳理、匹配、确认、交付、验收，六个环节依次推进。</p>
        </div>
        <div class="process-rail">
          <div class="process-step" v-for="(step, i) in process" :key="step.id" v-reveal="i * 70">
            <span class="step-index">{{ String(step.step_no).padStart(2, '0') }}</span>
            <div>
              <h3 class="step-title">{{ step.title }}</h3>
              <p class="step-desc">{{ step.description }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 案例：横向无缝滚动的交付记录 -->
    <section class="section section-alt">
      <div class="container">
        <div class="section-head">
          <h2>已交付的项目案例</h2>
          <p>验收完成的订单自动沉淀成案例。</p>
        </div>

        <div
          v-if="cases.length"
          class="case-carousel"
        >
          <div class="case-carousel-track" :style="trackStyle">
            <!-- 两组相同内容首尾相接，实现无缝循环 -->
            <div class="case-carousel-group" v-for="g in 2" :key="g">
              <article class="case-tile" v-for="c in cases" :key="`${g}-${c.id}`">
                <div class="case-tile-top">
                  <span class="case-category">{{ c.category || '项目交付' }}</span>
                  <span class="case-tile-no">{{ c.id }}</span>
                </div>
                <h3>{{ c.title }}</h3>
                <p class="case-tile-company">{{ c.company }}</p>
                <p class="case-tile-summary">{{ c.summary }}</p>
                <div class="case-tile-foot">
                  <div class="case-tags">
                    <el-tag v-for="tag in c.tags" :key="tag" effect="plain" size="small">{{ tag }}</el-tag>
                  </div>
                  <strong>{{ c.result }}</strong>
                </div>
              </article>
            </div>
          </div>
        </div>
        <el-empty v-else description="还没有已交付案例，订单验收后会自动出现在这里" />
      </div>
    </section>

    <!-- 底部行动区 -->
    <section class="cta-band">
      <div class="container">
        <div class="cta-inner">
          <div>
            <h2>把项目需求交给开发者</h2>
            <p>提交后可在「我的需求」查看跟进状态与运营备注。</p>
          </div>
          <el-button type="primary" size="large" @click="goWithRole('/demand', 'demander', '发布需求请使用需求方账号登录')">
            发布需求
          </el-button>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import http from '../api/http'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()

const loading = ref(true)
const stats = ref({})
const process = ref([])
const cases = ref([])
const richness = ref(null)

// 丰富度左侧六个计数
const richnessCounts = computed(() => {
  const r = richness.value
  if (!r) return []
  return [
    { label: '业务需求方', value: r.enterprises, unit: '家' },
    { label: '入驻交付方', value: r.providers, unit: '位' },
    { label: '业务条线覆盖', value: r.lines, unit: '条' },
    { label: '能力标签覆盖', value: r.tags, unit: '个' },
    { label: '行业场景覆盖', value: r.industries, unit: '类' },
    { label: '代表案例', value: r.case_count, unit: '例' },
  ]
})

// 丰富度三组结构分布 → 三种图表各自的数据
function toRows(list) {
  const max = Math.max(...list.map((x) => x.count), 1)
  return list.map((x) => ({ ...x, pct: Math.round((x.count / max) * 100) }))
}
const budgetBars = computed(() => toRows(richness.value?.budget_dist || []))
const cityRows = computed(() => toRows(richness.value?.city_dist || []))

// 认证等级环形图：按占比切分圆周，三段用靛蓝色阶（深→中→浅）
const RING_COLORS = ['#1e4e6b', '#4d7c99', '#9fbccf']
const CIRC = 2 * Math.PI * 42 // 半径 42 的圆周长
const certTotal = computed(() =>
  (richness.value?.cert_dist || []).reduce((s, x) => s + x.count, 0)
)
const certRing = computed(() => {
  const rows = richness.value?.cert_dist || []
  const total = certTotal.value || 1
  let acc = 0
  return rows.map((x, i) => {
    const frac = x.count / total
    const seg = {
      ...x,
      color: RING_COLORS[i % RING_COLORS.length],
      dash: `${(frac * CIRC).toFixed(2)} ${(CIRC - frac * CIRC).toFixed(2)}`,
      offset: `${(-acc * CIRC).toFixed(2)}`,
    }
    acc += frac
    return seg
  })
})

// 案例滚动：持续横向滚动，速度随案例数量变化，条数越多走得越慢
const trackStyle = computed(() => ({
  '--scroll-duration': `${Math.max(18, cases.value.length * 7)}s`,
}))

// 数字滚动：每个统计项独立从 0 平滑增长到目标值
function useCountUp(getTarget, decimals = 0) {
  const display = ref(0)
  let rafId = null
  watch(getTarget, (target) => {
    cancelAnimationFrame(rafId)
    const start = performance.now()
    const duration = 1100
    const from = display.value
    const tick = (now) => {
      const p = Math.min((now - start) / duration, 1)
      const eased = 1 - Math.pow(1 - p, 3) // easeOutCubic
      const val = from + (Number(target) - from) * eased
      display.value = decimals ? Number(val.toFixed(decimals)) : Math.round(val)
      if (p < 1) rafId = requestAnimationFrame(tick)
    }
    rafId = requestAnimationFrame(tick)
  })
  return display
}

// 首页总体数字：全部来自后端 /api/public/home 的统计结果
const statCards = computed(() => {
  const s = stats.value
  const amount = Number(s.completed_amount || 0)
  const isWan = amount >= 10000
  return [
    { label: '开发者', target: s.developers ?? 0, unit: '位', decimals: 0 },
    { label: '社群', target: s.communities ?? 0, unit: '个', decimals: 0 },
    { label: '订单', target: s.total_orders ?? 0, unit: '单', decimals: 0 },
    { label: '服务企业', target: s.enterprises ?? 0, unit: '家', decimals: 0 },
    {
      label: '交付金额',
      target: isWan ? Number((amount / 10000).toFixed(1)) : amount,
      unit: isWan ? '万元' : '元',
      decimals: isWan ? 1 : 0,
    },
  ]
})

// 为 5 个统计项各建一个滚动数字（顺序与 statCards 一致，getter 动态读最新目标值）
const countUps = [0, 1, 2, 3, 4].map((i) =>
  useCountUp(() => statCards.value[i].target, statCards.value[i].decimals)
)
function formatStat(i) {
  return countUps[i]?.value ?? 0
}

// 工单动态轮播：用真实交付案例，最多取 6 单，不另编一套示例
const previewCases = computed(() => cases.value.slice(0, 6))
const activeCase = ref(0)
const preview = computed(() => previewCases.value[activeCase.value] || {
  title: '等待案例数据', company: '—', category: '—', result: '—', id: 0,
})
const workOrderNo = computed(() => {
  // 案例 id 可能是数字（后台案例）或 order-N（订单沉淀案例），统一取末尾数字
  const m = String(preview.value.id ?? '').match(/(\d+)$/)
  const n = m ? Number(m[1]) : 0
  return `WO-2026-${String(n).padStart(4, '0')}`
})

// 自动轮播：尊重系统「减少动态效果」偏好；组件卸载时清理定时器
let caseTimer = null
function startCaseTimer() {
  stopCaseTimer()
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  if (previewCases.value.length < 2) return
  caseTimer = setInterval(() => {
    activeCase.value = (activeCase.value + 1) % previewCases.value.length
  }, 4200)
}
function stopCaseTimer() {
  if (caseTimer) { clearInterval(caseTimer); caseTimer = null }
}
function setCase(i) {
  activeCase.value = i
  startCaseTimer() // 手动切换后重置计时，避免刚点完就跳走
}
// 案例数据到达后启动轮播
watch(cases, () => { if (cases.value.length) startCaseTimer() })
onUnmounted(stopCaseTimer)

// 首页按钮：如果当前不是对应角色，引导去登录页用对应角色账号登录
function goWithRole(path, role, tip) {
  if (auth.role === role) {
    router.push(path)
    return
  }
  if (auth.isLoggedIn) {
    ElMessage.info(tip)
  }
  router.push({ path: '/login', query: { redirect: path } })
}

onMounted(async () => {
  try {
    const { data } = await http.get('/public/home')
    stats.value = data.stats
    process.value = data.process
    cases.value = data.cases
    richness.value = data.richness || null
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
})
</script>
