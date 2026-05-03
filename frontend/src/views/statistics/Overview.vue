<template>
  <div class="overview">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="card-title">数据概览</span>
        </div>
      </template>
      <el-empty description="数据概览功能页面">
        <template #image>
          <el-icon :size="60" color="#909399"><DataAnalysis /></el-icon>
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
