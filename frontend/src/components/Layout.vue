<template>
  <el-container class="layout-container">
    <el-header class="header">
      <div class="logo">二手书回收系统</div>
      <el-menu
        :default-active="activeMenu"
        mode="horizontal"
        background-color="#545c64"
        text-color="#fff"
        active-text-color="#ffd04b"
        class="nav-menu"
      >
        <el-menu-item index="/home" @click="router.push('/home')">
          <el-icon><HomeFilled /></el-icon>
          首页
        </el-menu-item>
        <el-menu-item index="/scan" @click="router.push('/scan')">
          <el-icon><Scan /></el-icon>
          扫码估价
        </el-menu-item>
        <el-menu-item index="/books" @click="router.push('/books')">
          <el-icon><Reading /></el-icon>
          书籍商城
        </el-menu-item>
        <el-menu-item index="/recycle" @click="router.push('/recycle')">
          <el-icon><Refund /></el-icon>
          回收下单
        </el-menu-item>
        <el-menu-item index="/orders" @click="router.push('/orders')">
          <el-icon><Document /></el-icon>
          我的订单
        </el-menu-item>
        <el-menu-item 
          v-if="userStore.isAdmin" 
          index="/admin" 
          @click="router.push('/admin')"
        >
          <el-icon><Setting /></el-icon>
          管理后台
        </el-menu-item>
      </el-menu>
      <div class="user-info">
        <el-dropdown @command="handleCommand">
          <span class="el-dropdown-link">
            <el-icon><UserFilled /></el-icon>
            {{ userStore.user?.username }}
            <el-icon class="el-icon--right"><arrow-down /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">个人中心</el-dropdown-item>
              <el-dropdown-item command="orders">我的订单</el-dropdown-item>
              <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
        <div class="points-info">
          <el-icon><Coin /></el-icon>
          积分: {{ userStore.user?.points || 0 }}
        </div>
      </div>
    </el-header>
    <el-main class="main-content">
      <slot />
    </el-main>
    <el-footer class="footer">
      <p>二手书回收流转系统 &copy; 2024</p>
    </el-footer>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)

const handleCommand = (command) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'orders':
      router.push('/orders')
      break
    case 'logout':
      userStore.logout()
      router.push('/login')
      break
  }
}
</script>

<style scoped>
.layout-container {
  min-height: 100vh;
}

.header {
  background-color: #545c64;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
}

.logo {
  font-size: 20px;
  font-weight: bold;
  margin-right: 30px;
}

.nav-menu {
  flex: 1;
  border-bottom: none;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 20px;
}

.user-info .el-dropdown-link {
  cursor: pointer;
  color: #fff;
  display: flex;
  align-items: center;
  gap: 5px;
}

.user-info .el-dropdown-link:hover {
  color: #ffd04b;
}

.points-info {
  display: flex;
  align-items: center;
  gap: 5px;
  color: #ffd700;
  font-weight: bold;
}

.main-content {
  padding: 20px;
  background-color: #f5f7fa;
}

.footer {
  background-color: #545c64;
  color: #fff;
  text-align: center;
  line-height: 60px;
}
</style>
