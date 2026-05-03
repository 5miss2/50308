<template>
  <Layout>
    <div class="scan-container">
      <el-card class="scan-card">
        <template #header>
          <span class="card-title">扫码估价</span>
        </template>
        
        <div class="scan-content">
          <div class="isbn-input-section">
            <h3>输入ISBN码</h3>
            <el-form :model="isbnForm" inline>
              <el-form-item>
                <el-input
                  v-model="isbnForm.isbn"
                  placeholder="请输入书籍ISBN码"
                  size="large"
                  style="width: 300px;"
                />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" size="large" :loading="scanning" @click="handleScan">
                  扫码查询
                </el-button>
              </el-form-item>
            </el-form>
          </div>

          <div class="quick-isbn" v-if="!bookInfo">
            <h4>示例ISBN（测试用）：</h4>
            <div class="isbn-list">
              <el-tag v-for="isbn in sampleIsbns" :key="isbn" class="isbn-tag" @click="isbnForm.isbn = isbn">
                {{ isbn }}
              </el-tag>
            </div>
          </div>

          <div class="book-info-section" v-if="bookInfo">
            <el-divider>书籍信息</el-divider>
            <el-row :gutter="20">
              <el-col :span="8">
                <el-image
                  :src="bookInfo.cover_image || '/placeholder-book.png'"
                  :preview-src-list="[bookInfo.cover_image || '/placeholder-book.png']"
                  fit="cover"
                  class="book-cover"
                />
              </el-col>
              <el-col :span="16">
                <el-descriptions :column="2" border>
                  <el-descriptions-item label="书名">{{ bookInfo.title }}</el-descriptions-item>
                  <el-descriptions-item label="作者">{{ bookInfo.author || '未知' }}</el-descriptions-item>
                  <el-descriptions-item label="出版社">{{ bookInfo.publisher || '未知' }}</el-descriptions-item>
                  <el-descriptions-item label="出版日期">{{ bookInfo.publish_date || '未知' }}</el-descriptions-item>
                  <el-descriptions-item label="ISBN">{{ bookInfo.isbn }}</el-descriptions-item>
                  <el-descriptions-item label="分类">{{ bookInfo.category || '未分类' }}</el-descriptions-item>
                </el-descriptions>
                <div class="book-desc" v-if="bookInfo.description">
                  <h4>内容简介：</h4>
                  <p>{{ bookInfo.description }}</p>
                </div>
              </el-col>
            </el-row>
          </div>

          <div class="price-estimate-section" v-if="priceInfo || estimatedPrice">
            <el-divider>估价信息</el-divider>
            <el-card class="estimate-card">
              <el-form :model="estimateForm" label-width="120px">
                <el-form-item label="原价">
                  <el-input-number
                    v-model="estimateForm.original_price"
                    :min="0"
                    :precision="2"
                    size="large"
                    @change="calculateEstimate"
                  />
                  <span class="price-unit">元</span>
                </el-form-item>
                <el-form-item label="品相选择">
                  <el-select v-model="estimateForm.condition" size="large" @change="calculateEstimate">
                    <el-option label="全新" value="new" />
                    <el-option label="九成新" value="like_new" />
                    <el-option label="良好" value="good" />
                    <el-option label="一般" value="fair" />
                    <el-option label="较差" value="poor" />
                  </el-select>
                </el-form-item>
                <el-form-item label="预估回收价">
                  <div class="estimate-result">
                    <span class="estimate-price">¥{{ estimatedPrice || (priceInfo?.estimated_price || 0) }}</span>
                    <span class="estimate-tip">{{ estimateTip }}</span>
                  </div>
                </el-form-item>
              </el-form>
              <div class="action-buttons">
                <el-button type="primary" size="large" @click="addToRecycle">
                  加入回收列表
                </el-button>
                <el-button size="large" @click="resetScan">
                  重新查询
                </el-button>
              </div>
            </el-card>
          </div>

          <div class="recycle-cart" v-if="recycleList.length > 0">
            <el-divider>待回收书籍列表</el-divider>
            <el-table :data="recycleList" style="width: 100%">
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
                <template #default="{ row, $index }">
                  <el-button type="danger" link @click="removeFromRecycle($index)">
                    删除
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
            <div class="recycle-summary">
              <span>共 {{ recycleList.length }} 本书，预估总价：</span>
              <span class="total-price">¥{{ totalRecyclePrice }}</span>
              <el-button type="primary" size="large" @click="goToRecycleOrder">
                提交回收订单
              </el-button>
            </div>
          </div>
        </div>
      </el-card>
    </div>
  </Layout>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { scanBook, estimatePrice } from '@/api/books'
import Layout from '@/components/Layout.vue'

const router = useRouter()

const scanning = ref(false)
const bookInfo = ref(null)
const priceInfo = ref(null)
const estimatedPrice = ref(0)
const estimateTip = ref('')
const recycleList = ref([])

