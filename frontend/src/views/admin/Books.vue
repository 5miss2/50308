<template>
  <div class="admin-books-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="card-title">书籍管理</span>
          <el-button type="primary" @click="showAddDialog = true">
            <el-icon><Plus /></el-icon>
            添加书籍
          </el-button>
        </div>
      </template>

      <div class="filter-section">
        <el-form :model="filterForm" inline>
          <el-form-item label="分类">
            <el-select v-model="filterForm.category" placeholder="全部分类" clearable @change="handleFilter">
              <el-option v-for="cat in categories" :key="cat" :label="cat" :value="cat" />
            </el-select>
          </el-form-item>
          <el-form-item label="状态">
            <el-select v-model="filterForm.status" placeholder="全部状态" clearable @change="handleFilter">
              <el-option label="可购买" value="available" />
              <el-option label="已售出" value="sold" />
              <el-option label="下架" value="unavailable" />
            </el-select>
          </el-form-item>
          <el-form-item label="搜索">
            <el-input
              v-model="filterForm.keyword"
              placeholder="搜索书名/作者"
              clearable
              @keyup.enter="handleFilter"
              style="width: 200px;"
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="loadBooks">搜索</el-button>
            <el-button @click="resetFilter">重置</el-button>
          </el-form-item>
        </el-form>
      </div>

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
        <el-table-column prop="category" label="分类" width="100" />
        <el-table-column label="价格" width="120">
          <template #default="{ row }">
            <div v-if="row.price_info">
              <div class="original-price">¥{{ row.price_info.original_price }}</div>
              <div class="current-price">¥{{ row.price_info.final_price || row.price_info.estimated_price }}</div>
            </div>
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
            <el-button type="primary" link @click="editBook(row)">编辑</el-button>
            <el-button type="primary" link @click="viewBook(row)">详情</el-button>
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

    <el-dialog
      v-model="showAddDialog"
      :title="isEdit ? '编辑书籍' : '添加书籍'"
      width="700px"
      :close-on-click-modal="false"
    >
      <el-form
        :model="bookForm"
        :rules="bookRules"
        ref="bookFormRef"
        label-width="100px"
      >
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="ISBN" prop="isbn">
              <el-input v-model="bookForm.isbn" placeholder="请输入ISBN" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="书名" prop="title">
              <el-input v-model="bookForm.title" placeholder="请输入书名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="作者" prop="author">
              <el-input v-model="bookForm.author" placeholder="请输入作者" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="出版社" prop="publisher">
              <el-input v-model="bookForm.publisher" placeholder="请输入出版社" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="出版日期" prop="publish_date">
              <el-input v-model="bookForm.publish_date" placeholder="请输入出版日期" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="分类" prop="category">
              <el-select v-model="bookForm.category" placeholder="请选择分类" style="width: 100%;">
                <el-option v-for="cat in categories" :key="cat" :label="cat" :value="cat" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="原价" prop="original_price">
              <el-input-number
                v-model="bookForm.original_price"
                :min="0"
                :precision="2"
                style="width: 100%;"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="估价" prop="estimated_price">
              <el-input-number
                v-model="bookForm.estimated_price"
                :min="0"
                :precision="2"
                style="width: 100%;"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="售价" prop="final_price">
              <el-input-number
                v-model="bookForm.final_price"
                :min="0"
                :precision="2"
                style="width: 100%;"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="品相" prop="quality_condition">
              <el-select v-model="bookForm.quality_condition" placeholder="请选择品相" style="width: 100%;">
                <el-option label="全新" value="new" />
                <el-option label="九成新" value="like_new" />
                <el-option label="良好" value="good" />
                <el-option label="一般" value="fair" />
                <el-option label="较差" value="poor" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态" prop="status">
              <el-select v-model="bookForm.status" placeholder="请选择状态" style="width: 100%;">
                <el-option label="可购买" value="available" />
                <el-option label="已售出" value="sold" />
                <el-option label="下架" value="unavailable" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="封面图片" prop="cover_image">
              <el-input v-model="bookForm.cover_image" placeholder="请输入封面图片URL" />
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="内容简介" prop="description">
              <el-input
                v-model="bookForm.description"
                type="textarea"
                :rows="3"
                placeholder="请输入内容简介"
              />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveBook">
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getBooks, getCategories, createBook, updateBook } from '@/api/books'

const router = useRouter()

const loading = ref(false)
const saving = ref(false)
const showAddDialog = ref(false)
const isEdit = ref(false)
const books = ref([])
const categories = ref([])
const total = ref(0)
const editingBookId = ref(null)

const bookFormRef = ref(null)

const filterForm = reactive({
  page: 1,
  per_page: 10,
  category: '',
  status: '',
  keyword: ''
})

