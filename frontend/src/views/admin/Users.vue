<template>
  <div class="admin-users-container">
    <el-card>
      <template #header>
        <span class="card-title">用户管理</span>
      </template>

      <div class="filter-section">
        <el-form :model="filterForm" inline>
          <el-form-item label="用户角色">
            <el-select v-model="filterForm.role" placeholder="全部角色" clearable @change="handleFilter">
              <el-option label="普通用户" value="user" />
              <el-option label="工作人员" value="staff" />
              <el-option label="管理员" value="admin" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="loadUsers">搜索</el-button>
            <el-button @click="resetFilter">重置</el-button>
          </el-form-item>
        </el-form>
      </div>

      <el-table :data="users" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户名" width="150" />
        <el-table-column prop="email" label="邮箱" width="200" />
        <el-table-column prop="phone" label="手机号" width="130">
          <template #default="{ row }">
            {{ row.phone || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="points" label="积分" width="100">
          <template #default="{ row }">
            <span class="points">{{ row.points }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="role" label="角色" width="100">
          <template #default="{ row }">
            <el-tag :type="getRoleType(row.role)">
              {{ getRoleText(row.role) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="注册时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-dropdown @command="(cmd) => handleCommand(cmd, row)">
              <el-button type="primary" link>
                操作
                <el-icon class="el-icon--right"><arrow-down /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="user">设为普通用户</el-dropdown-item>
                  <el-dropdown-item command="staff">设为工作人员</el-dropdown-item>
                  <el-dropdown-item command="admin" divided>设为管理员</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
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
          @size-change="loadUsers"
          @current-change="loadUsers"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getAllUsers, updateUserRole } from '@/api/users'

const loading = ref(false)
const users = ref([])
const total = ref(0)

const filterForm = reactive({
  page: 1,
  per_page: 10,
  role: ''
})

const roleMap = {
  user: '普通用户',
  staff: '工作人员',
  admin: '管理员'
}

const roleTypeMap = {
  user: 'info',
  staff: 'primary',
  admin: 'danger'
}

const getRoleText = (role) => {
  return roleMap[role] || role
}

const getRoleType = (role) => {
  return roleTypeMap[role] || 'info'
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

const loadUsers = async () => {
  loading.value = true
  try {
    const params = {
      page: filterForm.page,
      per_page: filterForm.per_page
    }
    if (filterForm.role) params.role = filterForm.role

    const response = await getAllUsers(params)
    users.value = response.data.users
    total.value = response.data.total
  } catch (error) {
    console.error('加载用户失败:', error)
  } finally {
    loading.value = false
  }
}

const handleFilter = () => {
  filterForm.page = 1
  loadUsers()
}

const resetFilter = () => {
  filterForm.page = 1
  filterForm.per_page = 10
  filterForm.role = ''
  loadUsers()
}

const handleCommand = async (command, row) => {
  try {
    await ElMessageBox.confirm(
      `确定要将用户 ${row.username} 的角色改为 ${getRoleText(command)} 吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await updateUserRole(row.id, command)
    ElMessage.success('角色更新成功')
    loadUsers()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('更新角色失败:', error)
    }
  }
}

onMounted(() => {
  loadUsers()
})
</script>

<style scoped>
.admin-users-container {
  max-width: 100%;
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

.points {
  color: #f56c6c;
  font-weight: bold;
}

.pagination-section {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}
</style>
