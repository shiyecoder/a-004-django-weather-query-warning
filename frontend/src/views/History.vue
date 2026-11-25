<template>
  <div class="history-container">
    <el-card class="history-card fade-in">
      <template #header>
        <div class="card-header">
          <el-icon><DataLine /></el-icon>
          <span>历史天气数据</span>
        </div>
      </template>
      
      <div class="search-form">
        <el-form :inline="true" :model="searchForm">
          <el-form-item label="城市">
            <el-autocomplete
              v-model="searchForm.city"
              :fetch-suggestions="fetchCitySuggestions"
              placeholder="输入城市名称查询（如：上海）"
              clearable
              style="width: 260px"
              @select="handleCitySuggestionSelect"
              @clear="handleCityClear"
            >
              <template #default="{ item }">
                <div style="display:flex;justify-content:space-between;">
                  <span>{{ item.city_name }}</span>
                  <span style="color:#909399;font-size:12px;">{{ item.province || '' }}</span>
                </div>
              </template>
            </el-autocomplete>
          </el-form-item>
          <el-form-item label="开始日期">
            <el-date-picker
              v-model="searchForm.startDate"
              type="date"
              placeholder="选择开始日期"
              format="YYYY-MM-DD"
              value-format="YYYY-MM-DD"
            />
          </el-form-item>
          <el-form-item label="结束日期">
            <el-date-picker
              v-model="searchForm.endDate"
              type="date"
              placeholder="选择结束日期"
              format="YYYY-MM-DD"
              value-format="YYYY-MM-DD"
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">查询</el-button>
            <el-button @click="handleReset">重置</el-button>
            <el-button type="success" @click="exportData" :disabled="!historyData.length">导出</el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- 统计信息 -->
      <el-card v-if="statistics" class="statistics-card">
        <template #header>统计信息</template>
        <div class="statistics-content">
          <div class="stat-item">
            <span class="stat-label">平均温度</span>
            <span class="stat-value">{{ statistics.avgTemp }}°C</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">最高温度</span>
            <span class="stat-value">{{ statistics.maxTemp }}°C</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">最低温度</span>
            <span class="stat-value">{{ statistics.minTemp }}°C</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">平均湿度</span>
            <span class="stat-value">{{ statistics.avgHumidity }}%</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">平均风速</span>
            <span class="stat-value">{{ statistics.avgWindSpeed }}m/s</span>
          </div>
        </div>
      </el-card>

      <!-- 图表 -->
      <el-card v-if="historyData.length > 0" class="chart-card">
        <template #header>天气趋势图</template>
        <div ref="chartContainer" class="chart-container"></div>
      </el-card>

      <!-- 数据表格 -->
      <el-table
        v-loading="loading"
        :data="historyData"
        stripe
        style="width: 100%"
        class="history-table"
      >
        <el-table-column prop="city_name" label="城市" width="120" />
        <el-table-column prop="data_time" label="时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.data_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="temperature" label="温度(°C)" width="100" />
        <el-table-column prop="humidity" label="湿度(%)" width="100" />
        <el-table-column prop="wind_speed" label="风速(m/s)" width="120" />
        <el-table-column prop="wind_direction" label="风向" width="100" />
        <el-table-column prop="pressure" label="气压(hPa)" width="120" />
        <el-table-column prop="weather_condition" label="天气状况" />
        <el-table-column prop="visibility" label="能见度(km)" width="120" />
      </el-table>

      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
        class="pagination"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, nextTick, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { DataLine } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import api from '@/api'

const searchForm = reactive({
  city: '',
  cityCode: '',
  startDate: '',
  endDate: '',
})

const loading = ref(false)
const historyData = ref([])
const statistics = ref(null)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)
const chartContainer = ref(null)
let chartInstance = null
const cities = ref([])
const loadingCities = ref(false)

onMounted(async () => {
  // 默认查询近 30 天，提高查到历史数据的概率
  const today = new Date()
  const past = new Date(today.getTime() - 30 * 24 * 60 * 60 * 1000)
  const fmt = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
  searchForm.startDate = fmt(past)
  searchForm.endDate = fmt(today)
  await loadCities()
})

