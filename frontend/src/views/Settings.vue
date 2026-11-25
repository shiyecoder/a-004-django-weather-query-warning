<template>
  <div class="settings-container">
    <el-card class="settings-card fade-in">
      <template #header>
        <div class="card-header">
          <el-icon><Setting /></el-icon>
          <span>个人设置</span>
        </div>
      </template>

      <el-tabs v-model="activeTab">
        <!-- 个人信息 -->
        <el-tab-pane label="个人信息" name="profile">
          <el-form
            ref="profileFormRef"
            :model="profileForm"
            :rules="profileRules"
            label-width="120px"
            style="max-width: 600px"
          >
            <el-form-item label="头像">
              <div class="avatar-upload-section">
                <el-upload
                  class="avatar-uploader"
                  :http-request="customUpload"
                  :show-file-list="false"
                  :before-upload="beforeAvatarUpload"
                >
                  <img v-if="avatarUrl" :src="avatarUrl" class="avatar" />
                  <el-icon v-else class="avatar-uploader-icon"><Plus /></el-icon>
                </el-upload>
                <div class="avatar-tips">
                  <p>点击上传头像</p>
                  <p class="tip-text">支持 JPG、PNG 格式，文件大小不超过 2MB</p>
                </div>
              </div>
            </el-form-item>
            <el-form-item label="用户名">
              <el-input v-model="profileForm.username" disabled />
            </el-form-item>
            <el-form-item label="邮箱" prop="email">
              <el-input v-model="profileForm.email" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="updateProfile">保存</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 偏好设置 -->
        <el-tab-pane label="偏好设置" name="preferences">
          <el-form
            ref="settingsFormRef"
            :model="settingsForm"
            label-width="120px"
            style="max-width: 600px"
          >
            <el-form-item label="默认城市">
              <el-autocomplete
                v-model="settingsForm.default_city"
                :fetch-suggestions="searchCities"
                placeholder="选择默认城市"
                style="width: 100%"
                @select="handleCitySelect"
              />
            </el-form-item>
            <el-form-item label="温度单位">
              <el-radio-group v-model="settingsForm.temperature_unit">
                <el-radio label="C">摄氏度 (°C)</el-radio>
                <el-radio label="F">华氏度 (°F)</el-radio>
              </el-radio-group>
            </el-form-item>
            <el-form-item label="预警通知">
              <el-switch v-model="settingsForm.warning_notification" />
              <span style="margin-left: 12px; color: #909399">接收天气预警通知</span>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="updateSettings">保存设置</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 收藏城市 -->
        <el-tab-pane label="收藏城市" name="favorites">
          <div class="favorites-section">
            <el-table :data="favorites" stripe style="width: 100%">
              <el-table-column prop="city_name" label="城市" />
              <el-table-column prop="province" label="省份" />
              <el-table-column prop="create_time" label="收藏时间" width="180">
                <template #default="{ row }">
                  {{ formatDateTime(row.create_time) }}
                </template>
              </el-table-column>
              <el-table-column label="操作" width="150">
                <template #default="{ row }">
                  <el-button
                    type="primary"
                    size="small"
                    @click="viewCityWeather(row)"
                  >
                    查看天气
                  </el-button>
                  <el-button
                    type="danger"
                    size="small"
                    @click="removeFavorite(row)"
                  >
                    删除
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Setting, Plus } from '@element-plus/icons-vue'
import api from '@/api'

const router = useRouter()
const userStore = useUserStore()
const activeTab = ref('profile')
const profileFormRef = ref(null)
const settingsFormRef = ref(null)
const favorites = ref([])

const profileForm = reactive({
  username: '',
  email: '',
})

// 头像上传相关
const avatarUrl = computed(() => {
  if (userStore.user?.avatar) {
    // 后端已经返回完整路径（/media/avatars/xxx.jpg）或完整URL
    return userStore.user.avatar
  }
  return null
})

const settingsForm = reactive({
  default_city: '',
  temperature_unit: 'C',
  warning_notification: true,
})

const profileRules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' },
  ],
}

onMounted(async () => {
  await loadUserData()
  await loadFavorites()
})

async function loadUserData() {
  await userStore.fetchProfile()
  if (userStore.user) {
    profileForm.username = userStore.user.username
    profileForm.email = userStore.user.email || ''
    settingsForm.default_city = userStore.user.default_city || ''
    settingsForm.temperature_unit = userStore.user.temperature_unit || 'C'
    settingsForm.warning_notification = userStore.user.warning_notification !== false
  }
}

