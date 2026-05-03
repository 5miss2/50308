<template>
  <div class="admin-quality-container">
    <el-card>
      <template #header>
        <span class="card-title">质检管理</span>
      </template>

      <el-table :data="books" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="isbn" label="ISBN" width="150" />
        <el-table-column prop="title" label="书名" min-width="200">
          <template #default="{ row }">
            <div class="book-info">
              <img
                :src="row.cover_image || '/placeholder-book.png'"
                class="book-cover"
              />
              <span>{{ row.title }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="author" label="作者" width="100" />
        <el-table-column label="价格信息" width="200">
          <template #default="{ row }">
            <div v-if="row.price_info">
              <span class="original-price">原价: ¥{{ row.price_info.original_price }}</span>
              <span class="estimated-price" v-if="row.price_info.estimated_price">
                估价: ¥{{ row.price_info.estimated_price }}
              </span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="质检状态" width="120">
          <template #default="{ row }">
            <el-tag :type="getQualityStatusType(row.quality_checks)">
              {{ getQualityStatusText(row.quality_checks) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="showQualityDialog(row)">
              质检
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
          @size-change="loadBooks"
          @current-change="loadBooks"
        />
      </div>
    </el-card>

    <el-dialog v-model="showQualityDialogVisible" title="书籍质检" width="600px">
      <div class="book-preview" v-if="currentBook">
        <el-row :gutter="20">
          <el-col :span="8">
            <el-image
              :src="currentBook.cover_image || '/placeholder-book.png'"
              fit="cover"
              class="preview-cover"
            />
          </el-col>
          <el-col :span="16">
            <h3>{{ currentBook.title }}</h3>
            <p>作者：{{ currentBook.author || '未知' }}</p>
            <p>出版社：{{ currentBook.publisher || '未知' }}</p>
            <p>ISBN：{{ currentBook.isbn }}</p>
            <div class="price-info" v-if="currentBook.price_info">
              <span>原价：¥{{ currentBook.price_info.original_price }}</span>
              <span v-if="currentBook.price_info.estimated_price">
                估价：¥{{ currentBook.price_info.estimated_price }}
              </span>
            </div>
          </el-col>
        </el-row>
      </div>

      <el-divider />

      <h4>历史质检记录</h4>
      <el-table :data="currentBook?.quality_checks || []" style="width: 100%" v-if="currentBook?.quality_checks?.length > 0">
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
        <el-table-column prop="is_passed" label="结果" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_passed ? 'success' : 'danger'">
              {{ row.is_passed ? '通过' : '未通过' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="notes" label="备注" />
      </el-table>
      <el-empty v-else description="暂无质检记录" :image-size="60" />

      <el-divider />

      <h4>添加质检记录</h4>
      <el-form :model="qualityForm" :rules="qualityRules" ref="qualityFormRef" label-width="100px">
        <el-form-item label="品相选择" prop="condition">
          <el-select v-model="qualityForm.condition" placeholder="请选择品相" style="width: 100%;">
            <el-option label="全新" value="new" />
            <el-option label="九成新" value="like_new" />
            <el-option label="良好" value="good" />
            <el-option label="一般" value="fair" />
            <el-option label="较差" value="poor" />
          </el-select>
        </el-form-item>
        <el-form-item label="质检结果" prop="is_passed">
          <el-radio-group v-model="qualityForm.is_passed">
            <el-radio :value="true">通过</el-radio>
            <el-radio :value="false">未通过</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注" prop="notes">
          <el-input
            v-model="qualityForm.notes"
            type="textarea"
            :rows="3"
            placeholder="请输入质检备注"
          />
        </el-form-item>
        <el-form-item label="定价" v-if="qualityForm.is_passed">
          <el-row :gutter="20">
            <el-col :span="8">
              <el-form-item label="估价" prop="estimated_price">
                <el-input-number
                  v-model="qualityForm.estimated_price"
                  :min="0"
                  :precision="2"
                  style="width: 100%;"
                />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="售价" prop="final_price">
                <el-input-number
                  v-model="qualityForm.final_price"
                  :min="0"
                  :precision="2"
                  style="width: 100%;"
                />
              </el-form-item>
            </el-col>
          </el-row>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showQualityDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitQuality">
          提交质检
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getBooks, addQualityCheck, updateBook } from '@/api/books'

const loading = ref(false)
const submitting = ref(false)
const books = ref([])
const total = ref(0)
const currentBook = ref(null)
const showQualityDialogVisible = ref(false)
const qualityFormRef = ref(null)

const filterForm = reactive({
  page: 1,
  per_page: 10
})

const qualityForm = reactive({
  condition: 'good',
  is_passed: true,
  notes: '',
  estimated_price: 0,
  final_price: 0
})

const qualityRules = {
  condition: [{ required: true, message: '请选择品相', trigger: 'change' }]
}

const conditionMap = {
  new: '全新',
  like_new: '九成新',
  good: '良好',
  fair: '一般',
  poor: '较差'
}

const getConditionText = (condition) => {
  return conditionMap[condition] || condition
}

const getQualityStatusType = (checks) => {
  if (!checks || checks.length === 0) return 'info'
  const lastCheck = checks[0]
  return lastCheck.is_passed ? 'success' : 'danger'
}

const getQualityStatusText = (checks) => {
  if (!checks || checks.length === 0) return '待质检'
  const lastCheck = checks[0]
  return lastCheck.is_passed ? '已通过' : '未通过'
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

const loadBooks = async () => {
  loading.value = true
  try {
    const response = await getBooks({
      page: filterForm.page,
      per_page: filterForm.per_page
    })
    books.value = response.data.books
    total.value = response.data.total
  } catch (error) {
    console.error('加载书籍失败:', error)
  } finally {
    loading.value = false
  }
}

const resetQualityForm = () => {
  qualityForm.condition = 'good'
  qualityForm.is_passed = true
  qualityForm.notes = ''
  qualityForm.estimated_price = 0
  qualityForm.final_price = 0
}

const showQualityDialog = (row) => {
  currentBook.value = row
  resetQualityForm()
  if (row.price_info) {
    qualityForm.estimated_price = row.price_info.estimated_price || 0
    qualityForm.final_price = row.price_info.final_price || 0
  }
  showQualityDialogVisible.value = true
}

const submitQuality = async () => {
  const valid = await qualityFormRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    await addQualityCheck(currentBook.value.id, {
      condition: qualityForm.condition,
      notes: qualityForm.notes,
      is_passed: qualityForm.is_passed
    })

    if (qualityForm.is_passed) {
      await updateBook(currentBook.value.id, {
        estimated_price: qualityForm.estimated_price,
        final_price: qualityForm.final_price,
        quality_condition: qualityForm.condition,
        status: 'available'
      })
    }

    ElMessage.success('质检记录添加成功')
    showQualityDialogVisible.value = false
    loadBooks()
  } catch (error) {
    console.error('提交质检失败:', error)
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  loadBooks()
})
</script>

<style scoped>
.admin-quality-container {
  max-width: 100%;
}

.card-title {
  font-size: 16px;
  font-weight: bold;
}

.book-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.book-cover {
  width: 50px;
  height: 60px;
  object-fit: cover;
  border-radius: 3px;
}

.original-price {
  text-decoration: line-through;
  color: #999;
  font-size: 12px;
  margin-right: 10px;
}

.estimated-price {
  color: #f56c6c;
  font-weight: bold;
}

.pagination-section {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}

.book-preview .preview-cover {
  width: 100%;
  height: 200px;
  object-fit: cover;
  border-radius: 5px;
}

.book-preview h3 {
  margin-bottom: 15px;
  color: #333;
}

.book-preview p {
  margin: 8px 0;
  color: #666;
}

.price-info {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #eee;
}

.price-info span {
  margin-right: 20px;
  color: #666;
}
</style>
