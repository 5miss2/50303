<template>
  <div class="vessel-form">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="card-title">{{ isEdit ? '编辑渔船' : '新增渔船' }}</span>
        </div>
      </template>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="120px"
        style="max-width: 800px"
      >
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="渔船编号" prop="vessel_number">
              <el-input v-model="form.vessel_number" placeholder="请输入渔船编号" :disabled="isEdit" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="渔船名称" prop="vessel_name">
              <el-input v-model="form.vessel_name" placeholder="请输入渔船名称" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="船主姓名" prop="owner_name">
              <el-input v-model="form.owner_name" placeholder="请输入船主姓名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="身份证号" prop="owner_id_card">
              <el-input v-model="form.owner_id_card" placeholder="请输入身份证号" maxlength="18" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="联系电话" prop="contact_phone">
              <el-input v-model="form.contact_phone" placeholder="请输入联系电话" maxlength="20" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="渔船类型" prop="vessel_type">
              <el-select v-model="form.vessel_type" placeholder="请选择渔船类型" style="width: 100%">
                <el-option label="拖网渔船" value="拖网渔船" />
                <el-option label="围网渔船" value="围网渔船" />
                <el-option label="刺网渔船" value="刺网渔船" />
                <el-option label="钓捕渔船" value="钓捕渔船" />
                <el-option label="养殖渔船" value="养殖渔船" />
                <el-option label="其他" value="其他" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-divider content-position="left">船舶参数</el-divider>

        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="长度(米)">
              <el-input-number v-model="form.length" :min="0" :precision="2" placeholder="请输入" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="宽度(米)">
              <el-input-number v-model="form.width" :min="0" :precision="2" placeholder="请输入" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="吨位(吨)">
              <el-input-number v-model="form.tonnage" :min="0" :precision="2" placeholder="请输入" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="功率(马力)">
              <el-input-number v-model="form.horsepower" :min="0" :precision="2" placeholder="请输入" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="登记日期">
              <el-date-picker
                v-model="form.registration_date"
                type="date"
                placeholder="选择日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="有效期至">
              <el-date-picker
                v-model="form.expiration_date"
                type="date"
                placeholder="选择日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="状态" prop="status">
              <el-radio-group v-model="form.status">
                <el-radio value="active">正常</el-radio>
                <el-radio value="inactive">停用</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="submitting">
            <el-icon><Check /></el-icon>
            保存
          </el-button>
          <el-button @click="handleCancel">
            <el-icon><Close /></el-icon>
            取消
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { vesselApi } from '@/api'

const route = useRoute()
const router = useRouter()

const formRef = ref(null)
const submitting = ref(false)

const isEdit = computed(() => !!route.params.id)

const form = reactive({
  vessel_number: '',
  vessel_name: '',
  owner_name: '',
  owner_id_card: '',
  contact_phone: '',
  vessel_type: '',
  length: null,
  width: null,
  tonnage: null,
  horsepower: null,
  registration_date: '',
  expiration_date: '',
  status: 'active'
})

const rules = {
  vessel_number: [{ required: true, message: '请输入渔船编号', trigger: 'blur' }],
  vessel_name: [{ required: true, message: '请输入渔船名称', trigger: 'blur' }],
  owner_name: [{ required: true, message: '请输入船主姓名', trigger: 'blur' }]
}

const loadVesselData = async () => {
  if (!isEdit.value) return
  try {
    const res = await vesselApi.getById(route.params.id)
    const data = res.data
    Object.assign(form, {
      vessel_number: data.vessel_number,
      vessel_name: data.vessel_name,
      owner_name: data.owner_name,
      owner_id_card: data.owner_id_card || '',
      contact_phone: data.contact_phone || '',
      vessel_type: data.vessel_type || '',
      length: data.length,
      width: data.width,
      tonnage: data.tonnage,
      horsepower: data.horsepower,
      registration_date: data.registration_date ? data.registration_date.split('T')[0] : '',
      expiration_date: data.expiration_date ? data.expiration_date.split('T')[0] : '',
      status: data.status
    })
  } catch (error) {
    ElMessage.error('加载渔船信息失败')
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    
    submitting.value = true
    try {
      const data = { ...form }
      
      if (isEdit.value) {
        await vesselApi.update(route.params.id, data)
        ElMessage.success('更新成功')
      } else {
        await vesselApi.create(data)
        ElMessage.success('创建成功')
      }
      router.push('/vessels/list')
    } catch (error) {
      ElMessage.error(error.response?.data?.message || '操作失败')
    } finally {
      submitting.value = false
    }
  })
}

const handleCancel = () => {
  router.back()
}

onMounted(() => {
  loadVesselData()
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
</style>
