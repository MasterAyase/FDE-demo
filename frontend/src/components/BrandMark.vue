<template>
  <!-- 一个工单形状的扁平标记：方框 + 两行文字 + 一个状态章 -->
  <span class="brand-mark" :class="{ 'brand-mark--lg': large, 'brand-mark--light': light }" aria-hidden="true">
    <svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.5">
      <rect x="4.75" y="4.75" width="22.5" height="22.5" rx="3" />
      <path d="M10 12h12M10 16.5h8" stroke-linecap="square" />
      <rect x="10" y="20.5" width="4" height="4" fill="currentColor" stroke="none" />
    </svg>
  </span>
</template>

<script setup>
defineProps({
  large: { type: Boolean, default: false },
  light: { type: Boolean, default: false },
})
</script>
