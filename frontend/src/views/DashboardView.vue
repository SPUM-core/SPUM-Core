<template>
  <section class="page">
    <h1>向量可视化（三区布局）</h1>
    <p class="page__desc">五形雷达图 · 漂移矢量图 · 时序趋势曲线 —— 对应《03_前端拓扑可视化页面设计》</p>

    <div class="dashboard-grid">
      <div class="card">
        <h2>先天基底 vs 当前观测（雷达）</h2>
        <RadarChart v-if="vBase || latestObs" :v-base="vBase" :v-obs="latestObs" />
        <p v-else class="placeholder">暂无向量数据（后端 /health 不可达时进入演示模式）</p>
      </div>

      <div class="card">
        <h2>ΔV 漂移时序（趋势观察）</h2>
        <DriftChart :series="driftSeries" />
        <p class="trend-line">趋势状态：{{ vectorStore.trendStateLabel }}</p>
      </div>

      <div class="card card--wide">
        <h2>漂移矢量一览</h2>
        <table class="table">
          <thead><tr><th>维度</th><th>先天基底</th><th>最新观测</th><th>ΔV</th></tr></thead>
          <tbody>
            <tr v-for="row in deltaTable" :key="row.k">
              <td>{{ row.label }}</td>
              <td>{{ fmt(row.base) }}</td>
              <td>{{ fmt(row.obs) }}</td>
              <td :class="{ delta: true, up: row.delta > 0, down: row.delta < 0 }">{{ fmt(row.delta) }}</td>
            </tr>
          </tbody>
        </table>
        <p class="notice">{{ noticeText }}</p>
      </div>
    </div>

    <p class="health-line" v-if="health">
      后端状态：{{ health.ok ? '可达' : `不可达（${health.error}）→ 降级演示模式` }}
    </p>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useVectorStore } from '../stores/vector'
import { useUserStore } from '../stores/user'
import { healthCheck } from '../api/client'
import { TREND_NOTICE_TEMPLATE } from '../constants/compliance'
import RadarChart from '../components/charts/RadarChart.vue'
import DriftChart from '../components/charts/DriftChart.vue'

const vectorStore = useVectorStore()
const userStore = useUserStore()

const health = ref(null)

const latestObs = computed(() => vectorStore.latestObs)
const vBase = computed(() => vectorStore.vBase)
const driftSeries = computed(() => vectorStore.driftSeries)

const deltaTable = computed(() => {
  const labels = { wood: '木', fire: '火', earth: '土', metal: '金', water: '水' }
  const delta = vectorStore.deltaV || {}
  return ['wood', 'fire', 'earth', 'metal', 'water'].map((k) => ({
    k,
    label: labels[k],
    base: vBase.value?.[k],
    obs: latestObs.value?.values?.[k],
    delta: delta[k]
  }))
})

const noticeText = computed(() =>
  TREND_NOTICE_TEMPLATE.replace('{{subject}}', '体质').replace('{{state}}', vectorStore.trendStateLabel)
)

const fmt = (v) => (v == null ? '—' : Number(v).toFixed(1))

onMounted(async () => {
  health.value = await healthCheck()
  // 后端可达时拉取示例用户向量（正式接 login/选人后按 currentUser 拉取）
  const demoUserId = userStore.currentUser?.id || 1
  if (health.value.ok) {
    try {
      await vectorStore.fetchVectors(demoUserId)
      await vectorStore.fetchDrift(demoUserId)
    } catch (e) {
      // 降级：保持占位
    }
  }
})
</script>

<style scoped>
.dashboard-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 16px; }
.card--wide { grid-column: 1 / -1; }
.card { background: #fff; border: 1px solid #e4e8ee; border-radius: 8px; padding: 16px; }
.placeholder { color: #98a2b3; }
.trend-line { margin-top: 8px; font-size: 13px; color: #5a6472; }
.health-line { margin-top: 16px; font-size: 12px; color: #8a94a0; }
.notice { margin-top: 8px; font-size: 12px; color: #7a5b2e; background: #fdf3e3; padding: 8px; border-radius: 4px; }
.table { width: 100%; border-collapse: collapse; font-size: 14px; }
.table th, .table td { border: 1px solid #eef1f5; padding: 8px; text-align: left; }
.delta.up { color: #c0392b; }
.delta.down { color: #2e86de; }
</style>
