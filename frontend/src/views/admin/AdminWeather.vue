<template>
  <div class="admin-weather">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>天气数据管理（按城市查询历史记录）</span>
        </div>
      </template>
      <el-form inline :model="form" class="search-form">
        <el-form-item label="选择城市">
          <el-select
            v-model="form.city_code"
            placeholder="请选择城市"
            filterable
            clearable
            @visible-change="handleSelectVisible"
            style="width: 260px"
          >
            <el-option
              v-for="city in cities"
              :key="city.city_code"
              :label="`${city.city_name}（${city.province || '未知省份'}）`"
              :value="city.city_code"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="或城市编码">
          <el-input
            v-model="form.city_code"
            placeholder="例如：101010100（北京）"
            clearable
            @keyup.enter="loadHistory"
            style="width: 220px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadHistory">查询历史数据</el-button>
          <el-button @click="loadCities" text>刷新城市列表</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="history" border height="420px">
        <el-table-column prop="city_name" label="城市" width="140" />
        <el-table-column prop="data_time" label="时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.data_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="temperature" label="温度(°C)" width="120" />
        <el-table-column prop="weather_condition" label="天气状况" />
        <el-table-column prop="humidity" label="湿度(%)" width="100" />
        <el-table-column prop="wind_speed" label="风速(m/s)" width="110" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/api'

const form = reactive({
  city_code: '',
})

// 城市下拉数据
const cities = ref([])
const history = ref([])

onMounted(async () => {
  await loadCities()
})

async function loadCities() {
  console.log('[AdminWeather] loading cities...')
  try {
    const response = await api.get('/weather/cities/')
    // 兼容分页和非分页两种返回结构
    const data = response.data || []
    cities.value = data.results || data
    if (!cities.value.length) {
      ElMessage.info('当前还没有城市数据，请先在前台或地图页面查询并保存城市')
    }
  } catch (error) {
    console.error('加载城市列表失败:', error)
    ElMessage.error('加载城市列表失败，请稍后重试')
  }
}

function handleSelectVisible(visible) {
  if (visible && !cities.value.length) {
    loadCities()
  }
}

async function loadHistory() {
  if (!form.city_code) {
    ElMessage.warning('请先选择城市或输入城市编码')
    return
  }
  try {
    const response = await api.get('/weather/history/', {
      params: { city_code: form.city_code },
    })
    history.value = response.data || []
    if (history.value.length === 0) {
      ElMessage.info('没有历史数据，请先在前台查询该城市天气')
    }
  } catch (error) {
    console.error('加载历史数据失败:', error)
    ElMessage.error('加载历史数据失败')
  }
}

function formatDateTime(dt) {
  if (!dt) return ''
  return new Date(dt).toLocaleString('zh-CN')
}
</script>

<style scoped lang="scss">
.admin-weather {
  .card-header {
    display: flex;
    align-items: center;
    font-weight: 600;
  }

  .search-form {
    margin-bottom: 12px;
  }
}
</style>