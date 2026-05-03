<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6" v-for="(card, index) in statCards" :key="index">
        <el-card class="stat-card" :body-style="{ padding: '20px' }">
          <div class="stat-header">
            <el-icon :size="40" :color="card.color">
              <component :is="card.icon" />
            </el-icon>
            <div class="stat-info">
              <div class="stat-value">{{ card.value }}</div>
              <div class="stat-label">{{ card.label }}</div>
            </div>
          </div>
          <div class="stat-footer">
            <el-tag :type="card.trend > 0 ? 'success' : 'danger'" size="small">
              {{ card.trend > 0 ? '↑' : '↓' }} {{ Math.abs(card.trend) }}%
            </el-tag>
            <span class="stat-compare">较昨日</span>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="16">
        <el-card>
          <template #header>
            <span class="card-title">进出港报备趋势</span>
          </template>
          <div ref="reportsChart" style="height: 350px"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header>
            <span class="card-title">预警信息</span>
            <el-button type="primary" link @click="goToAlerts">查看全部</el-button>
          </template>
          <el-table :data="recentAlerts" style="width: 100%" size="small">
            <el-table-column prop="alert_type" label="类型" width="80">
              <template #default="{ row }">
                <el-tag :type="getAlertType(row.alert_type)" size="small">
                  {{ getAlertTypeName(row.alert_type) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="vessel_name" label="渔船" show-overflow-tooltip />
            <el-table-column prop="status" label="状态" width="60">
              <template #default="{ row }">
                <el-tag :type="row.status === 'active' ? 'danger' : 'info'" size="small">
                  {{ row.status === 'active' ? '未处理' : '已处理' }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span class="card-title">渔获物统计</span>
          </template>
          <div ref="catchChart" style="height: 300px"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span class="card-title">泊位使用情况</span>
          </template>
          <div ref="berthChart" style="height: 300px"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { statisticsApi, alertApi } from '@/api'

const router = useRouter()

const reportsChart = ref(null)
const catchChart = ref(null)
const berthChart = ref(null)

const statCards = reactive([
  { icon: 'Ship', label: '渔船总数', value: '0', color: '#409EFF', trend: 5.2 },
  { icon: 'Document', label: '今日报备', value: '0', color: '#67C23A', trend: 12.3 },
  { icon: 'Goods', label: '今日渔获(kg)', value: '0', color: '#E6A23C', trend: -3.1 },
  { icon: 'Warning', label: '待处理预警', value: '0', color: '#F56C6C', trend: 0 }
])

const recentAlerts = ref([])

const getAlertType = (type) => {
  const types = {
    'fishing_season_violation': 'danger',
    'berth_conflict': 'warning',
    'crew_unverified': 'info'
  }
  return types[type] || 'info'
}

const getAlertTypeName = (type) => {
  const names = {
    'fishing_season_violation': '休渔期',
    'berth_conflict': '泊位冲突',
    'crew_unverified': '船员未核实'
  }
  return names[type] || '其他'
}

const goToAlerts = () => {
  router.push('/alerts/list')
}

const loadDashboardData = async () => {
  try {
    const [dashboardRes, alertsRes] = await Promise.all([
      statisticsApi.getDashboard(),
      alertApi.getList({ status: 'active', per_page: 5 })
    ])

    const data = dashboardRes.data
    statCards[0].value = data.vessels.total.toString()
    statCards[1].value = data.reports.today_total.toString()
    statCards[2].value = data.catch.today_weight.toFixed(2)
    statCards[3].value = data.alerts.active.toString()

    recentAlerts.value = alertsRes.data.alerts || []
  } catch (error) {
    console.error('加载仪表盘数据失败:', error)
  }
}

const initReportsChart = () => {
  const chart = echarts.init(reportsChart.value)
  const option = {
    tooltip: { trigger: 'axis' },
    legend: { data: ['进港', '出港'] },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    },
    yAxis: { type: 'value' },
    series: [
      {
        name: '进港',
        type: 'line',
        smooth: true,
        data: [12, 19, 15, 22, 18, 25, 20],
        areaStyle: { opacity: 0.3 }
      },
      {
        name: '出港',
        type: 'line',
        smooth: true,
        data: [15, 17, 20, 18, 22, 16, 19],
        areaStyle: { opacity: 0.3 }
      }
    ]
  }
  chart.setOption(option)
}

const initCatchChart = () => {
  const chart = echarts.init(catchChart.value)
  const option = {
    tooltip: { trigger: 'item' },
    legend: { orient: 'vertical', left: 'left' },
    series: [
      {
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
        label: { show: false },
        emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' } },
        labelLine: { show: false },
        data: [
          { value: 1500, name: '带鱼' },
          { value: 1200, name: '黄鱼' },
          { value: 800, name: '虾类' },
          { value: 600, name: '蟹类' },
          { value: 500, name: '其他' }
        ]
      }
    ]
  }
  chart.setOption(option)
}

const initBerthChart = () => {
  const chart = echarts.init(berthChart.value)
  const option = {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { data: ['已占用', '可用', '维护中'] },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: ['A区', 'B区', 'C区', 'D区', 'E区'] },
    yAxis: { type: 'value' },
    series: [
      { name: '已占用', type: 'bar', stack: 'total', data: [8, 6, 10, 5, 7] },
      { name: '可用', type: 'bar', stack: 'total', data: [5, 7, 3, 8, 6] },
      { name: '维护中', type: 'bar', stack: 'total', data: [1, 2, 1, 1, 1] }
    ]
  }
  chart.setOption(option)
}

onMounted(() => {
  loadDashboardData()
  initReportsChart()
  initCatchChart()
  initBerthChart()
})
</script>

<style scoped>
.dashboard {
  padding: 0;
}

.stat-card {
  border-radius: 8px;
}

.stat-header {
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.stat-footer {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #EBEEF5;
}

.stat-compare {
  font-size: 12px;
  color: #909399;
}

.card-title {
  font-weight: bold;
  font-size: 16px;
}
</style>
