import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

api.interceptors.response.use(
  response => response,
  error => {
    console.error('API Error:', error)
    ElMessage.error(error.message || '请求失败')
    return Promise.reject(error)
  }
)

export const vesselApi = {
  getList: (params) => api.get('/vessels/', { params }),
  getById: (id) => api.get(`/vessels/${id}`),
  create: (data) => api.post('/vessels/', data),
  update: (id, data) => api.put(`/vessels/${id}`, data),
  delete: (id) => api.delete(`/vessels/${id}`),
  getStatistics: () => api.get('/vessels/statistics')
}

export const reportApi = {
  getList: (params) => api.get('/reports/', { params }),
  getById: (id) => api.get(`/reports/${id}`),
  create: (data) => api.post('/reports/', data),
  update: (id, data) => api.put(`/reports/${id}`, data),
  verify: (id, data) => api.post(`/reports/${id}/verify`, data),
  cancel: (id) => api.post(`/reports/${id}/cancel`),
  getStatistics: () => api.get('/reports/statistics')
}

export const crewApi = {
  getList: (params) => api.get('/crew/', { params }),
  getById: (id) => api.get(`/crew/${id}`),
  create: (data) => api.post('/crew/', data),
  update: (id, data) => api.put(`/crew/${id}`, data),
  verify: (id, data) => api.post(`/crew/${id}/verify`, data),
  verifyBatch: (data) => api.post('/crew/verify-batch', data),
  delete: (id) => api.delete(`/crew/${id}`),
  getStatistics: () => api.get('/crew/statistics')
}

export const catchApi = {
  getList: (params) => api.get('/catch/', { params }),
  getById: (id) => api.get(`/catch/${id}`),
  scan: (data) => api.post('/catch/scan', data),
  update: (id, data) => api.put(`/catch/${id}`, data),
  confirm: (id) => api.post(`/catch/${id}/confirm`),
  getStatistics: () => api.get('/catch/statistics')
}

export const alertApi = {
  getList: (params) => api.get('/alerts/', { params }),
  getById: (id) => api.get(`/alerts/${id}`),
  create: (data) => api.post('/alerts/create', data),
  handle: (id, data) => api.post(`/alerts/${id}/handle`, data),
  ignore: (id, data) => api.post(`/alerts/${id}/ignore`, data),
  checkFishingSeason: (data) => api.post('/alerts/check-fishing-season', data),
  getStatistics: () => api.get('/alerts/statistics'),
  getFishingSeasonInfo: () => api.get('/alerts/fishing-season-info')
}

export const berthApi = {
  getList: (params) => api.get('/berths/', { params }),
  getById: (id) => api.get(`/berths/${id}`),
  create: (data) => api.post('/berths/', data),
  update: (id, data) => api.put(`/berths/${id}`, data),
  getAssignments: (params) => api.get('/berths/assignments', { params }),
  assign: (data) => api.post('/berths/assign', data),
  startAssignment: (id) => api.post(`/berths/assignments/${id}/start`),
  endAssignment: (id) => api.post(`/berths/assignments/${id}/end`),
  getStatistics: () => api.get('/berths/statistics')
}

export const statisticsApi = {
  getDashboard: () => api.get('/statistics/dashboard'),
  getVesselsTrend: (params) => api.get('/statistics/vessels-trend', { params }),
  getReportsTrend: (params) => api.get('/statistics/reports-trend', { params }),
  getCatchStatistics: (params) => api.get('/statistics/catch-statistics', { params }),
  getAlertStatistics: (params) => api.get('/statistics/alert-statistics', { params }),
  getBerthUtilization: (params) => api.get('/statistics/berth-utilization', { params }),
  getMonthlyReport: (params) => api.get('/statistics/monthly-report', { params })
}

export default api
