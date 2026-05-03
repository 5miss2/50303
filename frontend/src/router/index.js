import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/views/Dashboard.vue'),
    meta: { title: '仪表盘' }
  },
  {
    path: '/vessels/list',
    name: 'VesselList',
    component: () => import('@/views/vessels/VesselList.vue'),
    meta: { title: '渔船档案' }
  },
  {
    path: '/vessels/add',
    name: 'VesselAdd',
    component: () => import('@/views/vessels/VesselForm.vue'),
    meta: { title: '新增渔船' }
  },
  {
    path: '/vessels/edit/:id',
    name: 'VesselEdit',
    component: () => import('@/views/vessels/VesselForm.vue'),
    meta: { title: '编辑渔船' }
  },
  {
    path: '/reports/list',
    name: 'ReportList',
    component: () => import('@/views/reports/ReportList.vue'),
    meta: { title: '报备列表' }
  },
  {
    path: '/reports/add',
    name: 'ReportAdd',
    component: () => import('@/views/reports/ReportForm.vue'),
    meta: { title: '新增报备' }
  },
  {
    path: '/crew/list',
    name: 'CrewList',
    component: () => import('@/views/crew/CrewList.vue'),
    meta: { title: '船员列表' }
  },
  {
    path: '/crew/verify',
    name: 'CrewVerify',
    component: () => import('@/views/crew/CrewVerify.vue'),
    meta: { title: '名单核实' }
  },
  {
    path: '/catch/list',
    name: 'CatchList',
    component: () => import('@/views/catch/CatchList.vue'),
    meta: { title: '登记列表' }
  },
  {
    path: '/catch/scan',
    name: 'CatchScan',
    component: () => import('@/views/catch/CatchScan.vue'),
    meta: { title: '扫码登记' }
  },
  {
    path: '/alerts/list',
    name: 'AlertList',
    component: () => import('@/views/alerts/AlertList.vue'),
    meta: { title: '预警列表' }
  },
  {
    path: '/alerts/fishing-season',
    name: 'FishingSeason',
    component: () => import('@/views/alerts/FishingSeason.vue'),
    meta: { title: '休渔期管理' }
  },
  {
    path: '/berths/list',
    name: 'BerthList',
    component: () => import('@/views/berths/BerthList.vue'),
    meta: { title: '泊位管理' }
  },
  {
    path: '/berths/assign',
    name: 'BerthAssign',
    component: () => import('@/views/berths/BerthAssign.vue'),
    meta: { title: '调度分配' }
  },
  {
    path: '/statistics/overview',
    name: 'Overview',
    component: () => import('@/views/statistics/Overview.vue'),
    meta: { title: '数据概览' }
  },
  {
    path: '/statistics/monthly',
    name: 'MonthlyReport',
    component: () => import('@/views/statistics/MonthlyReport.vue'),
    meta: { title: '月度报表' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 渔船进出港报备系统` : '渔船进出港报备系统'
  next()
})

export default router
