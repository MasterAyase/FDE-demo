import { createRouter, createWebHistory } from 'vue-router'
import { ROLE_HOME } from '../utils/labels'

import MainLayout from '../layouts/MainLayout.vue'
import Home from '../views/Home.vue'
import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import DemandSubmit from '../views/DemandSubmit.vue'
import OrderHall from '../views/OrderHall.vue'
import AdminDashboard from '../views/AdminDashboard.vue'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: Login,
  },
  {
    path: '/register',
    name: 'register',
    component: Register,
  },
  {
    path: '/',
    component: MainLayout,
    children: [
      {
        path: '',
        name: 'home',
        component: Home,
      },
      {
        path: 'demand',
        name: 'demand',
        component: DemandSubmit,
        meta: { requiresAuth: true, roles: ['demander'] },
      },
      {
        path: 'orders',
        name: 'orders',
        component: OrderHall,
        meta: { requiresAuth: true, roles: ['provider'] },
      },
      {
        path: 'admin',
        name: 'admin',
        component: AdminDashboard,
        meta: { requiresAuth: true, roles: ['admin'] },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

// 全局前置守卫：未登录跳登录页；角色不匹配回到自己的首页
router.beforeEach((to) => {
  const token = localStorage.getItem('park_token')
  const user = JSON.parse(localStorage.getItem('park_user') || 'null')

  if (to.meta.requiresAuth) {
    if (!token || !user) {
      return { name: 'login', query: { redirect: to.fullPath } }
    }
    // 系统管理员（admin）放行所有页面；其余角色按白名单判断
    if (to.meta.roles && user.role !== 'admin' && !to.meta.roles.includes(user.role)) {
      return { path: ROLE_HOME[user.role] || '/' }
    }
  }

  // 已登录时访问登录页/注册页，直接回到自己的首页
  if ((to.name === 'login' || to.name === 'register') && token && user) {
    return { path: ROLE_HOME[user.role] || '/' }
  }

  return true
})

export default router
