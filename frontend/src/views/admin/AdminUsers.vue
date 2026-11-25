<template>
  <div class="admin-users">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>用户管理</span>
        </div>
      </template>
      <el-table :data="users" border>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户名" width="160" />
        <el-table-column prop="email" label="邮箱" />
        <el-table-column prop="default_city" label="默认城市" width="160" />
        <el-table-column prop="temperature_unit" label="温度单位" width="120">
          <template #default="{ row }">
            {{ row.temperature_unit === 'F' ? '华氏度(°F)' : '摄氏度(°C)' }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="180">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
              {{ row.is_active ? '启用' : '停用' }}
            </el-tag>
            <el-tag
              v-if="row.is_staff"
              type="warning"
              size="small"
              style="margin-left: 8px"
            >
              管理员
            </el-tag>
            <el-tag
              v-if="row.is_superuser"
              type="danger"
              size="small"
              style="margin-left: 8px"
            >
              超级管理员
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220">
          <template #default="{ row }">
            <el-switch
              v-model="row.is_active"
              size="small"
              active-text="启用"
              inactive-text="停用"
              :disabled="row.is_superuser"
              @change="() => updateUser(row)"
            />
            <el-switch
              v-model="row.is_staff"
              size="small"
              style="margin-left: 12px"
              active-text="设为管理员"
              inactive-text="普通用户"
              :disabled="row.is_superuser"
              @change="() => updateUser(row)"
            />
            <span v-if="row.is_superuser" style="margin-left: 8px; color: #909399; font-size: 12px;">
              不可编辑
            </span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/api'

const users = ref([])

onMounted(async () => {
  await loadUsers()
})

async function loadUsers() {
  try {
    const response = await api.get('/auth/admin/users/')
    users.value = response.data.results || response.data
  } catch (error) {
    console.error('加载用户列表失败:', error)
    ElMessage.error('加载用户列表失败')
  }
}

async function updateUser(row) {
  // 禁止编辑超级管理员
  if (row.is_superuser) {
    ElMessage.warning('超级管理员用户不可编辑')
    // 回滚状态
    await loadUsers()
    return
  }
  
  try {
    // 使用 PATCH 方法进行部分更新（只更新 is_active 和 is_staff）
    await api.patch(`/auth/admin/users/${row.id}/`, {
      is_active: row.is_active,
      is_staff: row.is_staff,
    })
    ElMessage.success('用户信息已更新')
  } catch (error) {
    console.error('更新用户失败:', error)
    const errorMsg = error.response?.data?.error || error.response?.data?.detail || error.response?.data?.message || '更新用户失败'
    ElMessage.error(errorMsg)
    // 回滚
    await loadUsers()
  }
}
</script>

<style scoped lang="scss">
.admin-users {
  .card-header {
    display: flex;
    align-items: center;
    font-weight: 600;
  }
}
</style>



