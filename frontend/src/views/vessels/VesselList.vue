<template>
  <div class="vessel-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="card-title">渔船档案管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增渔船
          </el-button>
        </div>
      </template>

      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="关键词">
          <el-input
            v-model="searchForm.keyword"
            placeholder="渔船编号/名称/船主"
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

      <el-table :data="vessels" style="width: 100%" v-loading="loading">
        <el-table-column prop="vessel_number" label="渔船编号" width="140" />
        <el-table-column prop="vessel_name" label="渔船名称" />
        <el-table-column prop="owner_name" label="船主姓名" width="100" />
        <el-table-column prop="contact_phone" label="联系电话" width="120" />
        <el-table-column prop="vessel_type" label="渔船类型" width="100" />
        <el-table-column prop="tonnage" label="吨位(吨)" width="90">
          <template #default="{ row }">
            {{ row.tonnage ? row.tonnage + '吨' : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'danger'" size="small">
              {{ row.status === 'active' ? '正常' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="登记日期" width="110">
          <template #default="{ row }">
            {{ row.created_at ? row.created_at.split('T')[0] : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">查看</el-button>
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button
              type="danger"
              link
              @click="handleDelete(row)"
              :disabled="row.status === 'inactive'"
            >
              停用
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
        @size-change="loadVessels"
        @current-change="loadVessels"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <el-dialog v-model="detailVisible" title="渔船详情" width="600px">
      <el-descriptions :column="2" border v-if="currentVessel">
        <el-descriptions-item label="渔船编号">{{ currentVessel.vessel_number }}</el-descriptions-item>
        <el-descriptions-item label="渔船名称">{{ currentVessel.vessel_name }}</el-descriptions-item>
        <el-descriptions-item label="船主姓名">{{ currentVessel.owner_name }}</el-descriptions-item>
        <el-descriptions-item label="身份证号">{{ currentVessel.owner_id_card || '-' }}</el-descriptions-item>
        <el-descriptions-item label="联系电话">{{ currentVessel.contact_phone || '-' }}</el-descriptions-item>
        <el-descriptions-item label="渔船类型">{{ currentVessel.vessel_type || '-' }}</el-descriptions-item>
        <el-descriptions-item label="长度">{{ currentVessel.length ? currentVessel.length + '米' : '-' }}</el-descriptions-item>
        <el-descriptions-item label="宽度">{{ currentVessel.width ? currentVessel.width + '米' : '-' }}</el-descriptions-item>
        <el-descriptions-item label="吨位">{{ currentVessel.tonnage ? currentVessel.tonnage + '吨' : '-' }}</el-descriptions-item>
        <el-descriptions-item label="功率">{{ currentVessel.horsepower ? currentVessel.horsepower + '马力' : '-' }}</el-descriptions-item>
        <el-descriptions-item label="登记日期">
          {{ currentVessel.registration_date ? currentVessel.registration_date.split('T')[0] : '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="有效期至">
          {{ currentVessel.expiration_date ? currentVessel.expiration_date.split('T')[0] : '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="状态" :span="2">
          <el-tag :type="currentVessel.status === 'active' ? 'success' : 'danger'">
            {{ currentVessel.status === 'active' ? '正常' : '停用' }}
          </el-tag>
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { vesselApi } from '@/api'

const router = useRouter()

const loading = ref(false)
const vessels = ref([])
const detailVisible = ref(false)
const currentVessel = ref(null)

const searchForm = reactive({
  keyword: '',
  status: ''
})

const pagination = reactive({
  page: 1,
  perPage: 10,
  total: 0
})

const loadVessels = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      per_page: pagination.perPage
    }
    if (searchForm.keyword) params.keyword = searchForm.keyword
    if (searchForm.status) params.status = searchForm.status

    const res = await vesselApi.getList(params)
    vessels.value = res.data.vessels
    pagination.total = res.data.total
  } catch (error) {
    ElMessage.error('加载渔船列表失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  loadVessels()
}

const handleReset = () => {
  searchForm.keyword = ''
  searchForm.status = ''
  pagination.page = 1
  loadVessels()
}

const handleAdd = () => {
  router.push('/vessels/add')
}

const handleEdit = (row) => {
  router.push(`/vessels/edit/${row.id}`)
}

const handleView = (row) => {
  currentVessel.value = row
  detailVisible.value = true
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要停用渔船 "${row.vessel_name}" 吗？`,
      '确认停用',
      { type: 'warning' }
    )
    await vesselApi.delete(row.id)
    ElMessage.success('渔船已停用')
    loadVessels()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

onMounted(() => {
  loadVessels()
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