const bookForm = reactive({
  isbn: '',
  title: '',
  author: '',
  publisher: '',
  publish_date: '',
  cover_image: '',
  description: '',
  category: '',
  status: 'available',
  original_price: 0,
  estimated_price: 0,
  final_price: 0,
  quality_condition: 'good'
})

const bookRules = {
  isbn: [{ required: true, message: '请输入ISBN', trigger: 'blur' }],
  title: [{ required: true, message: '请输入书名', trigger: 'blur' }],
  original_price: [{ required: true, message: '请输入原价', trigger: 'blur' }]
}

const statusMap = {
  available: '可购买',
  sold: '已售出',
  unavailable: '下架'
}

const statusTypeMap = {
  available: 'success',
  sold: 'warning',
  unavailable: 'info'
}

const getStatusText = (status) => {
  return statusMap[status] || status
}

const getStatusType = (status) => {
  return statusTypeMap[status] || 'info'
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

const loadCategories = async () => {
  try {
    const response = await getCategories()
    categories.value = response.data.categories
  } catch (error) {
    console.error('加载分类失败:', error)
  }
}

const loadBooks = async () => {
  loading.value = true
  try {
    const params = {
      page: filterForm.page,
      per_page: filterForm.per_page
    }
    if (filterForm.category) params.category = filterForm.category
    if (filterForm.status) params.status = filterForm.status
    if (filterForm.keyword) params.keyword = filterForm.keyword

    const response = await getBooks(params)
    books.value = response.data.books
    total.value = response.data.total
  } catch (error) {
    console.error('加载书籍失败:', error)
  } finally {
    loading.value = false
  }
}

const handleFilter = () => {
  filterForm.page = 1
  loadBooks()
}

const resetFilter = () => {
  filterForm.page = 1
  filterForm.per_page = 10
  filterForm.category = ''
  filterForm.status = ''
  filterForm.keyword = ''
  loadBooks()
}

const resetBookForm = () => {
  bookForm.isbn = ''
  bookForm.title = ''
  bookForm.author = ''
  bookForm.publisher = ''
  bookForm.publish_date = ''
  bookForm.cover_image = ''
  bookForm.description = ''
  bookForm.category = ''
  bookForm.status = 'available'
  bookForm.original_price = 0
  bookForm.estimated_price = 0
  bookForm.final_price = 0
  bookForm.quality_condition = 'good'
  editingBookId.value = null
  isEdit.value = false
}

const editBook = (row) => {
  resetBookForm()
  isEdit.value = true
  editingBookId.value = row.id
  bookForm.isbn = row.isbn
  bookForm.title = row.title
  bookForm.author = row.author || ''
  bookForm.publisher = row.publisher || ''
  bookForm.publish_date = row.publish_date || ''
  bookForm.cover_image = row.cover_image || ''
  bookForm.description = row.description || ''
  bookForm.category = row.category || ''
  bookForm.status = row.status
  if (row.price_info) {
    bookForm.original_price = row.price_info.original_price
    bookForm.estimated_price = row.price_info.estimated_price || 0
    bookForm.final_price = row.price_info.final_price || 0
    bookForm.quality_condition = row.price_info.quality_condition || 'good'
  }
  showAddDialog.value = true
}

const viewBook = (row) => {
  router.push(`/books/${row.id}`)
}

const saveBook = async () => {
  const valid = await bookFormRef.value.validate().catch(() => false)
  if (!valid) return

  saving.value = true
  try {
    const bookData = {
      isbn: bookForm.isbn,
      title: bookForm.title,
      author: bookForm.author,
      publisher: bookForm.publisher,
      publish_date: bookForm.publish_date,
      cover_image: bookForm.cover_image,
      description: bookForm.description,
      category: bookForm.category,
      status: bookForm.status,
      original_price: bookForm.original_price,
      estimated_price: bookForm.estimated_price,
      final_price: bookForm.final_price,
      quality_condition: bookForm.quality_condition
    }

    if (isEdit.value) {
      await updateBook(editingBookId.value, bookData)
      ElMessage.success('更新成功')
    } else {
      await createBook(bookData)
      ElMessage.success('添加成功')
    }

    showAddDialog.value = false
    resetBookForm()
    loadBooks()
  } catch (error) {
    console.error('保存失败:', error)
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  loadCategories()
  loadBooks()
})
</script>

<style scoped>
.admin-books-container {
  max-width: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-title {
  font-size: 16px;
  font-weight: bold;
}

.filter-section {
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid #eee;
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
}

.current-price {
  color: #f56c6c;
  font-weight: bold;
}

.pagination-section {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}
</style>
