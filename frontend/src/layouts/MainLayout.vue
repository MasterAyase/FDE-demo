<template>
  <div class="app-shell">
    <header class="site-header">
      <div class="container header-inner">
        <router-link to="/" class="brand">
          <BrandMark />
          <span class="brand-text">
            <strong>{{ BRAND_NAME }}<span class="brand-cn">{{ BRAND_CN }}</span></strong>
            <small>{{ BRAND_TAGLINE }}</small>
          </span>
        </router-link>

        <nav class="nav-links">
          <router-link to="/" class="nav-link" :class="{ active: route.path === '/' }">首页</router-link>
          <router-link
            v-if="auth.role === 'demander' || auth.role === 'admin'"
            to="/demand"
            class="nav-link"
            :class="{ active: route.path.startsWith('/demand') }"
          >需求中心</router-link>
          <router-link
            v-if="auth.role === 'provider' || auth.role === 'admin'"
            to="/orders"
            class="nav-link"
            :class="{ active: route.path.startsWith('/orders') }"
          >订单大厅</router-link>
          <router-link
            v-if="auth.role === 'admin'"
            to="/admin"
            class="nav-link"
            :class="{ active: route.path.startsWith('/admin') }"
          >运营后台</router-link>
        </nav>

        <div class="header-right">
          <template v-if="auth.isLoggedIn">
            <span class="user-chip">
              <em>{{ roleLabel }}</em>
              <b>{{ auth.user?.name }}</b>
            </span>
            <el-button text @click="handleLogout">退出</el-button>
          </template>
          <el-button v-else type="primary" @click="router.push('/login')">登录</el-button>
        </div>
      </div>
    </header>

    <main class="site-main">
      <router-view />
    </main>

    <footer class="site-footer">
      <div class="container footer-inner">
        <span>{{ COMPANY_NAME }}</span>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import BrandMark from '../components/BrandMark.vue'
import { BRAND_NAME, BRAND_CN, COMPANY_NAME } from '../config'
import { useAuthStore } from '../stores/auth'
import { ROLE_LABEL } from '../utils/labels'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const roleLabel = computed(() => ROLE_LABEL[auth.role] || '访客')

function handleLogout() {
  auth.logout()
  ElMessage.success('已退出登录')
  router.push('/')
}
</script>
