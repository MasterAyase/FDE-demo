import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import 'element-plus/dist/index.css'
// 中文正文用真正为汉字设计的字体，并加载真实字重，避免浏览器临时回退
import '@fontsource/noto-sans-sc/chinese-simplified-400.css'
import '@fontsource/noto-sans-sc/chinese-simplified-500.css'
import '@fontsource/noto-sans-sc/chinese-simplified-600.css'
import '@fontsource/noto-sans-sc/latin-400.css'
import '@fontsource/noto-sans-sc/latin-500.css'
import '@fontsource/noto-sans-sc/latin-600.css'
// 文档级标题用宋体：中文标题的权威感来自真实字重，不依赖访客系统字体
import '@fontsource/noto-serif-sc/chinese-simplified-700.css'
import '@fontsource/noto-serif-sc/latin-700.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

import App from './App.vue'
import router from './router'
import './styles/main.css'

const app = createApp(App)

// 全局注册 Element Plus 图标组件（模板里可直接写 <el-icon><Refresh /></el-icon>）
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

// 全局入场动画指令：元素滚动进入视口时淡入上移，只触发一次。
// 用法：在任意元素上加 v-reveal，可用 v-reveal="100" 指定延迟毫秒数。
app.directive('reveal', {
  mounted(el, binding) {
    const delay = Number(binding.value) || 0
    el.style.transitionDelay = `${delay}ms`
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            el.classList.add('is-revealed')
            observer.unobserve(el)
          }
        })
      },
      { threshold: 0.12 }
    )
    observer.observe(el)
    el._revealObserver = observer
  },
  unmounted(el) {
    el._revealObserver?.disconnect()
  },
})

app.use(createPinia())
app.use(router)
app.use(ElementPlus, { locale: zhCn })
app.mount('#app')
