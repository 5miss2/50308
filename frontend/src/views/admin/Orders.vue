<template>
  <div class="admin-orders-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="card-title">订单管理</span>
          <el-row :gutter="20">
            <el-col :span="6">
              <el-statistic title="总订单数" :value="stats.total_orders || 0" />
            </el-col>
            <el-col :span="6">
              <el-statistic title="回收订单" :value="stats.recycle_orders || 0" />
            </el-col>
            <el-col :span="6">
              <el-statistic title="购买订单" :value="stats.purchase_orders || 0" />
            </el-col>
            <el-col :span="6">
              <el-statistic title="待处理" :value="stats.pending_orders || 0" />
            </el-col>
          </el-row>
        </div>
      </template>

      <div class="filter-section">
        <el-form :model="filterForm" inline>
          <el-form-item label="订单类型">
            <el-select v-model="filterForm.order_type" placeholder="全部类型" clearable @change="handleFilter">
              <el-option label="回收订单" value="recycle" />
              <el-option label="购买订单" value="purchase" />
            </el-select>
          </el-form-item>
          <el-form-item label="订单状态">
            <el-select v-model="filterForm.status" placeholder="全部状态" clearable @change="handleFilter">
              <el-option label="待确认" value="pending" />
              <el-option label="已确认" value="confirmed" />
              <el-option label="处理中" value="processing" />
              <el-option label="已发货" value="shipped" />
              <el-option label="已完成" value="completed" />
              <el-option label="已取消" value="cancelled" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="loadOrders">搜索</el-button>
            <el-button @click="resetFilter">重置</el-button>
          </el-form-item>
        </el-form>
      </div>

      <el-table :data="orders" style="width: 100%" v-loading="loading">
        <el-table-column prop="order_number" label="订单号" width="200" />
        <el-table-column prop="order_type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="row.order_type === 'recycle' ? 'warning' : 'success'">
              {{ row.order_type === 'recycle' ? '回收' : '购买' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="商品数量" width="100">
          <template #default="{ row }">
            {{ row.items_count || 0 }}件
          </template>
        </el-table-column>
        <el-table-column prop="total_amount" label="订单金额" width="120">
          <template #default="{ row }">
            <span class="price">¥{{ row.total_amount }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="final_amount" label="实付金额" width="120">
          <template #default="{ row }">
            <span class="price">¥{{ row.final_amount }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="viewOrder(row)">详情</el-button>
            <el-button type="primary" link @click="showStatusDialog(row)">更新状态</el-button>
            <el-button type="primary" link @click="showShippingDialog(row)" v-if="row.status !== 'completed'">
              物流
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-section">
        <el-pagination
          v-model:current-page="filterForm.page"
          v-model:page-size="filterForm.per_page"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadOrders"
          @current-change="loadOrders"
        />
      </div>
    </el-card>

    <el-dialog v-model="showStatusDialogVisible" title="更新订单状态" width="500px">
      <el-form :model="statusForm" label-width="100px">
        <el-form-item label="当前状态">
          <el-tag :type="getStatusType(currentOrder?.status)">
            {{ getStatusText(currentOrder?.status) }}
          </el-tag>
        </el-form-item>
        <el-form-item label="新状态" prop="status">
          <el-select v-model="statusForm.status" placeholder="请选择状态" style="width: 100%;">
            <el-option label="待确认" value="pending" />
            <el-option label="已确认" value="confirmed" />
            <el-option label="处理中" value="processing" />
            <el-option label="已发货" value="shipped" />
            <el-option label="已送达" value="delivered" />
            <el-option label="已完成" value="completed" />
            <el-option label="已取消" value="cancelled" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showStatusDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="updatingStatus" @click="updateStatus">
          确认更新
        </el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showShippingDialogVisible" title="更新物流信息" width="500px">
      <el-form :model="shippingForm" label-width="100px">
        <el-form-item label="物流公司" prop="shipping_company">
          <el-input v-model="shippingForm.shipping_company" placeholder="请输入物流公司" />
        </el-form-item>
        <el-form-item label="运单号码" prop="tracking_number">
          <el-input v-model="shippingForm.tracking_number" placeholder="请输入运单号码" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showShippingDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="updatingShipping" @click="updateShipping">
          确认更新
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getOrders, getOrderStats, updateOrderStatus, updateShippingInfo } from '@/api/orders'

const router = useRouter()

const loading = ref(false)
const updatingStatus = ref(false)
const updatingShipping = ref(false)
const orders = ref([])
const total = ref(0)
const stats = ref({})
const currentOrder = ref(null)
const showStatusDialogVisible = ref(false)
const showShippingDialogVisible = ref(false)

const filterForm = reactive({
  page: 1,
  per_page: 10,
  order_type: '',
  status: ''
})

const statusForm = reactive({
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

const getStatusText = (status) => {
  return orderStatusMap[status] || status
}

const getStatusType = (status) => {
  return orderStatusTypeMap[status] || 'info'
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

const loadStats = async () => {
  try {
    const response = await getOrderStats()
    stats.value = response.data
  } catch (error) {
    console.error('加载统计失败:', error)
  }
}

const loadOrders = async () => {
  loading.value = true
  try {
    const params = {
      page: filterForm.page,
      per_page: filterForm.per_page
    }
    if (filterForm.order_type) params.order_type = filterForm.order_type
    if (filterForm.status) params.status = filterForm.status

    const response = await getOrders(params)
    orders.value = response.data.orders
    total.value = response.data.total
  } catch (error) {
    console.error('加载订单失败:', error)
  } finally {
    loading.value = false
  }
}

const handleFilter = () => {
  filterForm.page = 1
  loadOrders()
}

const resetFilter = () => {
  filterForm.page = 1
  filterForm.per_page = 10
  filterForm.order_type = ''
  filterForm.status = ''
  loadOrders()
}

const viewOrder = (row) => {
  router.push(`/orders/${row.id}`)
}

const showStatusDialog = (row) => {
  currentOrder.value = row
  statusForm.status = row.status
  showStatusDialogVisible.value = true
}

const showShippingDialog = (row) => {
  currentOrder.value = row
  shippingForm.shipping_company = row.shipping_company || ''
  shippingForm.tracking_number = row.tracking_number || ''
  showShippingDialogVisible.value = true
}

const updateStatus = async () => {
  if (!statusForm.status) {
    ElMessage.warning('请选择状态')
    return
  }

  updatingStatus.value = true
  try {
    await updateOrderStatus(currentOrder.value.id, statusForm.status)
    ElMessage.success('状态更新成功')
    showStatusDialogVisible.value = false
    loadOrders()
  } catch (error) {
    console.error('更新状态失败:', error)
  } finally {
    updatingStatus.value = false
  }
}

const updateShipping = async () => {
  updatingShipping.value = true
  try {
    await updateShippingInfo(currentOrder.value.id, {
      shipping_company: shippingForm.shipping_company,
      tracking_number: shippingForm.tracking_number
    })
    ElMessage.success('物流信息更新成功')
    showShippingDialogVisible.value = false
    loadOrders()
  } catch (error) {
    console.error('更新物流信息失败:', error)
  } finally {
    updatingShipping.value = false
  }
}

onMounted(() => {
  loadStats()
  loadOrders()
})
</script>

<style scoped>
.admin-orders-container {
  max-width: 100%;
}

.card-header {
  margin-bottom: 20px;
}

.card-title {
  font-size: 16px;
  font-weight: bold;
  display: block;
  margin-bottom: 20px;
}

.filter-section {
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid #eee;
}

.price {
  color: #f56c6c;
  font-weight: bold;
}

.pagination-section {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}
</style>