const sampleIsbns = ['9787111213826', '9787302122609', '9787111178540']

const conditionMap = {
  new: '全新',
  like_new: '九成新',
  good: '良好',
  fair: '一般',
  poor: '较差'
}

const isbnForm = reactive({
  isbn: ''
})

const estimateForm = reactive({
  original_price: 0,
  condition: 'good'
})

const totalRecyclePrice = computed(() => {
  return recycleList.value.reduce((sum, item) => sum + (item.estimated_price || 0), 0).toFixed(2)
})

const handleScan = async () => {
  if (!isbnForm.isbn) {
    ElMessage.warning('请输入ISBN码')
    return
  }

  scanning.value = true
  try {
    const response = await scanBook(isbnForm.isbn)
    if (response.data.exists) {
      bookInfo.value = response.data.book
      priceInfo.value = response.data.price
      estimateForm.original_price = response.data.price?.original_price || 0
      estimatedPrice.value = response.data.price?.estimated_price || 0
    } else {
      ElMessage.info('书籍未找到，请手动填写信息进行估价')
      bookInfo.value = {
        isbn: isbnForm.isbn,
        title: '未知书籍',
        author: '',
        publisher: '',
        publish_date: '',
        category: ''
      }
    }
  } catch (error) {
    console.error('扫码查询失败:', error)
  } finally {
    scanning.value = false
  }
}

const calculateEstimate = async () => {
  if (!estimateForm.original_price) {
    estimatedPrice.value = 0
    estimateTip.value = ''
    return
  }

  try {
    const response = await estimatePrice({
      isbn: isbnForm.isbn,
      original_price: estimateForm.original_price,
      condition: estimateForm.condition
    })
    estimatedPrice.value = response.data.estimated_price
    estimateTip.value = response.data.message
  } catch (error) {
    console.error('估价计算失败:', error)
  }
}

const addToRecycle = () => {
  if (!bookInfo.value) {
    ElMessage.warning('请先查询书籍信息')
    return
  }

  if (!estimateForm.original_price || !estimatedPrice.value) {
    ElMessage.warning('请先计算估价')
    return
  }

  const existingItem = recycleList.value.find(item => item.isbn === bookInfo.value.isbn)
  if (existingItem) {
    ElMessage.warning('该书籍已在回收列表中')
    return
  }

  recycleList.value.push({
    ...bookInfo.value,
    original_price: estimateForm.original_price,
    estimated_price: estimatedPrice.value,
    condition: estimateForm.condition
  })

  ElMessage.success('已加入回收列表')
}

const removeFromRecycle = (index) => {
  recycleList.value.splice(index, 1)
  ElMessage.success('已从回收列表移除')
}

const resetScan = () => {
  isbnForm.isbn = ''
  bookInfo.value = null
  priceInfo.value = null
  estimatedPrice.value = 0
  estimateTip.value = ''
  estimateForm.original_price = 0
  estimateForm.condition = 'good'
}

const goToRecycleOrder = () => {
  localStorage.setItem('recycleList', JSON.stringify(recycleList.value))
  router.push('/recycle')
}

watch(estimateForm, () => {
  calculateEstimate()
}, { deep: true })
</script>

<style scoped>
.scan-container {
  max-width: 1000px;
  margin: 0 auto;
}

.card-title {
  font-size: 18px;
  font-weight: bold;
}

.isbn-input-section {
  margin-bottom: 20px;
}

.isbn-input-section h3 {
  margin-bottom: 15px;
  color: #333;
}

.quick-isbn {
  margin-bottom: 20px;
}

.quick-isbn h4 {
  margin-bottom: 10px;
  color: #666;
}

.isbn-list {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.isbn-tag {
  cursor: pointer;
  font-size: 14px;
}

.isbn-tag:hover {
  transform: scale(1.05);
}

.book-info-section {
  margin-bottom: 20px;
}

.book-cover {
  width: 100%;
  height: 200px;
  border-radius: 5px;
}

.book-desc {
  margin-top: 15px;
}

.book-desc h4 {
  margin-bottom: 10px;
  color: #333;
}

.book-desc p {
  color: #666;
  line-height: 1.6;
}

.price-estimate-section {
  margin-bottom: 20px;
}

.estimate-card {
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
}

.price-unit {
  margin-left: 10px;
  color: #666;
}

.estimate-result {
  display: flex;
  align-items: center;
  gap: 15px;
}

.estimate-price {
  font-size: 28px;
  font-weight: bold;
  color: #f56c6c;
}

.estimate-tip {
  font-size: 14px;
  color: #999;
}

.action-buttons {
  margin-top: 20px;
  text-align: center;
}

.recycle-cart {
  margin-top: 30px;
}

.recycle-summary {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 15px;
  font-size: 16px;
}

.total-price {
  font-size: 24px;
  font-weight: bold;
  color: #f56c6c;
}
</style>
