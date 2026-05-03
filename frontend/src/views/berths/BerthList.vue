<template>
  <div class="berth-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="card-title">泊位管理</span>
        </div>
      </template>
      <el-empty description="泊位管理功能页面">
        <template #image>
          <el-icon :size="60" color="#909399"><Location /></el-icon>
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
