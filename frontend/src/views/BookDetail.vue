<template>
  <Layout>
    <div class="book-detail-container" v-loading="loading">
      <el-card v-if="book">
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/books' }">书籍商城</el-breadcrumb-item>
          <el-breadcrumb-item>{{ book.title }}</el-breadcrumb-item>
        </el-breadcrumb>

        <el-row :gutter="30">
          <el-col :span="8">
            <el-image
              :src="book.cover_image || '/placeholder-book.png'"
              :preview-src-list="[book.cover_image || '/placeholder-book.png']"
              fit="cover"
              class="book-cover"
            />
          </el-col>
          <el-col :span="16">
            <h1 class="book-title">{{ book.title }}</h1>
            <div class="book-meta">
              <span class="meta-item">
                <el-icon><User /></el-icon>
                作者：{{ book.author || '未知' }}
              </span>
              <span class="meta-item">
                <el-icon><OfficeBuilding /></el-icon>
                出版社：{{ book.publisher || '未知' }}
              </span>
              <span class="meta-item">
                <el-icon><Calendar /></el-icon>
                出版日期：{{ book.publish_date || '未知' }}
              </span>
              <span class="meta-item">
                <el-icon><Collection /></el-icon>
                分类：{{ book.category || '未分类' }}
              </span>
            </div>

            <el-divider />

            <div class="price-section" v-if="book.price_info">
              <div class="price-row">
                <span class="price-label">原价：</span>
                <span class="original-price">¥{{ book.price_info.original_price }}</span>
              </div>
              <div class="price-row">
                <span class="price-label">现价：</span>
                <span class="current-price">¥{{ book.price_info.final_price || book.price_info.estimated_price }}</span>
              </div>
              <div class="price-row" v-if="book.price_info.quality_condition">
                <span class="price-label">品相：</span>
                <el-tag :type="getConditionTagType(book.price_info.quality_condition)">
                  {{ getConditionText(book.price_info.quality_condition) }}
                </el-tag>
              </div>
            </div>

            <el-divider />

            <div class="action-section">
              <el-button type="primary" size="large" @click="addToCart">
                <el-icon><ShoppingCart /></el-icon>
                加入购物车
              </el-button>
              <el-button size="large" @click="buyNow">
                <el-icon><Money /></el-icon>
                立即购买
              </el-button>
            </div>
          </el-col>
        </el-row>

        <el-divider />

        <div class="description-section">
          <h3>内容简介</h3>
          <p v-if="book.description">{{ book.description }}</p>
          <p v-else class="no-desc">暂无内容简介</p>
        </div>

        <el-divider />

        <div class="quality-section" v-if="book.quality_checks && book.quality_checks.length > 0">
          <h3>质检记录</h3>
          <el-table :data="book.quality_checks" style="width: 100%">
            <el-table-column prop="check_date" label="质检日期" width="180">
              <template #default="{ row }">
                {{ formatDate(row.check_date) }}
              </template>
            </el-table-column>
            <el-table-column prop="condition" label="品相" width="100">
              <template #default="{ row }">
                {{ getConditionText(row.condition) }}
              </template>
            </el-table-column>
            <el-table-column prop="is_passed" label="质检结果" width="100">
              <template #default="{ row }">
                <el-tag :type="row.is_passed ? 'success' : 'danger'">
                  {{ row.is_passed ? '通过' : '未通过' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="notes" label="备注" />
          </el-table>
        </div>
      </el-card>
    </div>
  </Layout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getBook } from '@/api/books'
import Layout from '@/components/Layout.vue'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const book = ref(null)
const cart = ref([])

const conditionMap = {
  new: '全新',
  like_new: '九成新',
  good: '良好',
  fair: '一般',
  poor: '较差'
}

const loadBook = async () => {
  const bookId = route.params.id
  if (!bookId) return

  loading.value = true
  try {
    const response = await getBook(bookId)
    book.value = response.data
  } catch (error) {
    console.error('加载书籍详情失败:', error)
  } finally {
    loading.value = false
  }
}

const getConditionText = (condition) => {
  return conditionMap[condition] || condition
}

const getConditionTagType = (condition) => {
  const typeMap = {
    new: 'success',
    like_new: 'success',
    good: 'warning',
    fair: 'info',
    poor: 'danger'
  }
  return typeMap[condition] || 'info'
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

const addToCart = () => {
  if (!book.value) return

  const existingCart = JSON.parse(localStorage.getItem('cart') || '[]')
  const existingItem = existingCart.find(item => item.book_id === book.value.id)

  if (existingItem) {
    ElMessage.warning('该书籍已在购物车中')
    return
  }

  const cartItem = {
    book_id: book.value.id,
    title: book.value.title,
    cover_image: book.value.cover_image,
    price: book.value.price_info?.final_price || book.value.price_info?.estimated_price || 0,
    quantity: 1
  }

  existingCart.push(cartItem)
  localStorage.setItem('cart', JSON.stringify(existingCart))
  
  ElMessage.success('已加入购物车')
}

const buyNow = () => {
  if (!book.value) return

  const purchaseList = [{
    book_id: book.value.id,
    title: book.value.title,
    price: book.value.price_info?.final_price || book.value.price_info?.estimated_price || 0
  }]

  localStorage.setItem('purchaseList', JSON.stringify(purchaseList))
  router.push('/orders')
}

onMounted(() => {
  loadBook()
})
</script>

<style scoped>
.book-detail-container {
  max-width: 1200px;
  margin: 0 auto;
}

.breadcrumb {
  margin-bottom: 20px;
}

.book-cover {
  width: 100%;
  height: 350px;
  border-radius: 5px;
}

.book-title {
  font-size: 24px;
  font-weight: bold;
  color: #333;
  margin-bottom: 20px;
}

.book-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 5px;
  color: #666;
  font-size: 14px;
}

.price-section {
  background: #f5f7fa;
  padding: 20px;
  border-radius: 5px;
}

.price-row {
  display: flex;
  align-items: center;
  margin-bottom: 15px;
}

.price-row:last-child {
  margin-bottom: 0;
}

.price-label {
  width: 80px;
  color: #666;
}

.original-price {
  color: #999;
  text-decoration: line-through;
  font-size: 16px;
}

.current-price {
  font-size: 28px;
  font-weight: bold;
  color: #f56c6c;
}

.action-section {
  display: flex;
  gap: 20px;
}

.description-section h3 {
  margin-bottom: 15px;
  color: #333;
}

.description-section p {
  color: #666;
  line-height: 1.8;
  text-indent: 2em;
}

.no-desc {
  color: #999 !important;
  font-style: italic;
}

.quality-section h3 {
  margin-bottom: 15px;
  color: #333;
}
</style>
