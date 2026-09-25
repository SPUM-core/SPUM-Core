import { defineStore } from 'pinia'
import { api } from '../api/client'
import { TREND_STATE_LABELS } from '../constants/compliance'

export const useVectorStore = defineStore('vector', {
  state: () => ({
    vBase: null,          // { wood, fire, earth, metal, water }
    vObsList: [],         // [{ t, values }]
    driftSeries: [],      // [{ t, delta: {wood,fire,earth,metal,water} }]
    trendState: 'stable',
    timeRange: '30d'      // 7d / 30d / 90d / all
  }),
  getters: {
    latestObs: (s) => s.vObsList.length ? s.vObsList[s.vObsList.length - 1] : null,
    deltaV: (s) => {
      if (!s.vBase || !s.latestObs) return null
      const out = {}
      for (const k of ['wood', 'fire', 'earth', 'metal', 'water']) {
        out[k] = (s.latestObs.values?.[k] ?? 0) - (s.vBase[k] ?? 0)
      }
      return out
    },
    trendStateLabel: (s) => TREND_STATE_LABELS[s.trendState] || TREND_STATE_LABELS.stable
  },
  actions: {
    async fetchVectors(userId) {
      const res = await api.get(`/api/users/${userId}/vectors`)
      this.vBase = res.data.v_base
      this.vObsList = res.data.v_obs_list || []
      return res.data
    },
    async fetchDrift(userId, range = this.timeRange) {
      this.timeRange = range
      const res = await api.get(`/api/users/${userId}/drift/series`, { params: { range } })
      this.driftSeries = res.data.series || []
      this.trendState = res.data.trend_state || 'stable'
      return res.data
    },
    setTimePoint(t) {
      // 预留：三区联动时间片
      this.timeRange = t
    }
  }
})
