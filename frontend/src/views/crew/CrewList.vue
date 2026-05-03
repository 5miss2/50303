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
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">查看</el-button>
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

    <el-dialog v-model="detailVisible" title="船员详情" width="550px">
      <el-descriptions :column="2" border v-if="currentCrew">
        <el-descriptions-item label="船员编号">{{ currentCrew.crew_number }}</el-descriptions-item>
        <el-descriptions-item label="姓名">{{ currentCrew.name }}</el-descriptions-item>
        <el-descriptions-item label="身份证号">{{ currentCrew.id_card || '-' }}</el-descriptions-item>
        <el-descriptions-item label="联系电话">{{ currentCrew.phone || '-' }}</el-descriptions-item>
        <el-descriptions-item label="职位">{{ currentCrew.position || '-' }}</el-descriptions-item>
        <el-descriptions-item label="所属渔船">{{ currentCrew.vessel_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="证书编号">{{ currentCrew.certificate_number || '-' }}</el-descriptions-item>
        <el-descriptions-item label="有效期">
          {{ currentCrew.certificate_validity ? currentCrew.certificate_validity.split('T')[0] : '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="核实状态">
          <el-tag :type="currentCrew.is_verified ? 'success' : 'warning'" size="small">
            {{ currentCrew.is_verified ? '已核实' : '未核实' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="currentCrew.status === 'active' ? 'success' : 'danger'" size="small">
            {{ currentCrew.status === 'active' ? '正常' : '停用' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="核实人">{{ currentCrew.verified_by || '-' }}</el-descriptions-item>
        <el-descriptions-item label="核实时间">
          {{ currentCrew.verified_at ? currentCrew.verified_at.replace('T', ' ') : '-' }}
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑船员' : '新增船员'" width="500px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="船员编号" v-if="isEdit">
          <el-input v-model="form.crew_number" disabled />
        </el-form-item>
        <el-form-item label="所属渔船" prop="vessel_id">
          <el-select v-model="form.vessel_id" placeholder="请选择渔船" filterable style="width: 100%">
            <el-option
              v-for="v in vessels"
              :key="v.id"
              :label="v.vessel_name"
              :value="v.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="姓名" prop="name">
          <el-input v-model="form.name" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="身份证号" prop="id_card">
          <el-input v-model="form.id_card" placeholder="请输入身份证号" maxlength="18" />
        </el-form-item>
        <el-form-item label="职位" prop="position">
          <el-select v-model="form.position" placeholder="请选择职位" style="width: 100%">
            <el-option label="船长" value="船长" />
            <el-option label="大副" value="大副" />
            <el-option label="二副" value="二副" />
            <el-option label="水手" value="水手" />
            <el-option label="厨师" value="厨师" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="联系电话">
          <el-input v-model="form.phone" placeholder="请输入联系电话" maxlength="20" />
        </el-form-item>
        <el-form-item label="证书编号">
          <el-input v-model="form.certificate_number" placeholder="请输入证书编号" />
        </el-form-item>
        <el-form-item label="有效期">
          <el-date-picker
            v-model="form.certificate_validity"
            type="date"
            placeholder="选择日期"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="状态" v-if="isEdit">
          <el-radio-group v-model="form.status">
            <el-radio value="active">正常</el-radio>
            <el-radio value="inactive">停用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { crewApi, vesselApi } from '@/api'

const loading = ref(false)
const crews = ref([])
const vessels = ref([])
const detailVisible = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const currentCrew = ref(null)
const currentEditId = ref(null)
const formRef = ref(null)
const submitting = ref(false)

const searchForm = reactive({
  keyword: '',
  status: ''
})

const pagination = reactive({
  page: 1,
  perPage: 10,
  total: 0
})

const form = reactive({
  crew_number: '',
  vessel_id: null,
  name: '',
  id_card: '',
  position: '',
  phone: '',
  certificate_number: '',
  certificate_validity: '',
  status: 'active'
})

const rules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  vessel_id: [{ required: true, message: '请选择所属渔船', trigger: 'change' }]
}

const loadVessels = async () => {
  try {
    const res = await vesselApi.getList({ per_page: 100, status: 'active' })
    vessels.value = res.data.vessels
  } catch (error) {
    console.error('加载渔船列表失败', error)
  }
}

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

const resetForm = () => {
  form.crew_number = ''
  form.vessel_id = null
  form.name = ''
  form.id_card = ''
  form.position = ''
  form.phone = ''
  form.certificate_number = ''
  form.certificate_validity = ''
  form.status = 'active'
}

const handleAdd = () => {
  isEdit.value = false
  resetForm()
  dialogVisible.value = true
}

const handleView = (row) => {
  currentCrew.value = row
  detailVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  currentEditId.value = row.id
  form.crew_number = row.crew_number || ''
  form.vessel_id = row.vessel_id
  form.name = row.name || ''
  form.id_card = row.id_card || ''
  form.position = row.position || ''
  form.phone = row.phone || ''
  form.certificate_number = row.certificate_number || ''
  form.certificate_validity = row.certificate_validity ? row.certificate_validity.split('T')[0] : ''
  form.status = row.status || 'active'
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    submitting.value = true
    try {
      if (isEdit.value && currentEditId.value) {
        await crewApi.update(currentEditId.value, form)
        ElMessage.success('船员信息更新成功')
      } else {
        await crewApi.create(form)
        ElMessage.success('船员添加成功')
      }
      dialogVisible.value = false
      loadCrews()
    } catch (error) {
      ElMessage.error(error.response?.data?.message || '操作失败')
    } finally {
      submitting.value = false
    }
  })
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
  loadVessels()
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
