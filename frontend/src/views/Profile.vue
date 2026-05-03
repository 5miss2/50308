<template>
  <Layout>
    <div class="profile-container">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-card>
            <div class="user-info-card">
              <el-avatar :size="80">
                <el-icon><UserFilled /></el-icon>
              </el-avatar>
              <div class="user-name">{{ user?.username }}</div>
              <div class="user-role">
                <el-tag :type="user?.role === 'admin' ? 'danger' : 'primary'">
                  {{ user?.role === 'admin' ? '管理员' : user?.role === 'staff' ? '工作人员' : '普通用户' }}
                </el-tag>
              </div>
              <div class="user-stats">
                <div class="stat-item">
                  <div class="stat-value">{{ userStats.points || 0 }}</div>
                  <div class="stat-label">积分</div>
                </div>
                <div class="stat-item">
                  <div class="stat-value">{{ userStats.total_orders || 0 }}</div>
                  <div class="stat-label">订单</div>
                </div>
                <div class="stat-item">
                  <div class="stat-value">{{ userStats.recycle_orders || 0 }}</div>
                  <div class="stat-label">回收</div>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>

        <el-col :span="18">
          <el-tabs v-model="activeTab">
            <el-tab-pane label="个人信息" name="info">
              <el-card>
                <template #header>
                  <span class="card-title">个人信息</span>
                </template>
                <el-descriptions :column="2" border>
                  <el-descriptions-item label="用户名">{{ user?.username }}</el-descriptions-item>
                  <el-descriptions-item label="邮箱">{{ user?.email }}</el-descriptions-item>
                  <el-descriptions-item label="手机号">{{ user?.phone || '未设置' }}</el-descriptions-item>
                  <el-descriptions-item label="注册时间">{{ formatDate(user?.created_at) }}</el-descriptions-item>
                  <el-descriptions-item label="当前积分" :span="2">
                    <span class="points-highlight">{{ userStats.points || 0 }} 积分</span>
                    <span class="points-value">（约 ¥{{ (userStats.points || 0) * 0.01 }}）</span>
                  </el-descriptions-item>
                </el-descriptions>
                <div class="edit-btn">
                  <el-button type="primary" @click="showEditDialog = true">
                    编辑信息
                  </el-button>
                </div>
              </el-card>
            </el-tab-pane>

            <el-tab-pane label="积分明细" name="points">
              <el-card>
                <template #header>
                  <span class="card-title">积分明细</span>
                </template>
                <el-table :data="pointsHistory" style="width: 100%" v-loading="loadingPoints">
                  <el-table-column prop="created_at" label="时间" width="180">
                    <template #default="{ row }">
                      {{ formatDate(row.created_at) }}
                    </template>
                  </el-table-column>
                  <el-table-column prop="type" label="类型" width="100">
                    <template #default="{ row }">
                      <el-tag :type="row.type === 'earn' ? 'success' : 'danger'">
                        {{ row.type === 'earn' ? '获得' : '抵扣' }}
                      </el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column prop="points" label="积分">
                    <template #default="{ row }">
                      <span :class="row.points > 0 ? 'points-earn' : 'points-deduct'">
                        {{ row.points > 0 ? '+' : '' }}{{ row.points }}
                      </span>
                    </template>
                  </el-table-column>
                  <el-table-column prop="description" label="描述" />
                </el-table>
                <div class="pagination-section">
                  <el-pagination
                    v-model:current-page="pointsPage"
                    v-model:page-size="pointsPerPage"
                    :page-sizes="[10, 20, 50]"
                    :total="pointsTotal"
                    layout="total, sizes, prev, pager, next, jumper"
                    @size-change="loadPointsHistory"
                    @current-change="loadPointsHistory"
                  />
                </div>
              </el-card>
            </el-tab-pane>

            <el-tab-pane label="修改密码" name="password">
              <el-card>
                <template #header>
                  <span class="card-title">修改密码</span>
                </template>
                <el-form
                  :model="passwordForm"
                  :rules="passwordRules"
                  ref="passwordFormRef"
                  label-width="120px"
                  style="max-width: 500px;"
                >
                  <el-form-item label="原密码" prop="oldPassword">
                    <el-input v-model="passwordForm.oldPassword" type="password" show-password />
                  </el-form-item>
                  <el-form-item label="新密码" prop="newPassword">
                    <el-input v-model="passwordForm.newPassword" type="password" show-password />
                  </el-form-item>
                  <el-form-item label="确认密码" prop="confirmPassword">
                    <el-input v-model="passwordForm.confirmPassword" type="password" show-password />
                  </el-form-item>
                  <el-form-item>
                    <el-button type="primary" :loading="changingPassword" @click="changePassword">
                      确认修改
                    </el-button>
                  </el-form-item>
                </el-form>
              </el-card>
            </el-tab-pane>
          </el-tabs>
        </el-col>
      </el-row>

      <el-dialog v-model="showEditDialog" title="编辑个人信息" width="500px">
        <el-form :model="editForm" :rules="editRules" ref="editFormRef" label-width="100px">
          <el-form-item label="手机号" prop="phone">
            <el-input v-model="editForm.phone" placeholder="请输入手机号" />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="showEditDialog = false">取消</el-button>
          <el-button type="primary" :loading="saving" @click="saveProfile">
            保存
          </el-button>
        </template>
      </el-dialog>
    </div>
  </Layout>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { getProfile, updateUserProfile, getPointsHistory, getUserStats } from '@/api/users'
