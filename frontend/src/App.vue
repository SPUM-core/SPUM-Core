<template>
  <div class="app-shell">
    <LayoutShell>
      <router-view v-slot="{ Component }">
        <component :is="Component" />
      </router-view>
    </LayoutShell>
    <ComplianceBar />
  </div>
</template>

<script setup>
import LayoutShell from './components/LayoutShell.vue'
import ComplianceBar from './components/ComplianceBar.vue'
</script>

<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body, #app { height: 100%; }
body { font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif; background: #f5f6f8; color: #2b2f36; }
</style>
