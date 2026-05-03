<template>
  <Layout>
    <div class="recycle-container">
      <el-card>
        <template #header>
          <span class="card-title">回收下单</span>
        </template>

        <div class="recycle-content">
          <el-alert
            title="提示"
            type="info"
            :closable="false"
            class="alert-info"
          >
            <template #default>
              <p>请确认以下回收书籍信息，填写收货地址后提交订单。</p>
              <p>回收成功后，您将获得相应积分（1元=10积分）。</p>
            </template>
          </el-alert>

          <div class="recycle-list-section">
            <h3>待回收书籍列表</h3>
            <el-table
              :data="recycleList"
              style="width: 100%"
              v-if="recycleList.length > 0"
            >
              <el-table-column prop="title" label="书名" />
              <el-table-column prop="isbn" label="ISBN" width="180" />
              <el-table-column prop="original_price" label="原价" width="100">
                <template #default="{ row }">
                  ¥{{ row.original_price }}
                </template>
              </el-table-column>
              <el-table-column prop="estimated_price" label="回收价" width="100">
                <template #default="{ row }">
                  ¥{{ row.estimated_price }}
                </template>
              </el-table-column>
              <el-table-column prop="condition" label="品相" width="100">
                <template #default="{ row }">
                  {{ conditionMap[row.condition] }}
                </template>
              </el-table-column>
              <el-table-column label="操作" width="100">
                <template #default="{ $index }">
                  <el-button type="danger" link @click="removeBook($index)">
                    删除
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
            <el-empty v-else description="暂无待回收书籍" />
          </div>

          <div class="summary-section" v-if="recycleList.length > 0">
            <el-divider>订单摘要</el-divider>
            <div class="summary-content">
              <div class="summary-row">
                <span class="summary-label">回收书籍数量：</span>
                <span class="summary-value">{{ recycleList.length }} 本</span>
              </div>
              <div class="summary-row">
                <span class="summary-label">预估回收总价：</span>
                <span class="summary-value highlight">¥{{ totalRecyclePrice }}</span>
              </div>
              <div class="summary-row">
                <span class="summary-label">预计获得积分：</span>
                <span class="summary-value highlight">{{ totalPoints }} 积分</span>
              </div>
            </div>
          </div>

          <div class="address-section" v-if="recycleList.length > 0">
            <el-divider>收货地址</el-divider>
            <el-form :model="addressForm" :rules="addressRules" ref="addressFormRef">
              <el-form-item label="收货人" prop="name">
                <el-input v-model="addressForm.name" placeholder="请输入收货人姓名" />
              </el-form-item>
              <el-form-item label="联系电话" prop="phone">
                <el-input v-model="addressForm.phone" placeholder="请输入联系电话" />
              </el-form-item>
              <el-form-item label="详细地址" prop="address">
                <el-input
                  v-model="addressForm.address"
                  type="textarea"
                  :rows="3"
                  placeholder="请输入详细收货地址"
                />
              </el-form-item>
            </el-form>
          </div>

          <div class="action-section" v-if="recycleList.length > 0">
            <el-button type="primary" size="large" :loading="submitting" @click="submitOrder">
              提交回收订单
            </el-button>
            <el-button size="large" @click="goToScan">
              继续添加书籍
            </el-button>
          </div>

          <div class="empty-action" v-else>
            <el-button type="primary" size="large" @click="goToScan">
              去扫码估价
            </el-button>
          </div>
        </div>
      </el-card>
    </div>
  </Layout>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { createRecycleOrder } from '@/api/orders'
import Layout from '@/components/Layout.vue'

const router = useRouter()

const submitting = ref(false)
const recycleList = ref([])
const addressFormRef = ref(null)

const conditionMap = {
  new: '全新',
  like_new: '九成新',
  good: '良好',
  fair: '一般',
  poor: '较差'
}

const addressForm = reactive({
  name: '',
  phone: '',
  address: ''
})

const addressRules = {
  name: [
    { required: true, message: '请输入收货人姓名', trigger: 'blur' }
  ],
  phone: [
    { required: true, message: '请输入联系电话', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }
  ],
  address: [
    { required: true, message: '请输入详细地址', trigger: 'blur' }
  ]
}

const totalRecyclePrice = computed(() => {
  return recycleList.value.reduce((sum, item) => sum + (item.estimated_price || 0), 0).toFixed(2)
})

const totalPoints = computed(() => {
  return Math.floor(parseFloat(totalRecyclePrice.value) * 10)
})

const loadRecycleList = () => {
  const savedList = localStorage.getItem('recycleList')
  if (savedList) {
    recycleList.value = JSON.parse(savedList)
  }
}

const removeBook = (index) => {
  recycleList.value.splice(index, 1)
  localStorage.setItem('recycleList', JSON.stringify(recycleList.value))
  ElMessage.success('已移除')
}

const goToScan = () => {
  router.push('/scan')
}

const submitOrder = async () => {
  const valid = await addressFormRef.value.validate().catch(() => false)
  if (!valid) return

  if (recycleList.value.length === 0) {
    ElMessage.warning('请添加要回收的书籍')
    return
  }

  const hasValidBook = recycleList.value.some(item => {
    return (item.isbn && item.estimated_price > 0) || (item.id && item.estimated_price > 0)
  })

  if (!hasValidBook) {
    ElMessage.warning('没有有效的书籍信息，请检查书籍列表')
    return
  }

  submitting.value = true
  try {
    const orderData = {
      books: recycleList.value.map(item => ({
        book_id: item.id || null,
        isbn: item.isbn || '',
        title: item.title || '',
        author: item.author || '',
        publisher: item.publisher || '',
        publish_date: item.publish_date || '',
        category: item.category || '',
        original_price: item.original_price || 0,
        estimated_price: item.estimated_price || 0,
        condition: item.condition || 'good'
      })),
      shipping_address: `${addressForm.name} ${addressForm.phone} ${addressForm.address}`
    }

    const response = await createRecycleOrder(orderData)
    
    ElMessage.success('回收订单提交成功')
    localStorage.removeItem('recycleList')
    recycleList.value = []
    router.push('/orders')
  } catch (error) {
    console.error('提交订单失败:', error)
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  loadRecycleList()
})
</script>

<style scoped>
.recycle-container {
  max-width: 1000px;
  margin: 0 auto;
}

.card-title {
  font-size: 18px;
  font-weight: bold;
}

.alert-info {
  margin-bottom: 30px;
}

.alert-info p {
  margin: 5px 0;
}

.recycle-list-section {
  margin-bottom: 30px;
}

.recycle-list-section h3 {
  margin-bottom: 15px;
  color: #333;
}

.summary-section {
  margin-bottom: 30px;
}

.summary-content {
  background: #f5f7fa;
  padding: 20px;
  border-radius: 5px;
}

.summary-row {
  display: flex;
  margin-bottom: 15px;
  font-size: 16px;
}

.summary-row:last-child {
  margin-bottom: 0;
}

.summary-label {
  width: 150px;
  color: #666;
}

.summary-value {
  color: #333;
}

.summary-value.highlight {
  font-size: 20px;
  font-weight: bold;
  color: #f56c6c;
}

.address-section {
  margin-bottom: 30px;
}

.action-section {
  text-align: center;
}

.empty-action {
  text-align: center;
  padding: 40px;
}
</style>
