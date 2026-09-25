<template>
  <div ref="el" class="drift-chart" :style="{ height }"></div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  series: { type: Array, default: () => [] }, // [{t, delta:{wood,fire,earth,metal,water}}]
  height: { type: String, default: '280px' }
})

const el = ref(null)
let chart = null

const render = () => {
  if (!chart) return
  const dims = ['wood', 'fire', 'earth', 'metal', 'water']
  const labels = { wood: '木', fire: '火', earth: '土', metal: '金', water: '水' }
  const times = props.series.map((p) => p.t)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { bottom: 0 },
    grid: { left: 40, right: 16, top: 16, bottom: 48 },
    xAxis: { type: 'category', data: times },
    yAxis: { type: 'value', name: 'ΔV 漂移' },
    series: dims.map((k) => ({
      name: labels[k],
      type: 'line',
      smooth: true,
      data: props.series.map((p) => p.delta?.[k] ?? null)
    }))
  })
}

const onResize = () => chart?.resize()

onMounted(() => {
  chart = echarts.init(el.value)
  render()
  window.addEventListener('resize', onResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', onResize)
  chart?.dispose()
})

watch(() => props.series, render, { deep: true })
</script>
