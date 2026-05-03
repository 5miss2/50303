<template>
  <div class="catch-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="card-title">渔获物登记列表</span>
        </div>
      </template>
      <el-empty description="渔获物登记列表功能页面">
        <template #image>
          <el-icon :size="60" color="#909399"><Goods /></el-icon>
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
