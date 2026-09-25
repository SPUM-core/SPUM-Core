<template>
  <section class="page">
    <h1>舌象 / 声纹采集上传</h1>
    <p class="page__desc">前端仅做采集与压缩上传，不做识别；时间戳对齐后走 /api/obs/multimodal</p>

    <div class="grid">
      <div class="card">
        <h2>舌象采集</h2>
        <input type="file" accept="image/*" capture="environment" @change="onTongueFile" />
        <p v-if="tongueName" class="file-line">已选：{{ tongueName }}（压缩后上传）</p>
      </div>

      <div class="card">
        <h2>声纹采集</h2>
        <button type="button" class="btn" @click="toggleRecord">{{ recording ? '停止录制' : '开始录制' }}</button>
        <p v-if="voiceName" class="file-line">已录：{{ voiceName }}</p>
      </div>
    </div>

    <button type="button" class="btn btn--primary" :disabled="!hasAny" @click="upload">上传本次采集</button>
    <p v-if="result" class="result">{{ result }}</p>
    <p class="notice">提示：原始采集数据仅作推演观察参考，不构成医疗诊断、诊疗建议。</p>
  </section>
</template>

<script setup>
import { computed, ref } from 'vue'
import { api } from '../api/client'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const tongueName = ref('')
const voiceName = ref('')
const recording = ref(false)
const result = ref('')

const hasAny = computed(() => !!(tongueName.value || voiceName.value))

const onTongueFile = (e) => {
  tongueName.value = e.target.files?.[0]?.name || ''
}

const toggleRecord = () => {
  // 占位：正式实现走 MediaRecorder 录制音频
  recording.value = !recording.value
  if (!recording.value) voiceName.value = 'voice_demo.webm'
}

const upload = async () => {
  try {
    const res = await api.post('/api/obs/multimodal', {
      user_id: userStore.currentUser?.id || 1,
      source_flags: { tongue: !!tongueName.value, voice: !!voiceName.value },
      files: { tongue: tongueName.value || null, voice: voiceName.value || null }
    })
    result.value = `上传完成（${res.status}）`
  } catch (e) {
    result.value = `上传失败：${e.message}（后端不可达？）`
  }
}
</script>

<style scoped>
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 16px; }
.card { background: #fff; border: 1px solid #e4e8ee; border-radius: 8px; padding: 16px; }
.file-line { margin-top: 10px; font-size: 13px; color: #5a6472; }
.btn { padding: 10px 16px; border-radius: 6px; border: 1px solid #ccd3dc; background: #fff; cursor: pointer; margin-top: 10px; }
.btn--primary { background: #1f2d3d; color: #fff; border: none; margin-top: 20px; }
.btn--primary:disabled { opacity: 0.5; cursor: not-allowed; }
.result { margin-top: 12px; font-size: 13px; color: #2e86de; }
.notice { margin-top: 16px; font-size: 12px; color: #7a5b2e; background: #fdf3e3; padding: 8px; border-radius: 4px; }
</style>
