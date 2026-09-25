<template>
  <section class="page">
    <h1>提醒通知</h1>
    <p class="page__desc">时辰提醒、药茶提醒、趋势观察提示列表</p>

    <div v-if="items.length" class="list">
      <article v-for="n in items" :key="n.id" class="item">
        <h3>{{ n.title }}</h3>
        <p class="meta">{{ n.scheduled_at }} · {{ n.type }}</p>
        <p>{{ n.body }}</p>
      </article>
    </div>
    <p v-else class="placeholder">暂无提醒（后端可达后从 /api/users/{id}/notifications 拉取）</p>
  </section>
</template>

<script setup>
import { ref } from 'vue'

const items = ref([])
</script>

<style scoped>
.list { display: grid; gap: 12px; margin-top: 16px; }
.item { background: #fff; border: 1px solid #e4e8ee; border-radius: 8px; padding: 14px; }
.meta { font-size: 12px; color: #8a94a0; margin: 4px 0 6px; }
.placeholder { margin-top: 16px; color: #98a2b3; }
</style>
