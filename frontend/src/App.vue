<template>
  <el-container class="app-container">
    <el-aside width="220px" class="sidebar">
      <div class="logo">
        <el-icon :size="30" color="#409EFF"><Ship /></el-icon>
        <span class="logo-text">渔船进出港报备系统</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        class="sidebar-menu"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409EFF"
        router
      >
        <el-menu-item index="/dashboard">
          <el-icon><DataAnalysis /></el-icon>
          <span>仪表盘</span>
        </el-menu-item>
        
        <el-sub-menu index="vessels">
          <template #title>
            <el-icon><Ship /></el-icon>
            <span>渔船管理</span>
          </template>
          <el-menu-item index="/vessels/list">渔船档案</el-menu-item>
          <el-menu-item index="/vessels/add">新增渔船</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="reports">
          <template #title>
            <el-icon><Document /></el-icon>
            <span>进出港报备</span>
          </template>
          <el-menu-item index="/reports/list">报备列表</el-menu-item>
          <el-menu-item index="/reports/add">新增报备</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="crew">
          <template #title>
            <el-icon><User /></el-icon>
            <span>船员管理</span>
          </template>
          <el-menu-item index="/crew/list">船员列表</el-menu-item>
          <el-menu-item index="/crew/verify">名单核实</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="catch">
          <template #title>
            <el-icon><Goods /></el-icon>
            <span>渔获物管理</span>
          </template>
          <el-menu-item index="/catch/list">登记列表</el-menu-item>
          <el-menu-item index="/catch/scan">扫码登记</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="alerts">
          <template #title>
            <el-icon><Warning /></el-icon>
            <span>预警管理</span>
          </template>
          <el-menu-item index="/alerts/list">预警列表</el-menu-item>
          <el-menu-item index="/alerts/fishing-season">休渔期管理</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="berths">
          <template #title>
            <el-icon><Location /></el-icon>
            <span>泊位调度</span>
          </template>
          <el-menu-item index="/berths/list">泊位管理</el-menu-item>
          <el-menu-item index="/berths/assign">调度分配</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="statistics">
          <template #title>
            <el-icon><TrendCharts /></el-icon>
            <span>报表统计</span>
          </template>
          <el-menu-item index="/statistics/overview">数据概览</el-menu-item>
          <el-menu-item index="/statistics/monthly">月度报表</el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-aside>
    
    <el-container>
      <el-header class="header">
        <div class="header-left">
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/dashboard' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item v-if="currentRoute">{{ currentRoute }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="header-right">
          <el-dropdown>
            <span class="user-info">
              <el-icon><UserFilled /></el-icon>
              管理员
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item>个人设置</el-dropdown-item>
                <el-dropdown-item divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const activeMenu = computed(() => route.path)

const currentRoute = computed(() => {
  const titles = {
    '/dashboard': '仪表盘',
    '/vessels/list': '渔船档案',
    '/vessels/add': '新增渔船',
    '/reports/list': '报备列表',
    '/reports/add': '新增报备',
    '/crew/list': '船员列表',
    '/crew/verify': '名单核实',
    '/catch/list': '登记列表',
    '/catch/scan': '扫码登记',
    '/alerts/list': '预警列表',
    '/alerts/fishing-season': '休渔期管理',
    '/berths/list': '泊位管理',
    '/berths/assign': '调度分配',
    '/statistics/overview': '数据概览',
    '/statistics/monthly': '月度报表'
  }
  return titles[route.path] || ''
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body, #app {
  height: 100%;
}

.app-container {
  height: 100%;
}

.sidebar {
  background-color: #304156;
  overflow: hidden;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 16px;
  background-color: #263445;
}

.logo-text {
  color: #fff;
  font-size: 16px;
  font-weight: bold;
  margin-left: 10px;
}

.sidebar-menu {
  border-right: none;
}

.header {
  background-color: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
}

.header-right {
  display: flex;
  align-items: center;
}

.user-info {
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
}

.main-content {
  background-color: #f0f2f5;
  padding: 20px;
}
</style>
