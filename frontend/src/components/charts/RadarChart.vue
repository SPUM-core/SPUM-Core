<template>
  <div ref="el" class="radar-chart" :style="{ height }"></div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  vBase: { type: Object, default: null },   // {wood,fire,earth,metal,water}
  vObs: { type: Object, default: null },
  height: { type: String, default: '320px' }
})

const el = ref(null)
let chart = null

const render = () => {
  if (!chart) return
  const dims = ['wood', 'fire', 'earth', 'metal', 'water']
  const labels = { wood: '木', fire: '火', earth: '土', metal: '金', water: '水' }
  const base = dims.map((k) => props.vBase?.[k] ?? 0)
  const obs = dims.map((k) => props.vObs?.[k] ?? null)
  chart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    radar: {
      indicator: dims.map((k) => ({ name: labels[k], max: 100 })),
      radius: '62%'
    },
    series: [{
      type: 'radar',
      data: [
        { value: base, name: '先天基底', areaStyle: { opacity: 0.15 } },
        { value: obs, name: '当前观测', areaStyle: { opacity: 0.25 } }
      ]
    }]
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

watch(() => [props.vBase, props.vObs], render, { deep: true })
</script>