async function loadCities() {
  if (loadingCities.value) return
  loadingCities.value = true
  try {
    const response = await api.get('/weather/cities/')
    const data = response.data || []
    cities.value = data.results || data
  } catch (error) {
    console.error('加载城市列表失败:', error)
  } finally {
    loadingCities.value = false
  }
}

// 快速本地过滤，多于0.5秒后调用后端搜索
let citySearchTimer = null
async function fetchCitySuggestions(queryString, cb) {
  const q = (queryString || '').trim()
  if (!q) {
    cb([])
    return
  }
  // 先从已加载的本地 cities 中过滤一下，提供即时反馈
  const local = cities.value.filter((c) =>
    (c.city_name || '').includes(q) || (c.province || '').includes(q)
  ).map((c) => ({ ...c, value: c.city_name }))

  if (citySearchTimer) clearTimeout(citySearchTimer)
  citySearchTimer = setTimeout(async () => {
    try {
      const response = await api.get('/weather/cities/search/', {
        params: { keyword: q },
      })
      const remoteList = Array.isArray(response.data) ? response.data : (response.data.results || [])
      // 合并本地与远端结果，按 city_code 去重
      const merged = []
      const seen = new Set()
      for (const item of [...local, ...remoteList]) {
        if (!item.city_code || seen.has(item.city_code)) continue
        seen.add(item.city_code)
        merged.push({ ...item, value: item.city_name })
      }
      cb(merged)
    } catch (error) {
      console.error('搜索城市失败:', error)
      cb(local)
    }
  }, 300)
}

function handleCitySuggestionSelect(item) {
  if (!item || !item.city_code) return
  searchForm.city = item.city_name
  searchForm.cityCode = item.city_code
}

function handleCityClear() {
  searchForm.city = ''
  searchForm.cityCode = ''
}

async function handleSearch() {
  if (!searchForm.cityCode) {
    // 如果用户输入了城市名但未点选提示项，先以其名称调用后端搜索一下
    const q = (searchForm.city || '').trim()
    if (q) {
      try {
        const response = await api.get('/weather/cities/search/', { params: { keyword: q } })
        const list = Array.isArray(response.data) ? response.data : (response.data.results || [])
        if (list.length) {
          searchForm.cityCode = list[0].city_code
          searchForm.city = list[0].city_name
        }
      } catch (e) {
        // ignore
      }
    }
    if (!searchForm.cityCode) {
      ElMessage.warning('请选择城市')
      return
    }
  }

  loading.value = true
  try {
    const params = {
      city_code: searchForm.cityCode,
    }
    if (searchForm.startDate) {
      params.start_date = searchForm.startDate
    }
    if (searchForm.endDate) {
      params.end_date = searchForm.endDate
    }

    const response = await api.get('/weather/history/', { params })
    historyData.value = (response.data || []).slice().sort(
      (a, b) => new Date(a.data_time) - new Date(b.data_time)
    )
    total.value = historyData.value.length

    if (!historyData.value.length) {
      ElMessage.info('该城市在所选时间范围内暂无历史数据，试试扩大日期范围或先在首页查询一次该城市')
    }

    // 计算统计信息
    calculateStatistics()

    // 绘制图表
    await nextTick()
    drawChart()
  } catch (error) {
    ElMessage.error('查询失败')
    console.error('Search history error:', error)
  } finally {
    loading.value = false
  }
}

function handleReset() {
  searchForm.city = ''
  searchForm.cityCode = ''
  searchForm.startDate = ''
  searchForm.endDate = ''
  historyData.value = []
  statistics.value = null
  if (chartInstance) {
    chartInstance.dispose()
    chartInstance = null
  }
}

function calculateStatistics() {
  if (historyData.value.length === 0) {
    statistics.value = null
    return
  }

  const temps = historyData.value.map((d) => parseFloat(d.temperature))
  const humidities = historyData.value.map((d) => parseInt(d.humidity))
  const windSpeeds = historyData.value.map((d) => parseFloat(d.wind_speed))

  statistics.value = {
    avgTemp: (temps.reduce((a, b) => a + b, 0) / temps.length).toFixed(2),
    maxTemp: Math.max(...temps).toFixed(2),
    minTemp: Math.min(...temps).toFixed(2),
    avgHumidity: (humidities.reduce((a, b) => a + b, 0) / humidities.length).toFixed(2),
    avgWindSpeed: (windSpeeds.reduce((a, b) => a + b, 0) / windSpeeds.length).toFixed(2),
  }
}