import Layout from '@/components/Layout.vue'

const userStore = useUserStore()

const activeTab = ref('info')
const showEditDialog = ref(false)
const loadingPoints = ref(false)
const changingPassword = ref(false)
const saving = ref(false)

const user = ref(null)
const userStats = ref({
  points: 0,
  total_orders: 0,
  recycle_orders: 0
})

const pointsHistory = ref([])
const pointsPage = ref(1)
const pointsPerPage = ref(10)
const pointsTotal = ref(0)

const passwordFormRef = ref(null)
const editFormRef = ref(null)

const passwordForm = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const editForm = reactive({
  phone: ''
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== passwordForm.newPassword) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const passwordRules = {
  oldPassword: [
    { required: true, message: '请输入原密码', trigger: 'blur' }
  ],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const editRules = {
  phone: [
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }
  ]
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

const loadUserInfo = async () => {
  try {
    const response = await getProfile()
    user.value = response.data
    editForm.phone = response.data.phone || ''
  } catch (error) {
    console.error('加载用户信息失败:', error)
  }
}

const loadUserStats = async () => {
  try {
    const response = await getUserStats()
    userStats.value = response.data
  } catch (error) {
    console.error('加载用户统计失败:', error)
  }
}

const loadPointsHistory = async () => {
  loadingPoints.value = true
  try {
    const response = await getPointsHistory({
      page: pointsPage.value,
      per_page: pointsPerPage.value
    })
    pointsHistory.value = response.data.history
    pointsTotal.value = response.data.total
  } catch (error) {
    console.error('加载积分明细失败:', error)
  } finally {
    loadingPoints.value = false
  }
}

const saveProfile = async () => {
  const valid = await editFormRef.value.validate().catch(() => false)
  if (!valid) return

  saving.value = true
  try {
    await updateUserProfile({ phone: editForm.phone })
    ElMessage.success('保存成功')
    showEditDialog.value = false
    loadUserInfo()
  } catch (error) {
    console.error('保存失败:', error)
  } finally {
    saving.value = false
  }
}

const changePassword = async () => {
  const valid = await passwordFormRef.value.validate().catch(() => false)
  if (!valid) return

  changingPassword.value = true
  try {
    await updateUserProfile({ password: passwordForm.newPassword })
    ElMessage.success('密码修改成功')
    passwordFormRef.value.resetFields()
  } catch (error) {
    console.error('修改密码失败:', error)
  } finally {
    changingPassword.value = false
  }
}

onMounted(() => {
  loadUserInfo()
  loadUserStats()
  loadPointsHistory()
})
</script>

<style scoped>
.profile-container {
  max-width: 1200px;
  margin: 0 auto;
}

.user-info-card {
  text-align: center;
  padding: 20px;
}

.user-name {
  font-size: 18px;
  font-weight: bold;
  margin: 15px 0 10px;
}

.user-role {
  margin-bottom: 20px;
}

.user-stats {
  display: flex;
  justify-content: space-around;
  border-top: 1px solid #eee;
  padding-top: 20px;
}

.stat-item {
  text-align: center;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #409eff;
}

.stat-label {
  font-size: 14px;
  color: #999;
  margin-top: 5px;
}

.card-title {
  font-size: 16px;
  font-weight: bold;
}

.points-highlight {
  font-size: 18px;
  font-weight: bold;
  color: #f56c6c;
}

.points-value {
  color: #999;
  margin-left: 10px;
}

.edit-btn {
  margin-top: 20px;
  text-align: right;
}

.pagination-section {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}

.points-earn {
  color: #67c23a;
  font-weight: bold;
}

.points-deduct {
  color: #f56c6c;
  font-weight: bold;
}
</style>
