<template>
  <section class="page">
    <h1>问诊录入</h1>
    <p class="page__desc">结构化问诊表单 → 生成观测向量（wuxing_obs_vectors · source_flags.questionnaire）</p>

    <form class="form" @submit.prevent="submit">
      <label v-for="q in questions" :key="q.key" class="field">
        <span>{{ q.label }}</span>
        <select v-model="answers[q.key]">
          <option disabled value="">请选择</option>
          <option v-for="opt in q.options" :key="opt" :value="opt">{{ opt }}</option>
        </select>
      </label>

      <button type="submit" class="btn">提交问诊向量</button>
      <p v-if="result" class="result">{{ result }}</p>
    </form>

    <p class="notice">提示：问诊内容仅用于生成向量漂移趋势观察参考，不构成医疗诊断、诊疗建议。</p>
  </section>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { api } from '../api/client'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()

const questions = [
  { key: 'fatigue', label: '近期精力感受', options: ['充沛', '一般', '易疲乏'] },
  { key: 'dry_mouth', label: '口干情况', options: ['无', '偶尔', '明显'] },
  { key: 'sleep', label: '睡眠情况', options: ['好', '一般', '眠浅/难入睡'] },
  { key: 'bowel', label: '二便情况', options: ['正常', '偏干', '偏稀'] },
  { key: 'mood', label: '情志状态', options: ['平和', '易急躁', '低落'] }
]

const answers = reactive({})
const result = ref('')

const submit = async () => {
  try {
    const payload = {
      user_id: userStore.currentUser?.id || 1,
      source_flags: { questionnaire: true },
      answers
    }
    const res = await api.post('/api/obs/questionnaire', payload)
    result.value = `已提交（${res.status}）：向量将进入后续漂移拟合`
  } catch (e) {
    result.value = `提交失败：${e.message}（后端不可达？）`
  }
}
</script>

<style scoped>
.form { max-width: 480px; display: grid; gap: 14px; margin-top: 16px; }
.field { display: grid; gap: 6px; }
.field select { padding: 8px; border: 1px solid #ccd3dc; border-radius: 6px; background: #fff; }
.btn { padding: 10px 16px; background: #1f2d3d; color: #fff; border: none; border-radius: 6px; cursor: pointer; }
.result { font-size: 13px; color: #2e86de; }
.notice { margin-top: 20px; font-size: 12px; color: #7a5b2e; background: #fdf3e3; padding: 8px; border-radius: 4px; }
</style>
