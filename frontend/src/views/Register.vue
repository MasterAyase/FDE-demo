<template>
  <div class="login-page">
    <div class="login-left">
      <div class="login-brand">
        <BrandMark large light />
        <span>{{ BRAND_NAME }} · {{ BRAND_TAGLINE }}</span>
      </div>
      <h1>加入平台<br />开始协作</h1>
      <p class="login-sub">选择你的身份，注册后即可发布需求或承接订单。</p>
      <ul class="login-points">
        <li>发布需求：提交项目，跟进交付进度并验收</li>
        <li>承接订单：浏览订单大厅，接单并交付</li>
        <li>注册后立即登录，无需二次操作</li>
      </ul>
      <router-link to="/" class="back-home-link">返回首页</router-link>
    </div>

    <div class="login-right">
      <div class="login-card register-card">
        <h2>创建账号</h2>
        <p class="login-card-sub">先选择你要使用的身份</p>

        <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
          <!-- 角色二选一：注册的核心决策，用卡片而非下拉 -->
          <el-form-item prop="role" class="role-pick-item">
            <div class="role-pick">
              <button
                type="button"
                class="role-option"
                :class="{ selected: form.role === 'demander' }"
                @click="form.role = 'demander'"
              >
                <span class="role-option-mark">01</span>
                <strong>我要发布需求</strong>
                <small>提交项目，跟进交付</small>
              </button>
              <button
                type="button"
                class="role-option"
                :class="{ selected: form.role === 'provider' }"
                @click="form.role = 'provider'"
              >
                <span class="role-option-mark">02</span>
                <strong>我要接单</strong>
                <small>承接订单，完成交付</small>
              </button>
            </div>
          </el-form-item>

          <el-form-item label="用户名" prop="username">
            <el-input v-model="form.username" size="large" placeholder="3-50 个字符" />
          </el-form-item>

          <div class="form-row">
            <el-form-item label="密码" prop="password">
              <el-input
                v-model="form.password"
                size="large"
                type="password"
                show-password
                placeholder="至少 6 位"
              />
            </el-form-item>
            <el-form-item label="确认密码" prop="confirm">
              <el-input
                v-model="form.confirm"
                size="large"
                type="password"
                show-password
                placeholder="再输入一次"
              />
            </el-form-item>
          </div>

          <el-form-item label="姓名" prop="name">
            <el-input v-model="form.name" size="large" placeholder="怎么称呼你" />
          </el-form-item>

          <div class="form-row">
            <el-form-item label="公司 / 团队（选填）">
              <el-input v-model="form.company" size="large" placeholder="选填" />
            </el-form-item>
            <el-form-item label="联系电话（选填）">
              <el-input v-model="form.phone" size="large" placeholder="选填" />
            </el-form-item>
          </div>

          <el-button type="primary" size="large" class="login-submit" :loading="loading" @click="submit">
            注册并登录
          </el-button>
        </el-form>

        <div class="register-foot">
          已有账号？<router-link to="/login">返回登录</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import BrandMark from '../components/BrandMark.vue'
import { BRAND_NAME, BRAND_TAGLINE } from '../config'
import { useAuthStore } from '../stores/auth'
import { ROLE_HOME } from '../utils/labels'

const router = useRouter()
const auth = useAuthStore()

const formRef = ref()
const loading = ref(false)

const form = reactive({
  role: 'demander', // 默认选中「我要发布需求」
  username: '',
  password: '',
  confirm: '',
  name: '',
  company: '',
  phone: '',
})

// 确认密码要和密码一致：用 validator 自定义校验规则
const validateConfirm = (rule, value, callback) => {
  if (value !== form.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  role: [{ required: true, message: '请选择身份', trigger: 'change' }],
  username: [
    { required: true, message: '请填写用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度 3-50 个字符', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请填写密码', trigger: 'blur' },
    { min: 6, message: '密码至少 6 位', trigger: 'blur' },
  ],
  confirm: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    { validator: validateConfirm, trigger: 'blur' },
  ],
  name: [{ required: true, message: '请填写姓名', trigger: 'blur' }],
}

async function submit() {
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    const user = await auth.register({
      role: form.role,
      username: form.username.trim(),
      password: form.password,
      name: form.name.trim(),
      company: form.company.trim(),
      phone: form.phone.trim(),
    })
    ElMessage.success('注册成功，已为你自动登录')
    router.replace(ROLE_HOME[user.role] || '/')
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}
</script>
