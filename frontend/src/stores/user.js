import { defineStore } from 'pinia'
import { api } from '../api/client'

export const useUserStore = defineStore('user', {
  state: () => ({
    currentUser: null,       // { id, name, birth_date, birth_ganzhi, timezone, created_at }
    birthGanzhi: null,       // { year, month, day, hour } 八字干支
    timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
    privacyToken: null
  }),
  getters: {
    isReady: (s) => !!s.currentUser?.id
  },
  actions: {
    async fetchProfile(id) {
      const res = await api.get(`/api/users/${id}`)
      this.currentUser = res.data
      return res.data
    },
    async createUser(payload) {
      const res = await api.post('/api/users', payload)
      this.currentUser = res.data
      return res.data
    },
    setBirthGanzhi(ganzhi) {
      this.birthGanzhi = ganzhi
    },
    async requestPrivacyExport(userId) {
      const res = await api.post(`/api/users/${userId}/privacy/export`)
      this.privacyToken = res.data?.token
      return this.privacyToken
    },
    async removeUser(userId) {
      await api.delete(`/api/users/${userId}`)
      this.currentUser = null
    }
  }
})
