<template>
  <div class="layout">
    <header class="layout__header">
      <span class="layout__logo">青囊生活管家 · SPUM 引擎</span>
      <nav class="layout__nav">
        <RouterLink v-for="item in navs" :key="item.path" :to="item.path">{{ item.title }}</RouterLink>
      </nav>
    </header>
    <main class="layout__main">
      <slot />
    </main>
    <footer class="layout__footer">Phase 0 · Web 端主入口（H5 响应式适配预留）</footer>
  </div>
</template>

<script setup>
import { RouterLink } from 'vue-router'

const navs = [
  { path: '/', title: '向量可视化' },
  { path: '/questionnaire', title: '问诊录入' },
  { path: '/collect', title: '采集上传' },
  { path: '/report', title: '报告查看' },
  { path: '/knowledge-base', title: '知识库' },
  { path: '/users', title: '用户管理' },
  { path: '/notifications', title: '提醒通知' }
]
</script>

<style scoped>
.layout { display: flex; flex-direction: column; min-height: 100vh; }
.layout__header { display: flex; align-items: center; gap: 24px; padding: 0 20px; height: 56px; background: #1f2d3d; color: #fff; position: sticky; top: 0; z-index: 10; }
.layout__logo { font-weight: 600; }
.layout__nav { display: flex; gap: 14px; flex-wrap: wrap; }
.layout__nav a { color: #b8c4d0; text-decoration: none; font-size: 14px; }
.layout__nav a.router-link-active { color: #4da3ff; }
.layout__main { flex: 1; padding: 20px; max-width: 1200px; width: 100%; margin: 0 auto; }
.layout__footer { padding: 12px 20px; text-align: center; font-size: 12px; color: #8a94a0; }
</style>
