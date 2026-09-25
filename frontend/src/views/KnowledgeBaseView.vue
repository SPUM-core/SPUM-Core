<template>
  <section class="page">
    <h1>知识库管理</h1>
    <p class="page__desc">药膳 / 药茶 / 导引 / 衣物 / 时辰条目维护（knowledge_base）</p>

    <div class="toolbar">
      <input v-model="keyword" placeholder="搜索知识库条目" class="input" />
      <button type="button" class="btn" @click="load">查询</button>
    </div>

    <table v-if="items.length" class="table">
      <thead><tr><th>ID</th><th>分类</th><th>标题</th><th>合规状态</th></tr></thead>
      <tbody>
        <tr v-for="it in items" :key="it.id">
          <td>{{ it.id }}</td>
          <td>{{ it.category }}</td>
          <td>{{ it.title }}</td>
          <td>{{ it.compliant ? '已审核' : '待审核' }}</td>
        </tr>
      </tbody>
    </table>
    <p v-else class="placeholder">暂无条目（后端可达后从 /api/knowledge-base/items 拉取）</p>
  </section>
</template>

<script setup>
import { ref } from 'vue'
import { api } from '../api/client'

const keyword = ref('')
const items = ref([])

const load = async () => {
  try {
    const res = await api.get('/api/knowledge-base/items', { params: { q: keyword.value } })
    items.value = res.data?.items || []
  } catch (e) {
    items.value = []
  }
}
</script>

<style scoped>
.toolbar { display: flex; gap: 10px; margin-top: 16px; }
.input { padding: 8px; border: 1px solid #ccd3dc; border-radius: 6px; flex: 1; max-width: 320px; }
.btn { padding: 8px 14px; border: none; border-radius: 6px; background: #1f2d3d; color: #fff; cursor: pointer; }
.table { width: 100%; border-collapse: collapse; margin-top: 16px; font-size: 14px; }
.table th, .table td { border: 1px solid #eef1f5; padding: 8px; text-align: left; }
.placeholder { margin-top: 16px; color: #98a2b3; }
</style>
