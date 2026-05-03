<template>
  <div class="monthly-report">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="card-title">月度报表</span>
        </div>
      </template>
      <el-empty description="月度报表功能页面">
        <template #image>
          <el-icon :size="60" color="#909399"><Document /></el-icon>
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
