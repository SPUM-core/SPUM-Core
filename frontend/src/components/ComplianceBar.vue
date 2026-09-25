<template>
  <div class="compliance-bar" role="note">
    <span class="compliance-bar__dot" aria-hidden="true"></span>
    {{ text }}
  </div>
</template>

<script setup>
import { COMPLIANCE_BAR_TEXT } from '../constants/compliance'
const text = COMPLIANCE_BAR_TEXT
</script>

<style scoped>
.compliance-bar {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 100;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 8px 16px;
  background: #fdf3e3;
  color: #7a5b2e;
  font-size: 12px;
  border-top: 1px solid #ecd9b8;
}
.compliance-bar__dot { width: 6px; height: 6px; border-radius: 50%; background: #d9a441; }
</style>
