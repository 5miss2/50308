<template>
  <Layout>
    <div class="orders-container">
      <el-card>
        <template #header>
          <div class="card-header">
            <span class="card-title">订单管理</span>
            <el-tabs v-model="activeTab" @tab-change="handleTabChange" style="margin-left: 30px;">
              <el-tab-pane label="全部订单" name="all" />
              <el-tab-pane label="回收订单" name="recycle" />
              <el-tab-pane label="购买订单" name="purchase" />
            </el-tabs>
          </div>
        </template>

        <div class="filter-section">
          <el-form :model="filterForm" inline>
            <el-form-item label="订单状态">
              <el-select v-model="filterForm.status" placeholder="全部状态" clearable @change="handleFilter">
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
              <el-button type="primary" @click="loadOrders">搜索</el-button>
              <el-button @click="resetFilter">重置</el-button>
            </el-form-item>
          </el-form>
        </div>

        <div class="orders-list" v-loading="loading">
          <div
            class="order-item"
            v-for="order in orders"
            :key="order.id"
            @click="router.push(`/orders/${order.id}`)"
          >
            <div class="order-header">
              <span class="order-number">订单号：{{ order.order_number }}</span>
              <span class="order-time">{{ formatDate(order.created_at) }}</span>
              <el-tag :type="getOrderStatusType(order.status)">
                {{ getOrderStatusText(order.status) }}
              </el-tag>
              <el-tag :type="order.order_type === 'recycle' ? 'warning' : 'success'">
                {{ order.order_type === 'recycle' ? '回收订单' : '购买订单' }}
              </el-tag>
            </div>
            <div class="order-content">
              <div class="order-books">
                <div
                  class="book-item"
                  v-for="(item, index) in order.items"
                  :key="item.id"
                  v-if="index < 3"
                >
                  <img
                    :src="item.book?.cover_image || '/placeholder-book.png'"
                    class="book-cover"
                  />
                  <div class="book-info">
                    <div class="book-title">{{ item.book?.title }}</div>
                    <div class="book-price">¥{{ item.price }}</div>
                  </div>
                </div>
                <div class="more-books" v-if="order.items_count > 3">
                  等{{ order.items_count }}本书
                </div>
              </div>
              <div class="order-summary">
                <div class="summary-row">
                  <span class="summary-label">订单金额：</span>
                  <span class="summary-value">¥{{ order.total_amount }}</span>
                </div>
                <div class="summary-row" v-if="order.points_used > 0">
                  <span class="summary-label">积分抵扣：</span>
                  <span class="summary-value">-{{ order.points_used }}积分</span>
                </div>
                <div class="summary-row total">
                  <span class="summary-label">实付金额：</span>
                  <span class="summary-value">¥{{ order.final_amount }}</span>
                </div>
              </div>
            </div>
          </div>

          <el-empty v-if="!loading && orders.length === 0" description="暂无订单" />
        </div>

        <div class="pagination-section" v-if="total > 0">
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
    </div>
  </Layout>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getOrders } from '@/api/orders'
import Layout from '@/components/Layout.vue'

const router = useRouter()

const loading = ref(false)
const orders = ref([])
const total = ref(0)
const activeTab = ref('all')

const filterForm = reactive({
  page: 1,
  per_page: 10,
  order_type: '',
  status: ''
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

const getOrderStatusText = (status) => {
  return orderStatusMap[status] || status
}

const getOrderStatusType = (status) => {
  return orderStatusTypeMap[status] || 'info'
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

const loadOrders = async () => {
  loading.value = true
  try {
    const params = {
      page: filterForm.page,
      per_page: filterForm.per_page
    }
    if (filterForm.order_type) {
      params.order_type = filterForm.order_type
    }
    if (filterForm.status) {
      params.status = filterForm.status
    }

    const response = await getOrders(params)
    orders.value = response.data.orders
    total.value = response.data.total
  } catch (error) {
    console.error('加载订单失败:', error)
  } finally {
    loading.value = false
  }
}

const handleTabChange = (tab) => {
  filterForm.page = 1
  if (tab === 'all') {
    filterForm.order_type = ''
  } else {
    filterForm.order_type = tab
  }
  loadOrders()
}

const handleFilter = () => {
  filterForm.page = 1
  loadOrders()
}

const resetFilter = () => {
  filterForm.page = 1
  filterForm.per_page = 10
  filterForm.status = ''
  loadOrders()
}

onMounted(() => {
  loadOrders()
})
</script>

<style scoped>
.orders-container {
  max-width: 1200px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  align-items: center;
}

.card-title {
  font-size: 18px;
  font-weight: bold;
}

.filter-section {
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid #eee;
}

.orders-list {
  margin-top: 20px;
}

.order-item {
  border: 1px solid #e4e7ed;
  border-radius: 5px;
  margin-bottom: 20px;
  cursor: pointer;
  transition: all 0.3s;
}

.order-item:hover {
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.order-header {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px 20px;
  background: #f5f7fa;
  border-bottom: 1px solid #e4e7ed;
}

.order-number {
  font-weight: bold;
  color: #333;
}

.order-time {
  color: #999;
  font-size: 14px;
}

.order-content {
  display: flex;
  justify-content: space-between;
  padding: 20px;
}

.order-books {
  display: flex;
  flex: 1;
  gap: 15px;
  flex-wrap: wrap;
}

.book-item {
  display: flex;
  gap: 10px;
  width: 200px;
}

.book-cover {
  width: 60px;
  height: 80px;
  object-fit: cover;
  border-radius: 3px;
}

.book-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.book-title {
  font-size: 14px;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.book-price {
  font-size: 14px;
  color: #f56c6c;
  font-weight: bold;
}

.more-books {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 60px;
  height: 80px;
  background: #f5f7fa;
  border-radius: 3px;
  font-size: 12px;
  color: #999;
}

.order-summary {
  min-width: 150px;
  text-align: right;
}

.summary-row {
  margin-bottom: 10px;
}

.summary-row.total {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #eee;
}

.summary-label {
  color: #666;
}

.summary-value {
  color: #333;
  font-weight: bold;
}

.summary-row.total .summary-value {
  font-size: 18px;
  color: #f56c6c;
}

.pagination-section {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}
</style>
