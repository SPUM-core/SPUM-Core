<template>
  <section class="page">
    <h1>用户管理</h1>
    <p class="page__desc">用户档案、生辰干支录入、隐私一键导出/删除（users 表）</p>

    <form class="form" @submit.prevent="save">
      <label class="field"><span>姓名/昵称</span><input v-model="form.name" class="input" required /></label>
      <label class="field"><span>出生日期</span><input v-model="form.birth_date" type="date" class="input" /></label>
      <label class="field"><span>出生时辰（干支）</span><input v-model="form.birth_ganzhi" class="input" placeholder="如 甲子 丙寅 …" /></label>
      <label class="field"><span>时区</span><input v-model="form.timezone" class="input" /></label>
      <button type="submit" class="btn">保存 / 创建用户</button>
    </form>

    <div v-if="userStore.currentUser" class="actions">
      <button type="button" class="btn btn--ghost" @click="exportData">一键导出（令牌）</button>
      <button type="button" class="btn btn--danger" @click="removeUser">一键删除当前用户</button>
      <p v-if="token" class="result">导出令牌：{{ token }}</p>
    </div>
    <p class="notice">提示：一键删除将清除该用户全部向量与原始采集数据；导出需持有隐私令牌，仅供用户本人归档。</p>
  </section>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const form = reactive({
  name: '',
  birth_date: '',
  birth_ganzhi: '',
  timezone: Intl.DateTimeFormat().resolvedOptions().timeZone
})
const token = ref('')

const save = async () => {
  await userStore.createUser({ ...form })
  form.name = ''
  form.birth_date = ''
  form.birth_ganzhi = ''
}

const exportData = async () => {
  token.value = await userStore.requestPrivacyExport(userStore.currentUser.id)
}

const removeUser = async () => {
  if (!window.confirm('确认一键删除该用户及其全部数据？此操作不可恢复。')) return
  await userStore.removeUser(userStore.currentUser.id)
}
</script>

<style scoped>
.form { max-width: 480px; display: grid; gap: 14px; margin-top: 16px; }
.field { display: grid; gap: 6px; }
.input { padding: 8px; border: 1px solid #ccd3dc; border-radius: 6px; background: #fff; }
.btn { padding: 10px 16px; border: none; border-radius: 6px; background: #1f2d3d; color: #fff; cursor: pointer; }
.btn--ghost { background: #fff; color: #1f2d3d; border: 1px solid #ccd3dc; }
.btn--danger { background: #fff; color: #c0392b; border: 1px solid #e0b4ad; }
.actions { display: flex; gap: 10px; margin-top: 20px; align-items: center; flex-wrap: wrap; }
.result { font-size: 13px; color: #2e86de; }
.notice { margin-top: 16px; font-size: 12px; color: #7a5b2e; background: #fdf3e3; padding: 8px; border-radius: 4px; }
</style>
