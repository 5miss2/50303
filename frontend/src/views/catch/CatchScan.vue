<template>
  <div class="catch-scan">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="card-title">渔获物扫码登记</span>
        </div>
      </template>
      <el-empty description="渔获物扫码登记功能页面">
        <template #image>
          <el-icon :size="60" color="#909399"><Camera /></el-icon>
        </template>
      </el-empty>
    </el-card>
  </div>
</template>

<script setup>
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-title {
  font-weight: bold;
  font-size: 16px;
}
</style>
