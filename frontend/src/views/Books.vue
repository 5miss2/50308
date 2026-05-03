<template>
  <Layout>
    <div class="books-container">
      <el-card class="filter-card">
        <el-form :model="filterForm" inline>
          <el-form-item label="分类">
            <el-select v-model="filterForm.category" placeholder="全部分类" clearable @change="handleFilter">
              <el-option v-for="cat in categories" :key="cat" :label="cat" :value="cat" />
            </el-select>
          </el-form-item>
          <el-form-item label="搜索">
            <el-input
              v-model="filterForm.keyword"
              placeholder="搜索书籍名称/作者"
              clearable
              @keyup.enter="handleFilter"
              style="width: 250px;"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleFilter">搜索</el-button>
            <el-button @click="resetFilter">重置</el-button>
          </el-form-item>
        </el-form>
      </el-card>

      <div class="books-grid" v-loading="loading">
        <el-row :gutter="20">
          <el-col :span="6" v-for="book in books" :key="book.id">
            <el-card class="book-card" @click="router.push(`/books/${book.id}`)">
              <img :src="book.cover_image || '/placeholder-book.png'" class="book-cover" />
              <div class="book-info">
                <div class="book-title">{{ book.title }}</div>
                <div class="book-author">{{ book.author || '未知作者' }}</div>
                <div class="book-price">
                  <span class="current-price">¥{{ book.price }}</span>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <div class="pagination-section" v-if="total > 0">
        <el-pagination
          v-model:current-page="filterForm.page"
          v-model:page-size="filterForm.per_page"
          :page-sizes="[8, 16, 24, 40]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadBooks"
          @current-change="loadBooks"
        />
      </div>

      <el-empty v-if="!loading && books.length === 0" description="暂无书籍" />
    </div>
  </Layout>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getBooks, getCategories } from '@/api/books'
import Layout from '@/components/Layout.vue'

const router = useRouter()

const loading = ref(false)
const books = ref([])
const categories = ref([])
const total = ref(0)

const filterForm = reactive({
  page: 1,
  per_page: 8,
  category: '',
  keyword: '',
  status: 'available'
})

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
    const response = await getBooks({
      page: filterForm.page,
      per_page: filterForm.per_page,
      category: filterForm.category || undefined,
      keyword: filterForm.keyword || undefined,
      status: filterForm.status
    })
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
  filterForm.per_page = 8
  filterForm.category = ''
  filterForm.keyword = ''
  loadBooks()
}

onMounted(() => {
  loadCategories()
  loadBooks()
})
</script>

<style scoped>
.books-container {
  max-width: 1200px;
  margin: 0 auto;
}

.filter-card {
  margin-bottom: 20px;
}

.books-grid {
  margin-bottom: 30px;
}

.book-card {
  margin-bottom: 20px;
  cursor: pointer;
  transition: all 0.3s;
}

.book-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
}

.book-cover {
  width: 100%;
  height: 200px;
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
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.book-price {
  margin-top: 10px;
}

.current-price {
  font-size: 18px;
  font-weight: bold;
  color: #f56c6c;
}

.pagination-section {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}
</style>