function drawChart() {
  if (!chartContainer.value || historyData.value.length === 0) return

  if (chartInstance) {
    chartInstance.dispose()
  }

  chartInstance = echarts.init(chartContainer.value)

  const dates = historyData.value.map((d) => formatDateTime(d.data_time))
  const temps = historyData.value.map((d) => parseFloat(d.temperature))
  const humidities = historyData.value.map((d) => parseInt(d.humidity))
  const windSpeeds = historyData.value.map((d) => parseFloat(d.wind_speed))

  const option = {
    title: {
      text: '天气趋势',
      left: 'center',
    },
    tooltip: {
      trigger: 'axis',
    },
    legend: {
      data: ['温度', '湿度', '风速'],
      top: 30,
    },
    grid: {
      top: 80,
    },
    xAxis: {
      type: 'category',
      data: dates,
      axisLabel: {
        rotate: 45,
      },
    },
    yAxis: [
      {
        type: 'value',
        name: '温度(°C) / 风速(m/s)',
        position: 'left',
      },
      {
        type: 'value',
        name: '湿度(%)',
        position: 'right',
        min: 0,
        max: 100,
      },
    ],
    series: [
      {
        name: '温度',
        type: 'line',
        data: temps,
        smooth: true,
        itemStyle: {
          color: '#409eff',
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
              { offset: 1, color: 'rgba(64, 158, 255, 0.1)' },
            ],
          },
        },
      },
      {
        name: '湿度',
        type: 'line',
        yAxisIndex: 1,
        data: humidities,
        smooth: true,
        itemStyle: {
          color: '#67c23a',
        },
      },
      {
        name: '风速',
        type: 'bar',
        data: windSpeeds,
        itemStyle: {
          color: 'rgba(230, 162, 60, 0.6)',
        },
      },
    ],
  }

  chartInstance.setOption(option)
}

function exportData() {
  if (historyData.value.length === 0) {
    ElMessage.warning('没有数据可导出')
    return
  }

  // 转换为CSV格式
  const headers = ['城市', '时间', '温度(°C)', '湿度(%)', '风速(m/s)', '风向', '气压(hPa)', '天气状况', '能见度(km)']
  const rows = historyData.value.map((d) => [
    d.city_name,
    formatDateTime(d.data_time),
    d.temperature,
    d.humidity,
    d.wind_speed,
    d.wind_direction,
    d.pressure,
    d.weather_condition,
    d.visibility || '',
  ])

  const csvContent = [
    headers.join(','),
    ...rows.map((row) => row.join(',')),
  ].join('\n')

  // 下载文件
  const blob = new Blob(['\uFEFF' + csvContent], { type: 'text/csv;charset=utf-8;' })
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = `天气历史数据_${new Date().toISOString().split('T')[0]}.csv`
  link.click()

  ElMessage.success('导出成功')
}

function formatDateTime(dateTime) {
  return new Date(dateTime).toLocaleString('zh-CN')
}

function formatDate(dateTime) {
  return new Date(dateTime).toLocaleDateString('zh-CN')
}

function handleSizeChange(val) {
  pageSize.value = val
  handleSearch()
}

function handlePageChange(val) {
  currentPage.value = val
  handleSearch()
}
</script>

<style scoped lang="scss">
.history-container {
  .history-card {
    .search-form {
      margin-bottom: 24px;
    }

    .statistics-card {
      margin-bottom: 24px;

      .statistics-content {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
        gap: 16px;

        .stat-item {
          text-align: center;
          padding: 16px;
          background: #f5f7fa;
          border-radius: 8px;

          .stat-label {
            display: block;
            color: #909399;
            font-size: 14px;
            margin-bottom: 8px;
          }

          .stat-value {
            display: block;
            font-size: 24px;
            font-weight: bold;
            color: #409eff;
          }
        }
      }
    }

    .chart-card {
      margin-bottom: 24px;

      .chart-container {
        width: 100%;
        height: 400px;
      }
    }

    .history-table {
      margin-bottom: 24px;
    }

    .pagination {
      display: flex;
      justify-content: center;
    }
  }

  .card-header {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 18px;
    font-weight: bold;
  }
}
</style>

