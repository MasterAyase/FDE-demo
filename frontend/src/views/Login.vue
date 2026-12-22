<template>
  <div class="login-page">
    <div class="login-left">
      <div class="login-brand">
        <BrandMark large light />
        <span>{{ BRAND_NAME }} · {{ BRAND_TAGLINE }}</span>
      </div>
      <h1>企业需求在这里<br />找到开发者</h1>
      <p class="login-sub">提交需求、匹配开发者、跟进订单，全流程在一个地方完成。</p>
      <ul class="login-points">
        <li>需求提交后可在「我的需求」查看跟进状态</li>
        <li>开发者按 OPC / FDE 分类，便于按项目匹配</li>
        <li>订单状态公开透明，进度随时可查</li>
      </ul>
      <router-link to="/" class="back-home-link">返回首页</router-link>
    </div>

    <div class="login-right">
      <div class="login-card">
        <h2>账号登录</h2>
        <p class="login-card-sub">点击右侧任一账号可快速填充</p>

        <el-form label-position="top" @submit.prevent="submit">
          <el-form-item label="用户名">
            <el-input v-model="form.username" size="large" placeholder="用户名" />
          </el-form-item>
          <el-form-item label="密码">
            <el-input
              v-model="form.password"
              size="large"
              type="password"
              show-password
              placeholder="密码"
              @keyup.enter="submit"
            />
          </el-form-item>
          <el-button type="primary" size="large" class="login-submit" :loading="loading" @click="submit">
            登录
          </el-button>
        </el-form>

        <div class="login-register-hint">
          还没有账号？<router-link to="/register">立即注册</router-link>
        </div>

        <div class="demo-accounts">
          <div class="demo-title">常用账号</div>
          <div class="demo-list">
            <button
              v-for="acc in demoAccounts"
              :key="acc.username"
              type="button"
              class="demo-item"
              @click="fill(acc)"
            >
              <span class="demo-role">{{ acc.role }}</span>
              <span class="demo-cred">{{ acc.username }} / {{ acc.password }}</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import BrandMark from '../components/BrandMark.vue'
import { BRAND_NAME, BRAND_TAGLINE } from '../config'
import { useAuthStore } from '../stores/auth'
import { ROLE_HOME } from '../utils/labels'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const form = reactive({ username: '', password: '' })
const loading = ref(false)

const demoAccounts = [
  { role: '门户展示', username: 'park', password: 'park123' },
  { role: '需求方', username: 'demander', password: 'demand123' },
  { role: '接单方', username: 'provider', password: 'provider123' },
  { role: '系统管理员（全部权限）', username: 'admin', password: 'admin123' },
]


function fill(acc) {
  form.username = acc.username
  form.password = acc.password
}

async function submit() {
  if (!form.username.trim() || !form.password) {
    ElMessage.warning('请输入用户名和密码')
    return
  }
  loading.value = true
  try {
    const user = await auth.login(form.username.trim(), form.password)
    ElMessage.success('已登录')
    const home = ROLE_HOME[user.role] || '/'
    const redirect = route.query.redirect
    // 系统管理员可访问全部页面，任意 redirect 都放行；其余角色按各自前缀判断
    const rolePrefix = { demander: '/demand', provider: '/orders' }[user.role]
    const canRedirect = user.role === 'admin'
      ? typeof redirect === 'string' && redirect.startsWith('/')
      : typeof redirect === 'string' && !!rolePrefix && redirect.startsWith(rolePrefix)
    if (redirect && canRedirect) {
      router.replace(redirect)
    } else {
      router.replace(home)
    }
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}
</script>
