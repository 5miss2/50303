<template>
  <div class="crew-verify">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="card-title">船员名单核实</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增船员
          </el-button>
        </div>
      </template>

      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="所属渔船">
          <el-select
            v-model="searchForm.vessel_id"
            placeholder="全部渔船"
            filterable
            clearable
            style="width: 200px"
          >
            <el-option
              v-for="v in vessels"
              :key="v.id"
              :label="v.vessel_name"
              :value="v.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table
        :data="crews"
        style="width: 100%"
        v-loading="loading"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="50" />
        <el-table-column prop="crew_number" label="船员编号" width="140" />
        <el-table-column prop="name" label="姓名" width="100" />
        <el-table-column prop="id_card" label="身份证号" width="180" />
        <el-table-column prop="position" label="职位" width="100" />
        <el-table-column prop="vessel_name" label="所属渔船" width="150" />
        <el-table-column prop="certificate_number" label="证书编号" width="140" />
        <el-table-column prop="certificate_validity" label="有效期" width="120">
          <template #default="{ row }">
            {{ row.certificate_validity ? row.certificate_validity.split('T')[0] : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="is_verified" label="核实状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_verified ? 'success' : 'warning'" size="small">
              {{ row.is_verified ? '已核实' : '未核实' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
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

      <div style="margin-top: 20px; display: flex; justify-content: space-between; align-items: center">
        <div>
          <el-button
            type="success"
            @click="handleBatchVerify"
            :disabled="selectedCrews.length === 0"
          >
            批量核实 ({{ selectedCrews.length }})
          </el-button>
        </div>
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.perPage"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadCrews"
          @current-change="loadCrews"
        />
      </div>
    </el-card>

    <el-dialog v-model="addDialogVisible" title="新增船员" width="500px">
      <el-form ref="addFormRef" :model="addForm" :rules="addRules" label-width="100px">
        <el-form-item label="所属渔船" prop="vessel_id">
          <el-select v-model="addForm.vessel_id" placeholder="请选择渔船" filterable style="width: 100%">
            <el-option
              v-for="v in vessels"
              :key="v.id"
              :label="v.vessel_name"
              :value="v.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="姓名" prop="name">
          <el-input v-model="addForm.name" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="身份证号" prop="id_card">
          <el-input v-model="addForm.id_card" placeholder="请输入身份证号" maxlength="18" />
        </el-form-item>
        <el-form-item label="职位" prop="position">
          <el-select v-model="addForm.position" placeholder="请选择职位" style="width: 100%">
            <el-option label="船长" value="船长" />
            <el-option label="大副" value="大副" />
            <el-option label="二副" value="二副" />
            <el-option label="水手" value="水手" />
            <el-option label="厨师" value="厨师" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="联系电话">
          <el-input v-model="addForm.phone" placeholder="请输入联系电话" maxlength="20" />
        </el-form-item>
        <el-form-item label="证书编号">
          <el-input v-model="addForm.certificate_number" placeholder="请输入证书编号" />
        </el-form-item>
        <el-form-item label="有效期">
          <el-date-picker
            v-model="addForm.certificate_validity"
            type="date"
            placeholder="选择日期"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="addDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitAdd" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="editDialogVisible" title="编辑船员" width="500px">
      <el-form ref="editFormRef" :model="editForm" :rules="editRules" label-width="100px">
        <el-form-item label="船员编号">
          <el-input v-model="editForm.crew_number" disabled />
        </el-form-item>
        <el-form-item label="所属渔船" prop="vessel_id">
          <el-select v-model="editForm.vessel_id" placeholder="请选择渔船" filterable style="width: 100%">
            <el-option
              v-for="v in vessels"
              :key="v.id"
              :label="v.vessel_name"
              :value="v.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="姓名" prop="name">
          <el-input v-model="editForm.name" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="身份证号" prop="id_card">
          <el-input v-model="editForm.id_card" placeholder="请输入身份证号" maxlength="18" />
        </el-form-item>
        <el-form-item label="职位" prop="position">
          <el-select v-model="editForm.position" placeholder="请选择职位" style="width: 100%">
            <el-option label="船长" value="船长" />
            <el-option label="大副" value="大副" />
            <el-option label="二副" value="二副" />
            <el-option label="水手" value="水手" />
            <el-option label="厨师" value="厨师" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="联系电话">
          <el-input v-model="editForm.phone" placeholder="请输入联系电话" maxlength="20" />
        </el-form-item>
        <el-form-item label="证书编号">
          <el-input v-model="editForm.certificate_number" placeholder="请输入证书编号" />
        </el-form-item>
        <el-form-item label="有效期">
          <el-date-picker
            v-model="editForm.certificate_validity"
            type="date"
            placeholder="选择日期"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="editForm.status">
            <el-radio value="active">正常</el-radio>
            <el-radio value="inactive">停用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitEdit" :loading="editing">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { crewApi, vesselApi } from '@/api'

const loading = ref(false)
const crews = ref([])
const vessels = ref([])
const selectedCrews = ref([])
const addDialogVisible = ref(false)
const addFormRef = ref(null)
const submitting = ref(false)

const editDialogVisible = ref(false)
const editFormRef = ref(null)
const editing = ref(false)
const currentEditId = ref(null)

const searchForm = reactive({
  vessel_id: null
})

const pagination = reactive({
  page: 1,
  perPage: 10,
  total: 0
})

const addForm = reactive({
  vessel_id: null,
  name: '',
  id_card: '',
  position: '',
  phone: '',
  certificate_number: '',
  certificate_validity: ''
})

const addRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  vessel_id: [{ required: true, message: '请选择所属渔船', trigger: 'change' }]
}

const editForm = reactive({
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

const editRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  vessel_id: [{ required: true, message: '请选择所属渔船', trigger: 'change' }]
}

const unselectedCrews = computed(() => {
  return crews.value.filter(c => !c.is_verified)
})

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
    if (searchForm.vessel_id) params.vessel_id = searchForm.vessel_id

    const res = await crewApi.getList(params)
    crews.value = res.data.crews
    pagination.total = res.data.total
  } catch (error) {
    ElMessage.error('加载船员列表失败')
  } finally {
    loading.value = false
  }
}

const handleSelectionChange = (selection) => {
  selectedCrews.value = selection.filter(c => !c.is_verified)
}

const handleSearch = () => {
  pagination.page = 1
  loadCrews()
}

const handleReset = () => {
  searchForm.vessel_id = null
  pagination.page = 1
  loadCrews()
}

const handleAdd = () => {
  addForm.vessel_id = null
  addForm.name = ''
  addForm.id_card = ''
  addForm.position = ''
  addForm.phone = ''
  addForm.certificate_number = ''
  addForm.certificate_validity = ''
  addDialogVisible.value = true
}

const handleSubmitAdd = async () => {
  if (!addFormRef.value) return
  await addFormRef.value.validate(async (valid) => {
    if (!valid) return
    submitting.value = true
    try {
      await crewApi.create(addForm)
      ElMessage.success('船员添加成功')
      addDialogVisible.value = false
      loadCrews()
    } catch (error) {
      ElMessage.error(error.response?.data?.message || '添加失败')
    } finally {
      submitting.value = false
    }
  })
}

const handleEdit = (row) => {
  currentEditId.value = row.id
  editForm.crew_number = row.crew_number || ''
  editForm.vessel_id = row.vessel_id
  editForm.name = row.name || ''
  editForm.id_card = row.id_card || ''
  editForm.position = row.position || ''
  editForm.phone = row.phone || ''
  editForm.certificate_number = row.certificate_number || ''
  editForm.certificate_validity = row.certificate_validity ? row.certificate_validity.split('T')[0] : ''
  editForm.status = row.status || 'active'
  editDialogVisible.value = true
}

const handleSubmitEdit = async () => {
  if (!editFormRef.value || !currentEditId.value) return
  await editFormRef.value.validate(async (valid) => {
    if (!valid) return
    editing.value = true
    try {
      await crewApi.update(currentEditId.value, editForm)
      ElMessage.success('船员信息更新成功')
      editDialogVisible.value = false
      loadCrews()
    } catch (error) {
      ElMessage.error(error.response?.data?.message || '更新失败')
    } finally {
      editing.value = false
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

const handleBatchVerify = async () => {
  if (selectedCrews.value.length === 0) {
    ElMessage.warning('请选择要核实的船员')
    return
  }
  try {
    await ElMessageBox.confirm(
      `确定要核实选中的 ${selectedCrews.value.length} 名船员信息吗？`,
      '确认批量核实',
      { type: 'warning' }
    )
    const ids = selectedCrews.value.map(c => c.id)
    await crewApi.verifyBatch({ crew_ids: ids, verified_by: '管理员' })
    ElMessage.success(`已核实 ${ids.length} 名船员信息`)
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
