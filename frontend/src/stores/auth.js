import { defineStore } from 'pinia'
import http from '../api/http'

// 登录状态管理（Pinia store）
// 把 token 和用户信息同时存进 localStorage，刷新页面也不会掉登录
export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('park_token') || '',
    user: JSON.parse(localStorage.getItem('park_user') || 'null'),
  }),
  getters: {
    isLoggedIn: (state) => !!state.token,
    role: (state) => state.user?.role || '',
  },
  actions: {
    async login(username, password) {
      // 接口返回 { token, user }
      const { data } = await http.post('/auth/login', { username, password })
      this.token = data.token
      this.user = data.user
      localStorage.setItem('park_token', data.token)
      localStorage.setItem('park_user', JSON.stringify(data.user))
      return data.user
    },
    async register(payload) {
      // 注册接口返回结构与登录一致：{ token, user }，注册成功即视为登录
      const { data } = await http.post('/auth/register', payload)
      this.token = data.token
      this.user = data.user
      localStorage.setItem('park_token', data.token)
      localStorage.setItem('park_user', JSON.stringify(data.user))
      return data.user
    },
    logout() {
      this.token = ''
      this.user = null
      localStorage.removeItem('park_token')
      localStorage.removeItem('park_user')
    },
  },
})
