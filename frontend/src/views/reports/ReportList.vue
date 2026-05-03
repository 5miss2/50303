<template>
  <div class="report-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="card-title">进出港报备管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增报备
          </el-button>
        </div>
      </template>

      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="报备类型">
          <el-select v-model="searchForm.report_type" placeholder="全部类型" clearable>
            <el-option label="进港" value="incoming" />
            <el-option label="出港" value="outgoing" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部状态" clearable>
            <el-option label="待核实" value="pending" />
            <el-option label="已核实" value="verified" />
            <el-option label="已取消" value="cancelled" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="handleReset">
            <el-icon><Refresh /></el-icon>
            重置
          </el-button>
        </el-form-item>
      </el-form>

      <el-table :data="reports" style="width: 100%" v-loading="loading">
        <el-table-column prop="report_number" label="报备编号" width="180" />
        <el-table-column prop="vessel_name" label="渔船名称" />
        <el-table-column prop="vessel_number" label="渔船编号" width="120" />
        <el-table-column prop="report_type" label="类型" width="80">
          <template #default="{ row }">
            <el-tag :type="row.report_type === 'incoming' ? 'success' : 'primary'" size="small">
              {{ row.report_type === 'incoming' ? '进港' : '出港' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="port_name" label="港口" width="100" />
        <el-table-column prop="purpose" label="目的" show-overflow-tooltip />
        <el-table-column prop="crew_count" label="船员数" width="80">
          <template #default="{ row }">
            {{ row.crew_count || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ getStatusName(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="报备时间" width="160">
          <template #default="{ row }">
            {{ row.created_at ? formatDateTime(row.created_at) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">查看</el-button>
            <el-button
              type="success"
              link
              @click="handleVerify(row)"
              :disabled="row.status !== 'pending'"
            >
              核实
            </el-button>
            <el-button
              type="danger"
              link
              @click="handleCancel(row)"
              :disabled="row.status === 'verified'"
            >
              取消
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.perPage"
        :page-sizes="[10, 20, 50, 100]"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadReports"
        @current-change="loadReports"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <el-dialog v-model="detailVisible" title="报备详情" width="600px">
      <el-descriptions :column="2" border v-if="currentReport">
        <el-descriptions-item label="报备编号">{{ currentReport.report_number }}</el-descriptions-item>
        <el-descriptions-item label="渔船名称">{{ currentReport.vessel_name }}</el-descriptions-item>
        <el-descriptions-item label="报备类型">
          <el-tag :type="currentReport.report_type === 'incoming' ? 'success' : 'primary'" size="small">
            {{ currentReport.report_type === 'incoming' ? '进港' : '出港' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="港口">{{ currentReport.port_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="目的港口">{{ currentReport.destination_port || '-' }}</el-descriptions-item>
        <el-descriptions-item label="船员数">{{ currentReport.crew_count || '-' }}</el-descriptions-item>
        <el-descriptions-item label="报备目的" :span="2">{{ currentReport.purpose || '-' }}</el-descriptions-item>
        <el-descriptions-item label="货物描述" :span="2">{{ currentReport.cargo_description || '-' }}</el-descriptions-item>
        <el-descriptions-item label="报备时间">
          {{ currentReport.created_at ? formatDateTime(currentReport.created_at) : '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(currentReport.status)">
            {{ getStatusName(currentReport.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="核实人">{{ currentReport.verified_by || '-' }}</el-descriptions-item>
        <el-descriptions-item label="核实时间">
          {{ currentReport.verified_at ? formatDateTime(currentReport.verified_at) : '-' }}
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { reportApi } from '@/api'

const router = useRouter()

const loading = ref(false)
const reports = ref([])
const detailVisible = ref(false)
const currentReport = ref(null)

const searchForm = reactive({
  report_type: '',
  status: ''
})

const pagination = reactive({
  page: 1,
  perPage: 10,
  total: 0
})

const getStatusType = (status) => {
  const types = {
    pending: 'warning',
    verified: 'success',
    cancelled: 'info'
  }
  return types[status] || 'info'
}

const getStatusName = (status) => {
  const names = {
    pending: '待核实',
    verified: '已核实',
    cancelled: '已取消'
  }
  return names[status] || status
}

const formatDateTime = (datetime) => {
  if (!datetime) return '-'
  const date = new Date(datetime)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const loadReports = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      per_page: pagination.perPage
    }
    if (searchForm.report_type) params.report_type = searchForm.report_type
    if (searchForm.status) params.status = searchForm.status

    const res = await reportApi.getList(params)
    reports.value = res.data.reports
    pagination.total = res.data.total
  } catch (error) {
    ElMessage.error('加载报备列表失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  loadReports()
}

const handleReset = () => {
  searchForm.report_type = ''
  searchForm.status = ''
  pagination.page = 1
  loadReports()
}

const handleAdd = () => {
  router.push('/reports/add')
}

const handleView = (row) => {
  currentReport.value = row
  detailVisible.value = true
}

const handleVerify = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要核实报备 "${row.report_number}" 吗？`,
      '确认核实',
      { type: 'warning' }
    )
    await reportApi.verify(row.id, { verified_by: '管理员' })
    ElMessage.success('核实成功')
    loadReports()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const handleCancel = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要取消报备 "${row.report_number}" 吗？`,
      '确认取消',
      { type: 'warning' }
    )
    await reportApi.cancel(row.id)
    ElMessage.success('取消成功')
    loadReports()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

onMounted(() => {
  loadReports()
})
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

.search-form {
  margin-bottom: 20px;
}
</style>
