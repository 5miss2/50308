<template>
  <Layout>
    <div class="order-detail-container" v-loading="loading">
      <el-card v-if="order">
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/orders' }">订单管理</el-breadcrumb-item>
          <el-breadcrumb-item>订单详情</el-breadcrumb-item>
        </el-breadcrumb>

        <div class="order-status-section">
          <el-steps :active="getCurrentStep(order.status)" align-center>
            <el-step title="待确认" />
            <el-step title="已确认" />
            <el-step title="处理中" />
            <el-step title="已发货" />
            <el-step title="已完成" />
          </el-steps>
          <div class="status-info">
            <el-tag :type="getOrderStatusType(order.status)" size="large">
              {{ getOrderStatusText(order.status) }}
            </el-tag>
            <span class="order-type">
              {{ order.order_type === 'recycle' ? '回收订单' : '购买订单' }}
            </span>
          </div>
        </div>

        <el-divider />

        <div class="order-info-section">
          <h3>订单信息</h3>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="订单号">{{ order.order_number }}</el-descriptions-item>
            <el-descriptions-item label="下单时间">{{ formatDate(order.created_at) }}</el-descriptions-item>
            <el-descriptions-item label="订单类型">
              {{ order.order_type === 'recycle' ? '回收订单' : '购买订单' }}
            </el-descriptions-item>
            <el-descriptions-item label="更新时间">{{ formatDate(order.updated_at) }}</el-descriptions-item>
          </el-descriptions>
        </div>

        <el-divider />

        <div class="shipping-section" v-if="order.shipping_address">
          <h3>收货地址</h3>
          <el-card class="address-card">
            <p>{{ order.shipping_address }}</p>
          </el-card>
        </div>

        <div class="shipping-section" v-if="order.shipping_company || order.tracking_number">
          <h3>物流信息</h3>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="物流公司">{{ order.shipping_company || '暂无' }}</el-descriptions-item>
            <el-descriptions-item label="运单号码">{{ order.tracking_number || '暂无' }}</el-descriptions-item>
          </el-descriptions>
        </div>

        <el-divider />

        <div class="books-section">
          <h3>订单商品</h3>
          <el-table :data="order.items" style="width: 100%">
            <el-table-column label="书籍信息" min-width="300">
              <template #default="{ row }">
                <div class="book-info-cell">
                  <img
                    :src="row.book?.cover_image || '/placeholder-book.png'"
                    class="book-cover"
                  />
                  <div class="book-detail">
                    <div class="book-title">{{ row.book?.title }}</div>
                    <div class="book-meta">
                      <span>作者：{{ row.book?.author || '未知' }}</span>
                      <span>ISBN：{{ row.book?.isbn }}</span>
                    </div>
                  </div>
                </div>
              </template>
            </el-table-column>
            <el-table-column label="单价" width="120">
              <template #default="{ row }">
                <span class="price">¥{{ row.price }}</span>
              </template>
            </el-table-column>
            <el-table-column label="数量" width="80">
              <template #default="{ row }">
                {{ row.quantity }}
              </template>
            </el-table-column>
            <el-table-column label="小计" width="120">
              <template #default="{ row }">
                <span class="price">¥{{ (row.price * row.quantity).toFixed(2) }}</span>
              </template>
            </el-table-column>
          </el-table>
        </div>

        <el-divider />

        <div class="price-section">
          <h3>订单金额</h3>
          <el-card class="price-card">
            <div class="price-row">
              <span class="price-label">商品总额：</span>
              <span class="price-value">¥{{ order.total_amount }}</span>
            </div>
            <div class="price-row" v-if="order.points_used > 0">
              <span class="price-label">积分抵扣：</span>
              <span class="price-value deduction">-{{ order.points_used }}积分 (¥{{ (order.points_used * 0.01).toFixed(2) }})</span>
            </div>
            <div class="price-row total">
              <span class="price-label">实付金额：</span>
              <span class="price-value">¥{{ order.final_amount }}</span>
            </div>
          </el-card>
        </div>

        <div class="action-section" v-if="userStore.isAdmin">
          <el-divider />
          <h3>操作</h3>
          <el-form :model="actionForm" inline>
            <el-form-item label="更新状态">
              <el-select v-model="actionForm.status" placeholder="选择状态">
                <el-option label="待确认" value="pending" />
                <el-option label="已确认" value="confirmed" />
                <el-option label="处理中" value="processing" />
                <el-option label="已发货" value="shipped" />
                <el-option label="已送达" value="delivered" />
                <el-option label="已完成" value="completed" />
                <el-option label="已取消" value="cancelled" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="updating" @click="updateStatus">
                更新状态
              </el-button>
            </el-form-item>
          </el-form>

          <el-divider />
          <h3>物流信息</h3>
          <el-form :model="shippingForm" inline>
            <el-form-item label="物流公司">
              <el-input v-model="shippingForm.shipping_company" placeholder="请输入物流公司" />
            </el-form-item>
            <el-form-item label="运单号码">
              <el-input v-model="shippingForm.tracking_number" placeholder="请输入运单号码" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="updatingShipping" @click="updateShipping">
                更新物流
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-card>
    </div>
  </Layout>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getOrder, updateOrderStatus, updateShippingInfo } from '@/api/orders'
