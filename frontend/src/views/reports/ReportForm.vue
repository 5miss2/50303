<template>
  <div class="report-form">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="card-title">新增进出港报备</span>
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
            <el-form-item label="报备类型" prop="report_type">
              <el-radio-group v-model="form.report_type">
                <el-radio value="incoming">进港</el-radio>
                <el-radio value="outgoing">出港</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="渔船" prop="vessel_id">
              <el-select
                v-model="form.vessel_id"
                placeholder="请选择渔船"
                filterable
                style="width: 100%"
              >
                <el-option
                  v-for="v in vessels"
                  :key="v.id"
                  :label="`${v.vessel_name} (${v.vessel_number})`"
                  :value="v.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="当前港口" prop="port_name">
              <el-input v-model="form.port_name" placeholder="请输入港口名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="目的港口" prop="destination_port">
              <el-input v-model="form.destination_port" placeholder="请输入目的港口" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="船员人数" prop="crew_count">
              <el-input-number v-model="form.crew_count" :min="0" placeholder="请输入" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="预计时间">
              <el-date-picker
                v-model="form.expected_time"
                type="datetime"
                placeholder="选择时间"
                value-format="YYYY-MM-DD HH:mm:ss"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="报备目的" prop="purpose">
          <el-select v-model="form.purpose" placeholder="请选择报备目的" style="width: 100%">
            <el-option label="卸货" value="卸货" />
            <el-option label="装货" value="装货" />
            <el-option label="补给" value="补给" />
            <el-option label="维修" value="维修" />
            <el-option label="避风" value="避风" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>

        <el-form-item label="货物描述">
          <el-input
            v-model="form.cargo_description"
            type="textarea"
            :rows="3"
            placeholder="请输入货物描述（可选）"
          />
        </el-form-item>

        <el-form-item label="备注">
          <el-input
            v-model="form.notes"
            type="textarea"
            :rows="2"
            placeholder="请输入备注信息（可选）"
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="submitting">
            <el-icon><Check /></el-icon>
            提交报备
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
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { reportApi, vesselApi } from '@/api'

const router = useRouter()

const formRef = ref(null)
const submitting = ref(false)
const vessels = ref([])

const form = reactive({
  report_type: 'incoming',
  vessel_id: null,
  port_name: '',
  destination_port: '',
  purpose: '',
  crew_count: 0,
  expected_time: '',
  cargo_description: '',
  notes: ''
})

const rules = {
  report_type: [{ required: true, message: '请选择报备类型', trigger: 'change' }],
  vessel_id: [{ required: true, message: '请选择渔船', trigger: 'change' }],
  purpose: [{ required: true, message: '请选择报备目的', trigger: 'change' }]
}

const loadVessels = async () => {
  try {
    const res = await vesselApi.getList({ per_page: 100, status: 'active' })
    vessels.value = res.data.vessels
  } catch (error) {
    ElMessage.error('加载渔船列表失败')
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    
    submitting.value = true
    try {
      await reportApi.create(form)
      ElMessage.success('报备提交成功')
      router.push('/reports/list')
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
</style>