async function loadFavorites() {
  try {
    const response = await api.get('/auth/favorites/')
    favorites.value = response.data.results || response.data
  } catch (error) {
    console.error('Load favorites error:', error)
  }
}

async function searchCities(queryString, cb) {
  if (!queryString) {
    cb([])
    return
  }
  try {
    const response = await api.get('/weather/cities/search/', {
      params: { keyword: queryString },
    })
    cb(response.data)
  } catch (error) {
    console.error('Search cities error:', error)
    cb([])
  }
}

function handleCitySelect(item) {
  settingsForm.default_city = item.city_name
}

// 头像上传前验证
function beforeAvatarUpload(file) {
  const isImage = file.type.startsWith('image/')
  const isLt2M = file.size / 1024 / 1024 < 2

  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }
  if (!isLt2M) {
    ElMessage.error('头像图片大小不能超过 2MB!')
    return false
  }
  return true
}

// 自定义上传方法
async function customUpload(options) {
  const { file } = options
  const formData = new FormData()
  formData.append('avatar', file)
  
  try {
    // 使用 PUT 方法上传文件，不设置 Content-Type，让浏览器自动设置（包含 boundary）
    const response = await api.put('/auth/users/profile/', formData)
    
    // 更新用户信息
    await userStore.fetchProfile()
    ElMessage.success('头像上传成功')
    return response
  } catch (error) {
    console.error('头像上传失败:', error)
    const errorMsg = error.response?.data?.avatar?.[0] || error.response?.data?.error || '头像上传失败，请重试'
    ElMessage.error(errorMsg)
    throw error
  }
}

async function updateProfile() {
  if (!profileFormRef.value) return
  
  await profileFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        const response = await api.put('/auth/users/profile/', {
          email: profileForm.email,
        })
        await userStore.fetchProfile()
        ElMessage.success('保存成功')
      } catch (error) {
        ElMessage.error('保存失败')
        console.error('Update profile error:', error)
      }
    }
  })
}

async function updateSettings() {
  try {
    const result = await userStore.updateSettings(settingsForm)
    if (result.success) {
      ElMessage.success('设置已保存')
    } else {
      ElMessage.error(result.message || '保存失败')
    }
  } catch (error) {
    ElMessage.error('保存失败')
    console.error('Update settings error:', error)
  }
}

async function removeFavorite(favorite) {
  try {
    await ElMessageBox.confirm('确定要删除这个收藏吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    })

    await api.delete(`/auth/favorites/${favorite.id}/`)
    await loadFavorites()
    ElMessage.success('删除成功')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
      console.error('Remove favorite error:', error)
    }
  }
}

function viewCityWeather(favorite) {
  router.push({
    name: 'Home',
    query: { city_code: favorite.city_code },
  })
}

function formatDateTime(dateTime) {
  return new Date(dateTime).toLocaleString('zh-CN')
}
</script>

<style scoped lang="scss">
.settings-container {
  .settings-card {
    .favorites-section {
      margin-top: 20px;
    }
  }

  .card-header {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 18px;
    font-weight: bold;
  }

  .avatar-upload-section {
    display: flex;
    align-items: flex-start;
    gap: 24px;

    .avatar-uploader {
      :deep(.el-upload) {
        border: 1px dashed var(--el-border-color);
        border-radius: 8px;
        cursor: pointer;
        position: relative;
        overflow: hidden;
        transition: var(--el-transition-duration-fast);

        &:hover {
          border-color: var(--el-color-primary);
        }
      }

      .avatar {
        width: 120px;
        height: 120px;
        display: block;
        object-fit: cover;
        border-radius: 8px;
      }

      .avatar-uploader-icon {
        font-size: 28px;
        color: #8c939d;
        width: 120px;
        height: 120px;
        text-align: center;
        line-height: 120px;
      }
    }

    .avatar-tips {
      flex: 1;
      padding-top: 8px;

      p {
        margin: 0 0 8px 0;
        color: var(--el-text-color-primary);
        font-size: 14px;
      }

      .tip-text {
        color: var(--el-text-color-secondary);
        font-size: 12px;
      }
    }
  }
}
</style>