import { useUserStore } from '@/stores/user'
import Layout from '@/components/Layout.vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const updating = ref(false)
const updatingShipping = ref(false)
const order = ref(null)

const actionForm = reactive({
  status: ''
})

const shippingForm = reactive({
  shipping_company: '',
  tracking_number: ''
})

const orderStatusMap = {
  pending: '待确认',
  confirmed: '已确认',
  processing: '处理中',
  shipped: '已发货',
  delivered: '已送达',
  completed: '已完成',
  cancelled: '已取消'
}

const orderStatusTypeMap = {
  pending: 'warning',
  confirmed: 'primary',
  processing: 'info',
  shipped: 'warning',
  delivered: 'success',
  completed: 'success',
  cancelled: 'danger'
}

const stepMap = {
  pending: 0,
  confirmed: 1,
  processing: 2,
  shipped: 3,
  delivered: 4,
  completed: 4,
  cancelled: -1
}

const getOrderStatusText = (status) => {
  return orderStatusMap[status] || status
}

const getOrderStatusType = (status) => {
  return orderStatusTypeMap[status] || 'info'
}

const getCurrentStep = (status) => {
  return stepMap[status] || 0
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

const loadOrder = async () => {
  const orderId = route.params.id
  if (!orderId) return

  loading.value = true
  try {
    const response = await getOrder(orderId)
    order.value = response.data
    actionForm.status = response.data.status
    shippingForm.shipping_company = response.data.shipping_company || ''
    shippingForm.tracking_number = response.data.tracking_number || ''
  } catch (error) {
    console.error('加载订单详情失败:', error)
  } finally {
    loading.value = false
  }
}

const updateStatus = async () => {
  if (!actionForm.status) {
    ElMessage.warning('请选择状态')
    return
  }

  updating.value = true
  try {
    await updateOrderStatus(order.value.id, actionForm.status)
    ElMessage.success('状态更新成功')
    loadOrder()
  } catch (error) {
    console.error('更新状态失败:', error)
  } finally {
    updating.value = false
  }
}

const updateShipping = async () => {
  updatingShipping.value = true
  try {
    await updateShippingInfo(order.value.id, {
      shipping_company: shippingForm.shipping_company,
      tracking_number: shippingForm.tracking_number
    })
    ElMessage.success('物流信息更新成功')
    loadOrder()
  } catch (error) {
    console.error('更新物流信息失败:', error)
  } finally {
    updatingShipping.value = false
  }
}

onMounted(() => {
  loadOrder()
})
</script>

<style scoped>
.order-detail-container {
  max-width: 1200px;
  margin: 0 auto;
}

.breadcrumb {
  margin-bottom: 20px;
}

.order-status-section {
  text-align: center;
  padding: 20px;
}

.status-info {
  margin-top: 20px;
  display: flex;
  justify-content: center;
  gap: 20px;
  align-items: center;
}

.order-type {
  font-size: 16px;
  color: #666;
}

.order-info-section,
.shipping-section,
.books-section,
.price-section,
.action-section {
  margin-bottom: 20px;
}

.order-info-section h3,
.shipping-section h3,
.books-section h3,
.price-section h3,
.action-section h3 {
  margin-bottom: 15px;
  color: #333;
  font-size: 16px;
}

.address-card {
  background: #f5f7fa;
}

.address-card p {
  margin: 0;
  color: #333;
  line-height: 1.6;
}

.book-info-cell {
  display: flex;
  gap: 15px;
}

.book-cover {
  width: 80px;
  height: 100px;
  object-fit: cover;
  border-radius: 3px;
}

.book-detail {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.book-title {
  font-size: 14px;
  font-weight: bold;
  color: #333;
  margin-bottom: 10px;
}

.book-meta {
  display: flex;
  flex-direction: column;
  gap: 5px;
  font-size: 12px;
  color: #999;
}

.price {
  color: #f56c6c;
  font-weight: bold;
}

.price-card {
  background: #f5f7fa;
  padding: 20px;
}

.price-row {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 15px;
}

.price-row:last-child {
  margin-bottom: 0;
}

.price-row.total {
  padding-top: 15px;
  border-top: 1px solid #ddd;
}

.price-label {
  width: 120px;
  text-align: right;
  color: #666;
}

.price-value {
  min-width: 150px;
  text-align: right;
  color: #333;
}

.price-row.total .price-label {
  font-size: 16px;
  font-weight: bold;
}

.price-row.total .price-value {
  font-size: 20px;
  font-weight: bold;
  color: #f56c6c;
}

.price-value.deduction {
  color: #67c23a;
}
</style>
