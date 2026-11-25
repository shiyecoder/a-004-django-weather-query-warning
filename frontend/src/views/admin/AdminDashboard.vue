<template>
  <div class="admin-dashboard">
    <el-row :gutter="16" class="stats-row">
      <el-col :xs="12" :sm="12" :md="6" v-for="card in statsCards" :key="card.key">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" :class="card.iconClass">
            <el-icon :size="24"><component :is="card.icon" /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">{{ card.label }}</div>
            <div class="stat-value">{{ card.value }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="bottom-row">
      <el-col :xs="24" :md="14">
        <el-card shadow="hover" class="panel">
          <template #header>
            <div class="panel-header">
              <span>最近城市查询</span>
            </div>
          </template>
          <el-table :data="recentWeather" size="small" height="320px">
            <el-table-column prop="city_name" label="城市" />
            <el-table-column prop="weather_condition" label="天气" />
            <el-table-column prop="temperature" label="温度(°C)" width="100" />
            <el-table-column prop="data_time" label="时间" width="180">
              <template #default="{ row }">
                {{ formatDateTime(row.data_time) }}
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <el-col :xs="24" :md="10">
        <el-card shadow="hover" class="panel">
          <template #header>
            <div class="panel-header">
              <span>活跃预警</span>
            </div>
          </template>
          <el-timeline v-if="activeWarnings.length > 0">
            <el-timeline-item
              v-for="item in activeWarnings"
              :key="item.id"
              :type="getWarningType(item.warning_level)"
              :timestamp="formatDateTime(item.issue_time)"
            >
              <div class="warning-item">
                <div class="warning-title">
                  {{ item.city_name }} - {{ item.warning_type }}
                </div>
                <div class="warning-content">
                  {{ item.warning_content }}
                </div>
              </div>
            </el-timeline-item>
          </el-timeline>
          <el-empty v-else description="当前没有活跃预警" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { ElMessage } from 'element-plus'
import {
  UserFilled,
  Location,
  Cloudy,
  Warning,
} from '@element-plus/icons-vue'
import api from '@/api'

const stats = ref({
  user_count: 0,
  city_count: 0,
  weather_data_count: 0,
  forecast_count: 0,
  active_warning_count: 0,
})

const recentWeather = ref([])
const activeWarnings = ref([])

const statsCards = computed(() => [
  {
    key: 'users',
    label: '注册用户',
    value: stats.value.user_count,
    icon: UserFilled,
    iconClass: 'icon-users',
  },
  {
    key: 'cities',
    label: '城市数量',
    value: stats.value.city_count,
    icon: Location,
    iconClass: 'icon-cities',
  },
  {
    key: 'weather',
    label: '天气记录',
    value: stats.value.weather_data_count,
    icon: Cloudy,
    iconClass: 'icon-weather',
  },
  {
    key: 'warnings',
    label: '活跃预警',
    value: stats.value.active_warning_count,
    icon: Warning,
    iconClass: 'icon-warnings',
  },
])

onMounted(async () => {
  await Promise.all([
    loadStats(),
    loadRecentWeather(),
    loadActiveWarnings(),
  ])
})

async function loadStats() {
  try {
    const [userRes, weatherRes] = await Promise.all([
      api.get('/auth/admin/users/'),
      api.get('/weather/stats/'),
    ])
    const users = userRes.data.results || userRes.data
    stats.value = {
      user_count: users.length,
      city_count: weatherRes.data.city_count,
      weather_data_count: weatherRes.data.weather_data_count,
      forecast_count: weatherRes.data.forecast_count,
      active_warning_count: weatherRes.data.active_warning_count,
    }
  } catch (error) {
    console.error('加载统计数据失败:', error)
    ElMessage.error('加载统计数据失败')
  }
}

async function loadRecentWeather() {
  try {
    // 这里简单示例：取某个默认城市的最近历史数据，可根据需要扩展为多城市
    const response = await api.get('/weather/history/', {
      params: { city_code: '101010100' }, // 示例：北京
    })
    const list = response.data || []
    recentWeather.value = list.slice(0, 10)
  } catch (error) {
    console.error('加载最近天气失败:', error)
  }
}

async function loadActiveWarnings() {
  try {
    // 简化：示例用一个默认城市的预警，可扩展为后台新接口聚合
    const response = await api.get('/weather/warnings/', {
      params: { city_code: '101010100' },
    })
    activeWarnings.value = response.data.warnings || []
  } catch (error) {
    console.error('加载预警失败:', error)
  }
}

function formatDateTime(dt) {
  if (!dt) return ''
  return new Date(dt).toLocaleString('zh-CN')
}

function getWarningType(level) {
  const map = {
    red: 'danger',
    orange: 'warning',
    yellow: 'warning',
    blue: 'info',
  }
  return map[level] || 'info'
}
</script>

<style scoped lang="scss">
.admin-dashboard {
  .stats-row {
    margin-bottom: 24px;
  }

  .stat-card {
    display: flex;
    align-items: center;
    gap: 16px;
  }

  .stat-icon {
    width: 48px;
    height: 48px;
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;

    &.icon-users {
      background: linear-gradient(135deg, #3b82f6, #1d4ed8);
    }
    &.icon-cities {
      background: linear-gradient(135deg, #22c55e, #15803d);
    }
    &.icon-weather {
      background: linear-gradient(135deg, #0ea5e9, #0369a1);
    }
    &.icon-warnings {
      background: linear-gradient(135deg, #f97316, #c2410c);
    }
  }

  .stat-content {
    .stat-label {
      font-size: 13px;
      color: #6b7280;
      margin-bottom: 4px;
    }
    .stat-value {
      font-size: 22px;
      font-weight: 700;
      color: #111827;
    }
  }

  .panel {
    height: 100%;
  }

  .panel-header {
    display: flex;
    align-items: center;
    font-weight: 600;
  }

  .warning-item {
    .warning-title {
      font-weight: 600;
      margin-bottom: 4px;
    }
    .warning-content {
      font-size: 13px;
      color: #6b7280;
    }
  }
}
</style>


