<template>
  <el-container class="admin-layout">
    <el-header class="admin-header">
      <div class="header-content">
        <div class="logo" @click="goDashboard">
          <el-icon><Sunny /></el-icon>
          <span>天气系统后台管理</span>
        </div>
        <el-menu
          :default-active="activeMenu"
          mode="horizontal"
          router
          class="header-menu"
        >
          <el-menu-item index="/admin">
            <el-icon><HomeFilled /></el-icon>
            <span>总览</span>
          </el-menu-item>
          <el-menu-item index="/admin/users">
            <el-icon><UserFilled /></el-icon>
            <span>用户管理</span>
          </el-menu-item>
          <el-menu-item index="/admin/cities">
            <el-icon><Location /></el-icon>
            <span>城市管理</span>
          </el-menu-item>
          <el-menu-item index="/admin/weather">
            <el-icon><Cloudy /></el-icon>
            <span>天气数据</span>
          </el-menu-item>
          <el-menu-item index="/admin/warnings">
            <el-icon><Warning /></el-icon>
            <span>预警管理</span>
          </el-menu-item>
        </el-menu>
        <div class="user-info">
          <el-dropdown @command="handleCommand">
            <span class="user-dropdown">
              <el-avatar :size="32" :src="userStore.user?.avatar" />
              <span class="name">{{ userStore.user?.username }}（管理员）</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="frontend">进入前台</el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </el-header>
    <el-main class="admin-main">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import {
  Sunny,
  HomeFilled,
  UserFilled,
  Location,
  Cloudy,
  Warning,
  ArrowDown,
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)

function goDashboard() {
  router.push('/admin')
}

async function handleCommand(command) {
  if (command === 'logout') {
    await userStore.logout()
    router.push('/login')
  } else if (command === 'frontend') {
    router.push('/home')
  }
}
</script>

<style scoped lang="scss">
.admin-layout {
  min-height: 100vh;
}

.admin-header {
  background: rgba(15, 23, 42, 0.98);
  backdrop-filter: blur(12px);
  box-shadow: 0 2px 16px rgba(15, 23, 42, 0.4);
  padding: 0;
  height: 64px !important;
  line-height: 64px;

  .header-content {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 24px;
    max-width: 1400px;
    margin: 0 auto;
    width: 100%;
  }

  .logo {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 20px;
    font-weight: bold;
    color: #ffffff;
    cursor: pointer;

    .el-icon {
      font-size: 24px;
      color: #facc15;
    }
  }

  .header-menu {
    flex: 1;
    justify-content: center;
    border-bottom: none;
    background: transparent;

    :deep(.el-menu-item) {
      color: #e5e7eb;

      &.is-active {
        background: rgba(37, 99, 235, 0.35);
        color: #ffffff;
      }
    }
  }

  .user-info {
    .user-dropdown {
      display: flex;
      align-items: center;
      gap: 8px;
      cursor: pointer;
      padding: 8px 12px;
      border-radius: 999px;
      transition: background 0.3s;
      color: #e5e7eb;

      .name {
        font-size: 14px;
      }

      &:hover {
        background: rgba(30, 64, 175, 0.8);
      }
    }
  }
}

.admin-main {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
  width: 100%;
}
</style>



