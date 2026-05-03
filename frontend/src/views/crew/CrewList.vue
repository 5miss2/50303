<template>
  <div class="crew-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="card-title">船员名单管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增船员
          </el-button>
        </div>
      </template>

      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="关键词">
          <el-input
            v-model="searchForm.keyword"
            placeholder="姓名/身份证/船员编号"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部状态" clearable>
            <el-option label="正常" value="active" />
            <el-option label="停用" value="inactive" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="crews" style="width: 100%" v-loading="loading">
        <el-table-column prop="crew_number" label="船员编号" width="140" />
        <el-table-column prop="name" label="姓名" width="100" />
        <el-table-column prop="id_card" label="身份证号" width="180">
          <template #default="{ row }">
            {{ row.id_card || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="position" label="职位" width="100">
          <template #default="{ row }">
            {{ row.position || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="phone" label="联系电话" width="120">
          <template #default="{ row }">
            {{ row.phone || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="vessel_name" label="所属渔船" width="150">
          <template #default="{ row }">
            {{ row.vessel_name || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="is_verified" label="核实状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_verified ? 'success' : 'warning'" size="small">
              {{ row.is_verified ? '已核实' : '未核实' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'danger'" size="small">
              {{ row.status === 'active' ? '正常' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button
              type="success"
              link
              @click="handleVerify(row)"
              :disabled="row.is_verified"
            >
              核实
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
        @size-change="loadCrews"
        @current-change="loadCrews"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { crewApi } from '@/api'

const loading = ref(false)
const crews = ref([])

const searchForm = reactive({
  keyword: '',
  status: ''
})

const pagination = reactive({
  page: 1,
  perPage: 10,
  total: 0
})

const loadCrews = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      per_page: pagination.perPage
    }
    if (searchForm.keyword) params.keyword = searchForm.keyword
    if (searchForm.status) params.status = searchForm.status

    const res = await crewApi.getList(params)
    crews.value = res.data.crews
    pagination.total = res.data.total
  } catch (error) {
    ElMessage.error('加载船员列表失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  loadCrews()
}

const handleReset = () => {
  searchForm.keyword = ''
  searchForm.status = ''
  pagination.page = 1
  loadCrews()
}

const handleAdd = () => {
  ElMessage.info('请在船员核实页面添加船员')
}

const handleEdit = (row) => {
  ElMessage.info('编辑功能开发中')
}

const handleVerify = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要核实船员 "${row.name}" 的信息吗？`,
      '确认核实',
      { type: 'warning' }
    )
    await crewApi.verify(row.id, { verified_by: '管理员' })
    ElMessage.success('核实成功')
    loadCrews()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

onMounted(() => {
  loadCrews()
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
