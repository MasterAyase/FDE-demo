import axios from 'axios'

// 统一的请求实例：所有接口都以 /api 开头
const http = axios.create({
  baseURL: '/api',
  timeout: 15000,
})

// 请求拦截器：每次请求自动带上登录令牌
http.interceptors.request.use((config) => {
  const token = localStorage.getItem('park_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 响应拦截器：统一把后端的错误 detail 转成 Error.message
http.interceptors.response.use(
  (res) => res,
  (err) => {
    const status = err.response?.status
    const detail = err.response?.data?.detail

    // 未登录 / 登录过期：清掉本地登录态并回到登录页
    if (status === 401) {
      localStorage.removeItem('park_token')
      localStorage.removeItem('park_user')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }

    let message = '请求失败，请稍后重试'
    if (typeof detail === 'string') {
      message = detail
    } else if (Array.isArray(detail) && detail[0]?.msg) {
      message = `参数有误：${detail[0].msg}`
    } else if (err.message === 'Network Error') {
      message = '无法连接后端服务，请确认后端已启动（http://127.0.0.1:8000）'
    }
    return Promise.reject(new Error(message))
  }
)

export default http
