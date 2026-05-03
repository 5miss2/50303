<template>
  <div class="alert-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="card-title">预警列表</span>
        </div>
      </template>
      <el-empty description="预警列表功能页面">
        <template #image>
          <el-icon :size="60" color="#909399"><Warning /></el-icon>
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
