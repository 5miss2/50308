<template>
  <Layout>
    <div class="home-container">
      <div class="welcome-section">
        <h1>欢迎使用二手书回收流转系统</h1>
        <p>让闲置书籍流转起来，传递知识，创造价值</p>
      </div>

      <div class="stats-section">
        <el-row :gutter="20">
          <el-col :span="6">
            <el-card class="stat-card">
              <div class="stat-icon books-icon">
                <el-icon><Reading /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ stats.totalBooks || 0 }}</div>
                <div class="stat-label">可购书籍</div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card class="stat-card">
              <div class="stat-icon orders-icon">
                <el-icon><Document /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ userStats.total_orders || 0 }}</div>
                <div class="stat-label">我的订单</div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card class="stat-card">
              <div class="stat-icon points-icon">
                <el-icon><Coin /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ userStats.points || 0 }}</div>
                <div class="stat-label">可用积分</div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card class="stat-card">
              <div class="stat-icon recycle-icon">
                <el-icon><Refund /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ userStats.recycle_orders || 0 }}</div>
                <div class="stat-label">回收书籍</div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <div class="quick-actions">
        <h3>快捷操作</h3>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-card class="action-card" @click="router.push('/scan')">
              <el-icon class="action-icon"><Scan /></el-icon>
              <div class="action-title">扫码估价</div>
              <div class="action-desc">扫描书籍ISBN快速估价</div>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card class="action-card" @click="router.push('/books')">
              <el-icon class="action-icon"><ShoppingCart /></el-icon>
              <div class="action-title">书籍商城</div>
              <div class="action-desc">浏览购买二手书籍</div>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card class="action-card" @click="router.push('/recycle')">
              <el-icon class="action-icon"><Refund /></el-icon>
              <div class="action-title">回收下单</div>
              <div class="action-desc">提交闲置书籍回收申请</div>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <div class="recent-books">
        <h3>最新上架</h3>
        <el-row :gutter="20">
          <el-col :span="6" v-for="book in recentBooks" :key="book.id">
            <el-card class="book-card" @click="router.push(`/books/${book.id}`)">
              <img :src="book.cover_image || '/placeholder-book.png'" class="book-cover" />
              <div class="book-info">
                <div class="book-title">{{ book.title }}</div>
                <div class="book-author">{{ book.author }}</div>
                <div class="book-price">
                  <span class="current-price">¥{{ book.price }}</span>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </div>
  </Layout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { getBooks } from '@/api/books'
import { getUserStats } from '@/api/users'
import Layout from '@/components/Layout.vue'

const router = useRouter()
const userStore = useUserStore()

const stats = ref({
  totalBooks: 0
})

const userStats = ref({
  total_orders: 0,
  points: 0,
  recycle_orders: 0
})

const recentBooks = ref([])

const loadData = async () => {
  try {
    const booksResponse = await getBooks({ page: 1, per_page: 8, status: 'available' })
    recentBooks.value = booksResponse.data.books
    stats.value.totalBooks = booksResponse.data.total

    if (userStore.isLoggedIn) {
      const statsResponse = await getUserStats()
      userStats.value = statsResponse.data
    }
  } catch (error) {
    console.error('加载数据失败:', error)
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.home-container {
  max-width: 1200px;
  margin: 0 auto;
}

.welcome-section {
  text-align: center;
  padding: 40px 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border-radius: 10px;
  margin-bottom: 30px;
}

.welcome-section h1 {
  font-size: 32px;
  margin-bottom: 10px;
}

.welcome-section p {
  font-size: 16px;
  opacity: 0.9;
}

.stats-section {
  margin-bottom: 30px;
}

.stat-card {
  display: flex;
  align-items: center;
  padding: 20px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 30px;
  margin-right: 20px;
}

.books-icon {
  background-color: #e6f7ff;
  color: #1890ff;
}

.orders-icon {
  background-color: #f6ffed;
  color: #52c41a;
}

.points-icon {
  background-color: #fffbe6;
  color: #faad14;
}

.recycle-icon {
  background-color: #fff1f0;
  color: #f5222d;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #333;
}

.stat-label {
  font-size: 14px;
  color: #999;
  margin-top: 5px;
}

.quick-actions {
  margin-bottom: 30px;
}

.quick-actions h3 {
  margin-bottom: 20px;
  font-size: 20px;
  color: #333;
}

.action-card {
  text-align: center;
  padding: 30px 20px;
  cursor: pointer;
  transition: all 0.3s;
}

.action-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
}

.action-icon {
  font-size: 48px;
  color: #409eff;
  margin-bottom: 15px;
}

.action-title {
  font-size: 18px;
  font-weight: bold;
  color: #333;
  margin-bottom: 10px;
}

.action-desc {
  font-size: 14px;
  color: #999;
}

.recent-books h3 {
  margin-bottom: 20px;
  font-size: 20px;
  color: #333;
}

.book-card {
  cursor: pointer;
  transition: all 0.3s;
}

.book-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
}

.book-cover {
  width: 100%;
  height: 180px;
  object-fit: cover;
  border-radius: 5px;
}

.book-info {
  margin-top: 10px;
}

.book-title {
  font-size: 14px;
  font-weight: bold;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.book-author {
  font-size: 12px;
  color: #999;
  margin-top: 5px;
}

.book-price {
  margin-top: 10px;
}

.current-price {
  font-size: 18px;
  font-weight: bold;
  color: #f56c6c;
}
</style>
