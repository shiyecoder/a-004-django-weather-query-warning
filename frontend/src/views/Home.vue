<template>
  <div class="home-container">
    <!-- 顶部横幅区域 -->
    <div class="hero-section">
      <div class="hero-content">
        <div class="hero-brand">
          <div class="brand-logo-circle">
            <el-icon class="brand-icon"><Sunny /></el-icon>
          </div>
          <h1 class="hero-title">WeatherPro</h1>
          <p class="hero-subtitle">专业气象数据服务平台</p>
        </div>
        <div class="hero-features">
          <div class="hero-feature-item">
            <el-icon class="feature-icon"><DataLine /></el-icon>
            <span>实时数据</span>
          </div>
          <div class="hero-feature-item">
            <el-icon class="feature-icon"><Warning /></el-icon>
            <span>智能预警</span>
          </div>
          <div class="hero-feature-item">
            <el-icon class="feature-icon"><MapLocation /></el-icon>
            <span>地图查询</span>
          </div>
        </div>
      </div>
      <div class="hero-bg">
        <div class="cloud cloud-1"></div>
        <div class="cloud cloud-2"></div>
        <div class="cloud cloud-3"></div>
      </div>
    </div>

    <!-- 搜索栏 -->
    <div class="search-section">
      <div class="search-wrapper">
        <el-autocomplete
          v-model="searchCity"
          :fetch-suggestions="searchCities"
          placeholder="搜索城市名称..."
          class="city-search"
          size="large"
          @select="handleCitySelect"
          @keyup.enter="handleSearchEnter"
          clearable
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
          <template #default="{ item }">
            <div class="city-item">
              <el-icon class="city-icon"><Location /></el-icon>
              <div class="city-info">
                <span class="city-name">{{ item.city_name }}</span>
                <span class="city-province">{{ item.province }}</span>
              </div>
            </div>
          </template>
        </el-autocomplete>
        <el-button-group class="action-buttons">
          <el-button
            type="primary"
            size="large"
            :icon="LocationFilled"
            @click="loadCurrentLocationWeather"
            class="location-button"
          >
            当前位置
          </el-button>
          <el-dropdown trigger="click" @command="handleTemperatureUnitChange">
            <el-button type="primary" size="large" class="temp-unit-button">
              <span>{{ temperatureUnit === 'C' ? '°C' : '°F' }}</span>
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item :command="'C'">
                  <span style="display: flex; align-items: center; gap: 8px;">
                    <el-icon v-if="temperatureUnit === 'C'" style="color: #409eff;"><Check /></el-icon>
                    <span :style="{ fontWeight: temperatureUnit === 'C' ? '600' : 'normal' }">摄氏度 (°C)</span>
                  </span>
                </el-dropdown-item>
                <el-dropdown-item :command="'F'">
                  <span style="display: flex; align-items: center; gap: 8px;">
                    <el-icon v-if="temperatureUnit === 'F'" style="color: #409eff;"><Check /></el-icon>
                    <span :style="{ fontWeight: temperatureUnit === 'F' ? '600' : 'normal' }">华氏度 (°F)</span>
                  </span>
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </el-button-group>
      </div>
    </div>

    <!-- 热门城市 -->
    <div class="hot-cities-section">
      <div class="hot-cities-title">
        <h3>热门城市</h3>
        <p>快速查看热门城市天气</p>
      </div>
      <div class="hot-cities-list">
        <div
          v-for="city in hotCities"
          :key="city.city_code"
          class="hot-city-item"
          @click="handleHotCityClick(city)"
        >
          <el-icon class="city-icon"><Location /></el-icon>
          <span class="city-name">{{ city.city_name }}</span>
          <span class="city-province">{{ city.province }}</span>
        </div>
      </div>
    </div>

    <!-- 当前城市天气 -->
    <div v-if="currentWeather" class="weather-section">
      <!-- 实时天气卡片 -->
      <el-card class="weather-card current-weather fade-in">
        <div class="weather-header">
          <div class="city-info">
            <div class="city-name-wrapper">
              <h2>{{ currentCity.city_name }}</h2>
              <p class="city-province-text">{{ currentCity.province }}</p>
            </div>
            <div class="update-time" v-if="currentWeather.weather.update_time">
              更新于 {{ formatTime(currentWeather.weather.update_time) }}
            </div>
          </div>
          <el-button
            :icon="isFavorite ? StarFilled : Star"
            circle
            :type="isFavorite ? 'warning' : 'default'"
            class="favorite-button"
            @click="toggleFavorite"
          />
        </div>
        <div class="weather-main">
          <div class="temperature-section">
            <div class="temperature">
              <span class="temp-value">{{ formatTemperature(currentWeather.weather.temperature) }}</span>
              <span class="temp-unit">{{ temperatureUnit }}</span>
            </div>
            <div class="weather-info">
              <span class="weather-text">{{ currentWeather.weather.weather_condition }}</span>
              <span class="feels-like">体感 {{ formatTemperature(currentWeather.weather.feels_like || currentWeather.weather.temperature) }}{{ temperatureUnit === 'C' ? '°' : '°' }}</span>
              <span
                class="today-range"
                v-if="currentWeather.today_forecast || currentWeather.weather.max_temp != null"
              >
                <el-icon><Sort /></el-icon>
                今日 {{ formatTemperature(currentWeather.today_forecast?.min_temp ?? currentWeather.weather.min_temp) }}
                / {{ formatTemperature(currentWeather.today_forecast?.max_temp ?? currentWeather.weather.max_temp) }}
              </span>
            </div>
          </div>
          <div class="weather-icon-wrapper">
            <div class="weather-icon-bg"></div>
            <el-icon class="weather-icon" :size="140"><Sunny /></el-icon>
          </div>
        </div>
        <div class="weather-details">
          <div class="detail-item">
            <div class="detail-icon-wrapper">
              <el-icon class="detail-icon"><Drizzling /></el-icon>
            </div>
            <div class="detail-content">
              <span class="detail-label">湿度</span>
              <span class="detail-value">{{ currentWeather.weather.humidity }}%</span>
            </div>
          </div>
          <div class="detail-item">
            <div class="detail-icon-wrapper">
              <el-icon class="detail-icon"><WindPower /></el-icon>
            </div>
            <div class="detail-content">
              <span class="detail-label">风力</span>
              <span class="detail-value">{{ currentWeather.weather.wind_direction }} {{ currentWeather.weather.wind_speed }}m/s</span>
            </div>
          </div>
          <div class="detail-item">
            <div class="detail-icon-wrapper">
              <el-icon class="detail-icon"><Odometer /></el-icon>
            </div>
            <div class="detail-content">
              <span class="detail-label">气压</span>
              <span class="detail-value">{{ currentWeather.weather.pressure }}hPa</span>
            </div>
          </div>
          <div class="detail-item" v-if="currentWeather.weather.visibility">
            <div class="detail-icon-wrapper">
              <el-icon class="detail-icon"><View /></el-icon>
            </div>
            <div class="detail-content">
              <span class="detail-label">能见度</span>
              <span class="detail-value">{{ currentWeather.weather.visibility }}km</span>
            </div>
          </div>
        </div>
      </el-card>

      <!-- 预警信息 -->
      <el-card v-if="warnings.length > 0" class="weather-card warnings-card fade-in">
        <template #header>
          <div class="card-header">
            <div class="header-icon-wrapper warning-icon">
              <el-icon><Warning /></el-icon>
            </div>
            <div>
              <h3>天气预警</h3>
              <p class="header-subtitle">实时气象灾害提醒</p>
            </div>
          </div>
        </template>
        <div class="warnings-list">
          <div v-for="warning in warnings" :key="warning.id" class="warning-item">
            <div class="warning-badge">
              <el-tag :type="getWarningType(warning.warning_level)" size="large" effect="dark">
                {{ warning.warning_type }}
              </el-tag>
            </div>
            <div class="warning-content">
              <p class="warning-text">{{ warning.warning_content }}</p>
              <span class="warning-time">
                <el-icon><Clock /></el-icon>
                {{ formatTime(warning.issue_time) }}
              </span>
            </div>
          </div>
        </div>
      </el-card>

      <!-- 7天预报 -->
      <el-card class="weather-card forecast-card fade-in">
        <template #header>
          <div class="card-header">
            <div class="header-icon-wrapper forecast-icon">
              <el-icon><Calendar /></el-icon>
            </div>
            <div>
              <h3>7天天气预报</h3>
              <p class="header-subtitle">未来一周天气趋势</p>
            </div>
          </div>
        </template>
        <div class="forecast-list">
          <div
            v-for="forecast in forecasts"
            :key="forecast.id"
            class="forecast-item"
          >
            <div class="forecast-date">
              <div class="date">{{ formatDate(forecast.forecast_date) }}</div>
              <div class="weekday">{{ getWeekday(forecast.forecast_date) }}</div>
            </div>
            <div class="forecast-weather">
              <el-icon :size="36"><Sunny /></el-icon>
              <span class="weather-condition">{{ forecast.weather_condition }}</span>
            </div>
            <div class="forecast-temp">
              <span class="max-temp">{{ formatTemperature(forecast.max_temp) }}</span>
              <span class="temp-divider">/</span>
              <span class="min-temp">{{ formatTemperature(forecast.min_temp) }}</span>
            </div>
            <div class="forecast-wind">
              <el-icon><WindPower /></el-icon>
              <span>{{ forecast.wind_direction }} {{ forecast.wind_speed }}m/s</span>
            </div>
            <div class="forecast-humidity" v-if="forecast.humidity != null">
              <el-icon><Drizzling /></el-icon>
              <span>湿度 {{ forecast.humidity }}%</span>
            </div>
            <div class="forecast-precip">
              <el-icon><Umbrella /></el-icon>
              <span>降水 {{ forecast.precipitation_prob }}%</span>
            </div>
          </div>
        </div>
      </el-card>

      <!-- 空气质量 -->
      <el-card v-if="airQuality" class="weather-card air-quality-card fade-in">
        <template #header>
          <div class="card-header">
            <div class="header-icon-wrapper air-icon">
              <el-icon><Sunny /></el-icon>
            </div>
            <div>
              <h3>空气质量</h3>
              <p class="header-subtitle">实时空气质量指数</p>
            </div>
          </div>
        </template>
        <div class="air-quality-content">
          <div class="aqi-value">
            <div class="aqi-circle" :class="getAqiClass(airQuality.aqi)">
              <span class="aqi-number">{{ airQuality.aqi }}</span>
            </div>
            <div class="aqi-info">
              <span class="aqi-level">{{ airQuality.level }}</span>
              <span class="aqi-desc">{{ getAqiDesc(airQuality.aqi) }}</span>
            </div>
          </div>
          <div class="aqi-details">
            <div class="aqi-item">
              <div class="aqi-item-label">
                <span>PM2.5</span>
                <span class="aqi-item-value">{{ airQuality.pm2p5 }}</span>
              </div>
              <el-progress :percentage="getAqiPercentage(airQuality.pm2p5, 75)" :color="getAqiColor(airQuality.pm2p5, 75)" />
            </div>
            <div class="aqi-item">
              <div class="aqi-item-label">
                <span>PM10</span>
                <span class="aqi-item-value">{{ airQuality.pm10 }}</span>
              </div>
              <el-progress :percentage="getAqiPercentage(airQuality.pm10, 150)" :color="getAqiColor(airQuality.pm10, 150)" />
            </div>
            <div class="aqi-item">
              <div class="aqi-item-label">
                <span>NO₂</span>
                <span class="aqi-item-value">{{ airQuality.no2 }}</span>
              </div>
              <el-progress :percentage="getAqiPercentage(airQuality.no2, 200)" :color="getAqiColor(airQuality.no2, 200)" />
            </div>
            <div class="aqi-item">
              <div class="aqi-item-label">
                <span>O₃</span>
                <span class="aqi-item-value">{{ airQuality.o3 }}</span>
              </div>
              <el-progress :percentage="getAqiPercentage(airQuality.o3, 160)" :color="getAqiColor(airQuality.o3, 160)" />
            </div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 加载状态 -->
    <div v-else-if="loading" class="loading-state">
      <el-skeleton :rows="8" animated />
      <div class="loading-text">
        <el-icon class="loading-icon"><Loading /></el-icon>
        <span>正在加载天气数据...</span>
      </div>
    </div>

    <!-- 空状态 -->
    <div v-else class="empty-state">
      <el-empty description="请搜索城市查看天气信息">
        <template #image>
          <div class="empty-icon-wrapper">
            <el-icon class="empty-icon"><Search /></el-icon>
          </div>
        </template>
        <el-button type="primary" :icon="LocationFilled" @click="loadCurrentLocationWeather">
          获取当前位置天气
        </el-button>
      </el-empty>
    </div>

    <!-- 系统功能特性 -->
    <div class="features-section">
      <div class="features-title">
        <h2>系统功能</h2>
        <p>为您提供全方位的天气服务</p>
      </div>
      <div class="features-grid">
        <div class="feature-card">
          <div class="feature-card-icon">
            <el-icon><DataLine /></el-icon>
          </div>
          <h3>实时数据</h3>
          <p>精准的实时天气信息，包括温度、湿度、风力等详细数据</p>
        </div>
        <div class="feature-card">
          <div class="feature-card-icon">
            <el-icon><Warning /></el-icon>
          </div>
          <h3>智能预警</h3>
          <p>及时的气象灾害提醒，保障您的出行安全</p>
        </div>
        <div class="feature-card">
          <div class="feature-card-icon">
            <el-icon><MapLocation /></el-icon>
          </div>
          <h3>地图查询</h3>
          <p>支持地图可视化查询，直观了解各地天气情况</p>
        </div>
        <div class="feature-card">
          <div class="feature-card-icon">
            <el-icon><Calendar /></el-icon>
          </div>
          <h3>长期预报</h3>
          <p>7天天气预报，提前规划您的行程安排</p>
        </div>
        <div class="feature-card">
          <div class="feature-card-icon">
            <el-icon><Sunny /></el-icon>
          </div>
          <h3>空气质量</h3>
          <p>实时空气质量监测，关注您的健康生活</p>
        </div>
        <div class="feature-card">
          <div class="feature-card-icon">
            <el-icon><Star /></el-icon>
          </div>
          <h3>城市收藏</h3>
          <p>收藏常用城市，快速查看天气信息</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Sunny,
  Star,
  StarFilled,
  Drizzling,
  WindPower,
  Odometer,
  View,
  Warning,
  Calendar,
  Search,
  Location,
  LocationFilled,
  Clock,
  DataLine,
  MapLocation,
  Loading,
  ArrowDown,
  Check,
  Sort,
  Umbrella,
} from '@element-plus/icons-vue'
import api from '@/api'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const userStore = useUserStore()
const searchCity = ref('')
const currentCity = ref(null)
const currentWeather = ref(null)
const forecasts = ref([])
const warnings = ref([])
const airQuality = ref(null)
const isFavorite = ref(false)
const loading = ref(false)
const temperatureUnit = ref(userStore.user?.temperature_unit || 'C')

// 热门城市列表（使用数据库中已有的城市和常见城市编码）
const hotCities = ref([
  { city_name: '北京', city_code: '101010100', province: '北京市' },
  { city_name: '杭州', city_code: '101210101', province: '浙江省' },
  { city_name: '郑州', city_code: '101180101', province: '河南省' },
  { city_name: '哈尔滨', city_code: '101050101', province: '黑龙江省' },
  { city_name: '上海', city_code: '101020100', province: '上海市' },
  { city_name: '广州', city_code: '101280101', province: '广东省' },
  { city_name: '深圳', city_code: '101280601', province: '广东省' },
  { city_name: '成都', city_code: '101270101', province: '四川省' },
  { city_name: '武汉', city_code: '101200101', province: '湖北省' },
  { city_name: '西安', city_code: '101110101', province: '陕西省' },
  { city_name: '南京', city_code: '101190101', province: '江苏省' },
  { city_name: '天津', city_code: '101030100', province: '天津市' },
])

async function searchCities(queryString, cb) {
  if (!queryString || queryString.trim().length === 0) {
    cb([])
    return
  }
  
  try {
    const response = await api.get('/weather/cities/search/', {
      params: { keyword: queryString.trim() },
    })
    
    // 确保返回的是数组
    let cities = []
    if (Array.isArray(response.data)) {
      cities = response.data
    } else if (response.data && Array.isArray(response.data.results)) {
      cities = response.data.results
    }
    
    // 为每个城市添加value字段，用于autocomplete显示
    const formattedCities = cities.map(city => ({
      ...city,
      value: `${city.city_name}${city.province ? ` - ${city.province}` : ''}`,
    }))
    
    cb(formattedCities)
  } catch (error) {
    console.error('Search cities error:', error)
    ElMessage.error('搜索城市失败，请检查网络连接')
    cb([])
  }
}

async function handleCitySelect(item) {
  if (!item || !item.city_code) {
    ElMessage.warning('请选择有效的城市')
    return
  }
  
  // 更新搜索框显示值
  searchCity.value = item.value || `${item.city_name}${item.province ? ` - ${item.province}` : ''}`
  
  // 显示加载提示
  const loading = ElMessage({
    message: '正在加载天气数据...',
    type: 'info',
    duration: 0,
  })
  
  try {
    await loadWeatherData(item.city_code, item)
    loading.close()
    // 确保搜索框显示正确的城市名称
    if (currentCity.value) {
      searchCity.value = `${currentCity.value.city_name}${currentCity.value.province ? ` - ${currentCity.value.province}` : ''}`
    }
  } catch (error) {
    loading.close()
    ElMessage.error('加载天气数据失败')
    console.error('Load weather error:', error)
  }
}

// 处理热门城市点击
async function handleHotCityClick(city) {
  // 更新搜索框显示值
  searchCity.value = `${city.city_name}${city.province ? ` - ${city.province}` : ''}`
  
  // 显示加载提示
  const loading = ElMessage({
    message: `正在加载${city.city_name}的天气数据...`,
    type: 'info',
    duration: 0,
  })
  
  try {
    await loadWeatherData(city.city_code, city)
    loading.close()
    ElMessage.success(`已加载${city.city_name}的天气信息`)
    // 确保搜索框显示正确的城市名称
    if (currentCity.value) {
      searchCity.value = `${currentCity.value.city_name}${currentCity.value.province ? ` - ${currentCity.value.province}` : ''}`
    }
  } catch (error) {
    loading.close()
    ElMessage.error('加载天气数据失败')
    console.error('Load weather error:', error)
  }
}

// 处理回车搜索
async function handleSearchEnter() {
  const query = searchCity.value?.trim()
  if (!query) {
    ElMessage.warning('请输入城市名称')
    return
  }
  
  // 搜索城市
  const cities = await new Promise((resolve) => {
    searchCities(query, (results) => {
      resolve(results || [])
    })
  })
  
  if (cities.length === 0) {
    ElMessage.warning('未找到匹配的城市，请尝试其他关键词')
    return
  }
  
  // 选择第一个匹配的城市
  await handleCitySelect(cities[0])
}

async function loadWeatherData(cityCode, cityInfo = null, showSuccessMessage = true) {
  if (!cityCode) {
    ElMessage.error('城市编码不能为空')
    return
  }
  
  loading.value = true
  try {
    console.log('loadWeatherData 开始，cityCode:', cityCode, 'cityInfo:', cityInfo)
    
    // 如果提供了城市信息，先设置当前城市
    if (cityInfo) {
      currentCity.value = {
        city_name: cityInfo.city_name,
        city_code: cityInfo.city_code,
        province: cityInfo.province,
        longitude: cityInfo.longitude,
        latitude: cityInfo.latitude,
      }
      console.log('设置当前城市:', currentCity.value)
    }
    
    // 加载实时天气
    console.log('请求实时天气API...')
    const weatherResponse = await api.get('/weather/real_time/', {
      params: { city_code: cityCode },
    })
    
    console.log('实时天气API响应:', weatherResponse.data)
    
    if (!weatherResponse.data || !weatherResponse.data.weather) {
      throw new Error('天气数据格式错误')
    }
    
    currentWeather.value = weatherResponse.data
    if (weatherResponse.data.city) {
      currentCity.value = weatherResponse.data.city
    }
    airQuality.value = weatherResponse.data.air_quality || null
    
    console.log('实时天气数据已设置:', currentWeather.value)

    // 加载7天预报
    try {
      console.log('请求7天预报API...')
      const forecastResponse = await api.get('/weather/forecast/', {
        params: { city_code: cityCode, days: 7 },
      })
      forecasts.value = forecastResponse.data?.forecasts || []
      console.log('7天预报数据已设置:', forecasts.value)
    } catch (error) {
      console.warn('加载天气预报失败:', error)
      forecasts.value = []
    }

    // 加载预警
    try {
      console.log('请求预警API...')
      const warningResponse = await api.get('/weather/warnings/', {
        params: { city_code: cityCode },
      })
      warnings.value = warningResponse.data?.warnings || []
      console.log('预警数据已设置:', warnings.value)
    } catch (error) {
      console.warn('加载预警失败:', error)
      warnings.value = []
    }

    // 检查是否收藏
    checkFavorite()

    // 更新搜索框显示当前城市
    if (currentCity.value) {
      searchCity.value = `${currentCity.value.city_name}${currentCity.value.province ? ` - ${currentCity.value.province}` : ''}`
    }

    if (showSuccessMessage) {
      ElMessage.success('天气数据加载成功')
    }
    
    console.log('loadWeatherData 完成')
  } catch (error) {
    const errorMsg = error.response?.data?.error || error.message || '加载天气数据失败'
    ElMessage.error(errorMsg)
    console.error('Load weather error:', error)
    console.error('Error details:', {
      status: error.response?.status,
      data: error.response?.data,
      cityCode,
    })
    throw error // 重新抛出错误，让调用者知道失败了
  } finally {
    loading.value = false
  }
}

async function checkFavorite() {
  if (!currentCity.value) return
  try {
    const response = await api.get('/auth/favorites/')
    const favorites = response.data.results || response.data
    isFavorite.value = favorites.some(
      (f) => f.city_code === currentCity.value.city_code
    )
  } catch (error) {
    console.error('Check favorite error:', error)
  }
}

async function toggleFavorite() {
  if (!currentCity.value) return
  try {
    if (isFavorite.value) {
      // 取消收藏
      const response = await api.get('/auth/favorites/')
      const favorites = response.data.results || response.data
      const favorite = favorites.find(
        (f) => f.city_code === currentCity.value.city_code
      )
      if (favorite) {
        await api.delete(`/auth/favorites/${favorite.id}/`)
        isFavorite.value = false
        ElMessage.success('已取消收藏')
      }
    } else {
      // 添加收藏
      await api.post('/auth/favorites/', {
        city_name: currentCity.value.city_name,
        city_code: currentCity.value.city_code,
        province: currentCity.value.province,
        longitude: currentCity.value.longitude,
        latitude: currentCity.value.latitude,
      })
      isFavorite.value = true
      ElMessage.success('已添加到收藏')
    }
  } catch (error) {
    ElMessage.error('操作失败')
    console.error('Toggle favorite error:', error)
  }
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

function formatTime(time) {
  return new Date(time).toLocaleString('zh-CN')
}

function formatDate(date) {
  const d = new Date(date)
  return `${d.getMonth() + 1}/${d.getDate()}`
}

function getWeekday(date) {
  const weekdays = ['日', '一', '二', '三', '四', '五', '六']
  const d = new Date(date)
  return `周${weekdays[d.getDay()]}`
}

function getAqiClass(aqi) {
  if (aqi <= 50) return 'aqi-excellent'
  if (aqi <= 100) return 'aqi-good'
  if (aqi <= 150) return 'aqi-moderate'
  if (aqi <= 200) return 'aqi-unhealthy'
  if (aqi <= 300) return 'aqi-very-unhealthy'
  return 'aqi-hazardous'
}

function getAqiDesc(aqi) {
  if (aqi <= 50) return '优'
  if (aqi <= 100) return '良'
  if (aqi <= 150) return '轻度污染'
  if (aqi <= 200) return '中度污染'
  if (aqi <= 300) return '重度污染'
  return '严重污染'
}

function getAqiPercentage(value, max) {
  return Math.min((value / max) * 100, 100)
}

function getAqiColor(value, max) {
  const percentage = (value / max) * 100
  if (percentage <= 50) return '#67c23a'
  if (percentage <= 75) return '#e6a23c'
  return '#f56c6c'
}

// 温度转换函数
function celsiusToFahrenheit(celsius) {
  return Math.round((celsius * 9/5 + 32) * 10) / 10
}

function fahrenheitToCelsius(fahrenheit) {
  return Math.round(((fahrenheit - 32) * 5/9) * 10) / 10
}

// 格式化温度显示
function formatTemperature(temp) {
  if (temp === null || temp === undefined) return '--'
  const numTemp = typeof temp === 'string' ? parseFloat(temp) : temp
  if (isNaN(numTemp)) return '--'
  
  if (temperatureUnit.value === 'F') {
    return `${celsiusToFahrenheit(numTemp)}°`
  }
  return `${Math.round(numTemp)}°`
}

// 切换温度单位
async function handleTemperatureUnitChange(unit) {
  if (temperatureUnit.value === unit) return
  
  temperatureUnit.value = unit
  
  // 保存到用户设置
  if (userStore.user) {
    try {
      await userStore.updateSettings({
        temperature_unit: unit,
      })
      // 更新用户store中的用户信息
      if (userStore.user) {
        userStore.user.temperature_unit = unit
      }
    } catch (error) {
      console.error('保存温度单位设置失败:', error)
    }
  } else {
    // 未登录用户，保存到localStorage
    localStorage.setItem('temperature_unit', unit)
  }
}

// 使用IP定位获取城市天气（优先使用缓存数据）
async function loadWeatherByIP() {
  try {
    // 1) 先用缓存，避免多余请求和加载闪烁
    if (userStore.isWeatherCacheValid() && userStore.cachedCityInfo && userStore.cachedWeatherData) {
      console.log('使用缓存的天气数据')
      const cityInfo = userStore.cachedCityInfo
      
      // 直接使用缓存的数据设置页面状态
      currentCity.value = {
        city_name: cityInfo.city_name,
        city_code: cityInfo.city_code,
        province: cityInfo.province,
        longitude: cityInfo.longitude,
        latitude: cityInfo.latitude,
      }
      
      currentWeather.value = userStore.cachedWeatherData
      if (userStore.cachedWeatherData.city) {
        currentCity.value = userStore.cachedWeatherData.city
      }
      airQuality.value = userStore.cachedWeatherData.air_quality || null
      forecasts.value = userStore.cachedForecasts || []
      warnings.value = userStore.cachedWarnings || []
      
      // 更新搜索框显示当前城市
      if (currentCity.value) {
        searchCity.value = `${currentCity.value.city_name}${currentCity.value.province ? ` - ${currentCity.value.province}` : ''}`
      }
      
      // 检查是否收藏
      checkFavorite()
      
      ElMessage.success(`已自动加载${cityInfo.city_name}的天气信息`)
      return true
    }
    
    // 2) 无缓存再进入网络请求阶段，显示加载
    loading.value = true
    console.log('缓存无效或不存在，重新获取数据...')
    
    // 优先使用已缓存的IP地址
    let ip = userStore.userIP
    
    // 如果没有缓存的IP，尝试获取
    if (!ip) {
      console.log('开始获取IP地址...')
      ip = await userStore.fetchUserIP()
    } else {
      console.log('使用缓存的IP地址:', ip)
    }
    
    if (!ip) {
      console.warn('无法获取IP地址')
      return false
    }
    
    console.log('开始IP定位...')
    
    // 根据IP地址定位城市
    const ipLocationResponse = await api.get('/weather/amap/ip_location/', {
      params: { ip: ip }
    })
    console.log('IP定位API响应:', ipLocationResponse.data)
    const locationData = ipLocationResponse.data
    
    if (locationData && locationData.city_info && locationData.city_info.city_code) {
      const cityInfo = locationData.city_info
      console.log('使用IP定位的城市信息:', cityInfo)
      await loadWeatherData(cityInfo.city_code, cityInfo, false)
      ElMessage.success(`已自动加载${cityInfo.city_name}的天气信息`)
      return true
    } else if (locationData && locationData.city) {
      // 如果没有city_info，尝试搜索城市
      const cityName = locationData.city.replace('市', '').replace('县', '').replace('区', '')
      console.log('IP定位返回城市，搜索城市:', cityName)
      
      const cities = await new Promise((resolve) => {
        searchCities(cityName, (results) => {
          console.log('IP定位城市搜索结果:', results)
          resolve(results || [])
        })
      })
      
      if (cities && cities.length > 0) {
        const matchedCity = cities.find(
          (c) => locationData.province && c.province && locationData.province.includes(c.province)
        ) || cities[0]
        
        console.log('IP定位匹配的城市:', matchedCity)
        await loadWeatherData(matchedCity.city_code, matchedCity, false)
        ElMessage.success(`已自动加载${matchedCity.city_name}的天气信息`)
        return true
      } else {
        console.warn('IP定位未找到匹配的城市')
      }
    } else {
      console.warn('IP定位未返回有效的城市信息')
    }
  } catch (error) {
    console.error('IP定位失败:', error)
    console.error('错误详情:', {
      message: error.message,
      response: error.response?.data,
      status: error.response?.status,
    })
  } finally {
    loading.value = false
  }
  return false
}

// 获取当前位置并加载天气
async function loadCurrentLocationWeather() {
  // 显示加载提示
  const loadingMessage = ElMessage({
    message: '正在获取当前位置...',
    type: 'info',
    duration: 0,
  })
  
  try {
    // 先尝试使用浏览器Geolocation API获取精确位置
    if (navigator.geolocation) {
      return new Promise((resolve) => {
        navigator.geolocation.getCurrentPosition(
          async (position) => {
            console.log('Geolocation获取位置成功:', {
              longitude: position.coords.longitude,
              latitude: position.coords.latitude,
            })
            
            loadingMessage.message = '正在定位城市...'
            
            try {
              // 使用高德地图逆地理编码获取城市信息
              console.log('开始调用逆地理编码API...')
              const reverseGeocodeResponse = await api.get('/weather/amap/reverse_geocode/', {
                params: {
                  longitude: position.coords.longitude,
                  latitude: position.coords.latitude,
                },
              })
              
              console.log('逆地理编码API响应:', reverseGeocodeResponse.data)
              const locationData = reverseGeocodeResponse.data
              
              if (locationData && locationData.city) {
                // 搜索城市
                const cityName = locationData.city.replace('市', '').replace('县', '').replace('区', '')
                console.log('搜索城市:', cityName)
                
                loadingMessage.message = `正在搜索${cityName}...`
                
                const cities = await new Promise((resolve) => {
                  searchCities(cityName, (results) => {
                    console.log('城市搜索结果:', results)
                    resolve(results || [])
                  })
                })
                
                if (cities && cities.length > 0) {
                  // 优先匹配省份相同的城市
                  const matchedCity = cities.find(
                    (c) => locationData.province && c.province && locationData.province.includes(c.province)
                  ) || cities[0]
                  
                  console.log('匹配的城市:', matchedCity)
                  console.log('开始加载天气数据...')
                  
                  loadingMessage.message = `正在加载${matchedCity.city_name}的天气数据...`
                  
                  await loadWeatherData(matchedCity.city_code, matchedCity, false)
                  loadingMessage.close()
                  ElMessage.success(`已自动加载${matchedCity.city_name}的天气信息`)
                  console.log('天气数据加载完成')
                  resolve(true)
                  return
                } else {
                  console.warn('未找到匹配的城市，尝试IP定位')
                  loadingMessage.message = '未找到匹配城市，尝试IP定位...'
                }
              } else {
                console.warn('逆地理编码未返回城市信息，尝试IP定位')
                loadingMessage.message = '定位失败，尝试IP定位...'
              }
            } catch (error) {
              console.error('使用Geolocation获取位置失败:', error)
              console.error('错误详情:', {
                message: error.message,
                response: error.response?.data,
                status: error.response?.status,
              })
              loadingMessage.message = '定位失败，尝试IP定位...'
            }
            
            // 如果Geolocation获取城市失败，尝试IP定位
            console.log('尝试使用IP定位...')
            const ipResult = await loadWeatherByIP()
            loadingMessage.close()
            if (ipResult) {
              ElMessage.success('已通过IP定位加载天气信息')
            } else {
              ElMessage.warning('定位失败，请手动搜索城市')
            }
            resolve(ipResult)
          },
          async (error) => {
            console.warn('Geolocation获取位置失败:', error)
            loadingMessage.message = 'GPS定位失败，尝试IP定位...'
            
            let errorMsg = '定位失败'
            switch (error.code) {
              case error.PERMISSION_DENIED:
                errorMsg = '定位权限被拒绝，请允许位置访问'
                break
              case error.POSITION_UNAVAILABLE:
                errorMsg = '无法获取位置信息'
                break
              case error.TIMEOUT:
                errorMsg = '定位请求超时'
                break
            }
            
            // 如果用户拒绝或Geolocation失败，使用IP定位
            const ipResult = await loadWeatherByIP()
            loadingMessage.close()
            if (ipResult) {
              ElMessage.success('已通过IP定位加载天气信息')
            } else {
              ElMessage.warning(errorMsg + '，请手动搜索城市')
            }
            resolve(ipResult)
          },
          { timeout: 10000, enableHighAccuracy: true }
        )
      })
    } else {
      // 浏览器不支持Geolocation，直接使用IP定位
      console.log('浏览器不支持Geolocation，使用IP定位')
      loadingMessage.message = '浏览器不支持GPS定位，使用IP定位...'
      const ipResult = await loadWeatherByIP()
      loadingMessage.close()
      if (ipResult) {
        ElMessage.success('已通过IP定位加载天气信息')
      } else {
        ElMessage.warning('定位失败，请手动搜索城市')
      }
      return ipResult
    }
  } catch (error) {
    loadingMessage.close()
    console.error('获取当前位置失败:', error)
    ElMessage.error('获取当前位置失败，请手动搜索城市')
    return false
  }
}

onMounted(async () => {
  // 确保用户信息已加载
  if (!userStore.user && userStore.token) {
    try {
      await userStore.fetchProfile()
    } catch (error) {
      console.warn('获取用户信息失败:', error)
    }
  }
  
  // 初始化温度单位
  function initTemperatureUnit() {
    if (userStore.user?.temperature_unit) {
      temperatureUnit.value = userStore.user.temperature_unit
    } else {
      // 检查localStorage中的设置（未登录用户）
      const savedUnit = localStorage.getItem('temperature_unit')
      if (savedUnit) {
        temperatureUnit.value = savedUnit
      }
    }
  }
  
  initTemperatureUnit()
  
  // 监听用户信息变化，同步温度单位
  watch(() => userStore.user?.temperature_unit, (newUnit) => {
    if (newUnit) {
      temperatureUnit.value = newUnit
    }
  })
  
  // 优先处理URL query中的city_code（从收藏/其他页跳转来）
  if (route.query.city_code) {
    try {
      await loadWeatherData(String(route.query.city_code), null, false)
      return
    } catch (error) {
      console.warn('根据query.city_code加载天气失败:', error)
    }
  }

  // 如果有默认城市，优先加载默认城市天气
  if (userStore.user?.default_city) {
    try {
      searchCity.value = userStore.user.default_city
      // 使用Promise包装searchCities回调
      const cities = await new Promise((resolve) => {
        searchCities(userStore.user.default_city, (results) => {
          resolve(results || [])
        })
      })
      if (cities && cities.length > 0) {
        await handleCitySelect(cities[0])
        return // 如果成功加载默认城市，就不加载IP定位了
      }
    } catch (error) {
      console.error('加载默认城市失败:', error)
    }
  }
  
  // 如果没有默认城市或加载失败，根据IP地址自动加载天气
  if (!currentWeather.value) {
    const ok = await loadWeatherByIP()
    // IP定位完全失败时，回退到默认城市（北京）以免首页空白
    if (!ok && !currentWeather.value) {
      try {
        await loadWeatherData('101010100', {
          city_name: '北京',
          city_code: '101010100',
          province: '北京市',
        }, false)
      } catch (e) {
        console.warn('默认城市加载失败:', e)
      }
    }
  }
})
</script>

<style scoped lang="scss">
.home-container {
  min-height: 100vh;
  background: linear-gradient(180deg, #f5f7fa 0%, #ffffff 100%);

  // 顶部横幅区域
  .hero-section {
    position: relative;
    background: linear-gradient(135deg, #1e3c72 0%, #2a5298 50%, #3b6cb0 100%);
    padding: 60px 24px;
    margin: -24px -24px 40px -24px;
    overflow: hidden;
    border-radius: 0 0 24px 24px;

    .hero-content {
      position: relative;
      z-index: 2;
      max-width: 1400px;
      margin: 0 auto;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 32px;
    }

    .hero-brand {
      .brand-logo-circle {
        width: 64px;
        height: 64px;
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(10px);
        border-radius: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 20px;
        border: 1px solid rgba(255, 255, 255, 0.2);

        .brand-icon {
          font-size: 32px;
          color: #fff;
        }
      }

      .hero-title {
        font-size: 36px;
        font-weight: 700;
        color: #fff;
        margin-bottom: 8px;
        letter-spacing: -0.5px;
      }

      .hero-subtitle {
        font-size: 16px;
        color: rgba(255, 255, 255, 0.8);
        font-weight: 400;
      }
    }

    .hero-features {
      display: flex;
      gap: 32px;
      flex-wrap: wrap;

      .hero-feature-item {
        display: flex;
        align-items: center;
        gap: 8px;
        color: rgba(255, 255, 255, 0.9);
        font-size: 15px;
        font-weight: 500;

        .feature-icon {
          font-size: 20px;
        }
      }
    }

    .hero-bg {
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      z-index: 1;
      opacity: 0.1;

      .cloud {
        position: absolute;
        background: #fff;
        border-radius: 50px;
        opacity: 0.3;

        &::before,
        &::after {
          content: '';
          position: absolute;
          background: #fff;
          border-radius: 50px;
        }

        &.cloud-1 {
          width: 120px;
          height: 40px;
          top: 20%;
          left: 10%;
          animation: float 20s infinite ease-in-out;

          &::before {
            width: 80px;
            height: 80px;
            top: -40px;
            left: 10px;
          }

          &::after {
            width: 60px;
            height: 60px;
            top: -30px;
            right: 10px;
          }
        }

        &.cloud-2 {
          width: 100px;
          height: 35px;
          top: 60%;
          right: 15%;
          animation: float 25s infinite ease-in-out reverse;

          &::before {
            width: 70px;
            height: 70px;
            top: -35px;
            left: 5px;
          }

          &::after {
            width: 50px;
            height: 50px;
            top: -25px;
            right: 5px;
          }
        }

        &.cloud-3 {
          width: 80px;
          height: 30px;
          bottom: 15%;
          left: 20%;
          animation: float 30s infinite ease-in-out;

          &::before {
            width: 60px;
            height: 60px;
            top: -30px;
            left: 5px;
          }

          &::after {
            width: 40px;
            height: 40px;
            top: -20px;
            right: 5px;
          }
        }
      }
    }
  }

  @keyframes float {
    0%, 100% {
      transform: translateY(0) translateX(0);
    }
    50% {
      transform: translateY(-20px) translateX(10px);
    }
  }

  // 搜索区域
  .search-section {
    margin-bottom: 32px;

    .search-wrapper {
      max-width: 800px;
      margin: 0 auto;
      display: flex;
      gap: 12px;
      align-items: center;
      flex-wrap: nowrap;

      .city-search {
        flex: 1;

        :deep(.el-input__wrapper) {
          border-radius: 12px;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
          transition: all 0.3s;

          &:hover {
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
          }

          &.is-focus {
            box-shadow: 0 0 0 3px rgba(64, 158, 255, 0.1);
          }
        }
      }

      .action-buttons {
        display: flex;
        gap: 0;
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
        flex-shrink: 0;

        .location-button {
          height: 40px;
          border-radius: 12px 0 0 12px;
          font-weight: 500;
          white-space: nowrap;
          border-right: 1px solid rgba(255, 255, 255, 0.2);
          padding: 0 20px;
          flex-shrink: 0;
        }

        .temp-unit-button {
          height: 40px;
          border-radius: 0 12px 12px 0;
          font-weight: 500;
          min-width: 80px;
          width: 80px;
          padding: 0 12px;
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 6px;
          flex-shrink: 0;

          span {
            font-size: 15px;
            flex-shrink: 0;
          }

          .el-icon--right {
            font-size: 14px;
            flex-shrink: 0;
          }
        }
      }
    }
  }

  .weather-section {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
    gap: 24px;
    margin-bottom: 60px;
  }

  .current-weather {
    grid-column: 1 / -1;
    background: linear-gradient(135deg, rgba(64, 158, 255, 0.05) 0%, rgba(103, 194, 58, 0.05) 100%);
    border: 1px solid rgba(64, 158, 255, 0.1);

    .weather-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: 32px;
      padding-bottom: 24px;
      border-bottom: 1px solid rgba(0, 0, 0, 0.06);

      .city-info {
        flex: 1;

        .city-name-wrapper {
          h2 {
            font-size: 32px;
            font-weight: 700;
            color: #1a1a1a;
            margin-bottom: 8px;
            letter-spacing: -0.5px;
          }

          .city-province-text {
            color: #6b7280;
            font-size: 15px;
          }
        }

        .update-time {
          margin-top: 8px;
          font-size: 13px;
          color: #9ca3af;
        }
      }

      .favorite-button {
        width: 44px;
        height: 44px;
        font-size: 20px;
      }
    }

    .weather-main {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 40px;
      padding: 24px 0;

      .temperature-section {
        .temperature {
          display: flex;
          align-items: flex-start;
          gap: 4px;
          margin-bottom: 12px;

          .temp-value {
            font-size: 96px;
            font-weight: 700;
            background: linear-gradient(135deg, #409eff 0%, #337ecc 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            line-height: 1;
          }

          .temp-unit {
            font-size: 32px;
            font-weight: 500;
            color: #6b7280;
            margin-top: 8px;
          }
        }

        .weather-info {
          display: flex;
          flex-direction: column;
          gap: 4px;

          .weather-text {
            font-size: 22px;
            font-weight: 600;
            color: #374151;
          }

          .feels-like {
            font-size: 15px;
            color: #6b7280;
          }
        }
      }

      .weather-icon-wrapper {
        position: relative;

        .weather-icon-bg {
          position: absolute;
          width: 180px;
          height: 180px;
          background: linear-gradient(135deg, rgba(64, 158, 255, 0.1) 0%, rgba(103, 194, 58, 0.1) 100%);
          border-radius: 50%;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
        }

        .weather-icon {
          position: relative;
          z-index: 1;
          color: #409eff;
        }
      }
    }

    .weather-details {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 20px;

      .detail-item {
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 16px;
        background: rgba(255, 255, 255, 0.6);
        border-radius: 12px;
        transition: all 0.3s;

        &:hover {
          background: rgba(255, 255, 255, 0.9);
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        }

        .detail-icon-wrapper {
          width: 48px;
          height: 48px;
          background: linear-gradient(135deg, #409eff 0%, #337ecc 100%);
          border-radius: 12px;
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;

          .detail-icon {
            font-size: 24px;
            color: #fff;
          }
        }

        .detail-content {
          display: flex;
          flex-direction: column;
          gap: 4px;

          .detail-label {
            font-size: 13px;
            color: #6b7280;
          }

          .detail-value {
            font-size: 16px;
            font-weight: 600;
            color: #1a1a1a;
          }
        }
      }
    }
  }

  .warnings-card {
    .card-header {
      display: flex;
      align-items: center;
      gap: 12px;

      .header-icon-wrapper {
        width: 48px;
        height: 48px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;

        &.warning-icon {
          background: linear-gradient(135deg, #f56c6c 0%, #e53e3e 100%);

          .el-icon {
            font-size: 24px;
            color: #fff;
          }
        }
      }

      h3 {
        font-size: 20px;
        font-weight: 700;
        color: #1a1a1a;
        margin-bottom: 4px;
      }

      .header-subtitle {
        font-size: 13px;
        color: #6b7280;
      }
    }

    .warnings-list {
      .warning-item {
        display: flex;
        gap: 16px;
        padding: 20px;
        background: linear-gradient(135deg, rgba(245, 108, 108, 0.05) 0%, rgba(229, 62, 62, 0.05) 100%);
        border-left: 4px solid #f56c6c;
        border-radius: 12px;
        margin-bottom: 16px;
        transition: all 0.3s;

        &:hover {
          transform: translateX(4px);
          box-shadow: 0 4px 12px rgba(245, 108, 108, 0.15);
        }

        .warning-badge {
          flex-shrink: 0;
        }

        .warning-content {
          flex: 1;

          .warning-text {
            margin: 8px 0 12px 0;
            color: #374151;
            font-size: 15px;
            line-height: 1.6;
          }

          .warning-time {
            display: flex;
            align-items: center;
            gap: 6px;
            font-size: 13px;
            color: #6b7280;

            .el-icon {
              font-size: 14px;
            }
          }
        }
      }
    }
  }

  .forecast-card {
    grid-column: 1 / -1;

    .card-header {
      display: flex;
      align-items: center;
      gap: 12px;

      .header-icon-wrapper {
        width: 48px;
        height: 48px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;

        &.forecast-icon {
          background: linear-gradient(135deg, #409eff 0%, #337ecc 100%);

          .el-icon {
            font-size: 24px;
            color: #fff;
          }
        }
      }

      h3 {
        font-size: 20px;
        font-weight: 700;
        color: #1a1a1a;
        margin-bottom: 4px;
      }

      .header-subtitle {
        font-size: 13px;
        color: #6b7280;
      }
    }

    .forecast-list {
      display: grid;
      gap: 12px;

      .forecast-item {
        display: grid;
        grid-template-columns: 140px minmax(0, 1fr) minmax(0, 1fr) minmax(0, 1fr) minmax(0, 1fr);
        column-gap: 16px;
        row-gap: 8px;
        align-items: center;
        padding: 20px;
        background: rgba(255, 255, 255, 0.6);
        border-radius: 12px;
        transition: all 0.3s;

        &:hover {
          background: rgba(255, 255, 255, 0.9);
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        }

        .forecast-date {
          .date {
            font-size: 18px;
            font-weight: 700;
            color: #1a1a1a;
            margin-bottom: 4px;
          }

          .weekday {
            font-size: 13px;
            color: #6b7280;
          }
        }

        .forecast-weather {
          display: flex;
          align-items: center;
          gap: 8px;
          min-width: 0;

          .weather-condition {
            font-size: 15px;
            color: #374151;
            font-weight: 500;
            white-space: nowrap;
          }
        }

        .forecast-temp {
          display: flex;
          align-items: center;
          gap: 4px;

          .max-temp {
            font-size: 20px;
            font-weight: 700;
            color: #1a1a1a;
          }

          .temp-divider {
            color: #9ca3af;
            margin: 0 4px;
          }

          .min-temp {
            font-size: 18px;
            color: #6b7280;
          }
        }

        .forecast-wind {
          display: flex;
          align-items: center;
          gap: 6px;
          font-size: 14px;
          color: #6b7280;
          min-width: 0;
          white-space: nowrap;

          .el-icon {
            font-size: 16px;
          }
        }

        .forecast-precip {
          display: flex;
          align-items: center;
          gap: 6px;
          font-size: 14px;
          color: #6b7280;
          min-width: 0;
          white-space: nowrap;

          .el-icon {
            font-size: 16px;
          }
        }
      }
    }
  }

  .air-quality-card {
    .card-header {
      display: flex;
      align-items: center;
      gap: 12px;

      .header-icon-wrapper {
        width: 48px;
        height: 48px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;

        &.air-icon {
          background: linear-gradient(135deg, #67c23a 0%, #529b2e 100%);

          .el-icon {
            font-size: 24px;
            color: #fff;
          }
        }
      }

      h3 {
        font-size: 20px;
        font-weight: 700;
        color: #1a1a1a;
        margin-bottom: 4px;
      }

      .header-subtitle {
        font-size: 13px;
        color: #6b7280;
      }
    }

    .air-quality-content {
      .aqi-value {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 32px;
        margin-bottom: 32px;
        padding: 32px;
        background: linear-gradient(135deg, rgba(103, 194, 58, 0.05) 0%, rgba(82, 155, 46, 0.05) 100%);
        border-radius: 16px;

        .aqi-circle {
          width: 120px;
          height: 120px;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          font-weight: 700;
          border: 4px solid;

          &.aqi-excellent {
            background: rgba(103, 194, 58, 0.1);
            border-color: #67c23a;
            color: #67c23a;
          }

          &.aqi-good {
            background: rgba(103, 194, 58, 0.1);
            border-color: #67c23a;
            color: #67c23a;
          }

          &.aqi-moderate {
            background: rgba(230, 162, 60, 0.1);
            border-color: #e6a23c;
            color: #e6a23c;
          }

          &.aqi-unhealthy {
            background: rgba(245, 108, 108, 0.1);
            border-color: #f56c6c;
            color: #f56c6c;
          }

          &.aqi-very-unhealthy {
            background: rgba(245, 108, 108, 0.15);
            border-color: #f56c6c;
            color: #f56c6c;
          }

          &.aqi-hazardous {
            background: rgba(139, 69, 19, 0.15);
            border-color: #8b4513;
            color: #8b4513;
          }

          .aqi-number {
            font-size: 48px;
            font-weight: 700;
          }
        }

        .aqi-info {
          display: flex;
          flex-direction: column;
          gap: 8px;

          .aqi-level {
            font-size: 24px;
            font-weight: 700;
            color: #1a1a1a;
          }

          .aqi-desc {
            font-size: 15px;
            color: #6b7280;
          }
        }
      }

      .aqi-details {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 16px;

        .aqi-item {
          padding: 16px;
          background: rgba(255, 255, 255, 0.6);
          border-radius: 12px;
          transition: all 0.3s;

          &:hover {
            background: rgba(255, 255, 255, 0.9);
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
          }

          .aqi-item-label {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 8px;
            font-size: 14px;
            color: #6b7280;

            .aqi-item-value {
              font-size: 18px;
              font-weight: 700;
              color: #1a1a1a;
            }
          }

          :deep(.el-progress) {
            .el-progress-bar__outer {
              border-radius: 4px;
            }
          }
        }
      }
    }
  }

  // 加载状态
  .loading-state {
    padding: 40px 24px;

    .loading-text {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 12px;
      margin-top: 24px;
      font-size: 16px;
      color: #6b7280;

      .loading-icon {
        font-size: 20px;
        animation: rotate 1s linear infinite;
      }
    }
  }

  @keyframes rotate {
    from {
      transform: rotate(0deg);
    }
    to {
      transform: rotate(360deg);
    }
  }

  // 空状态
  .empty-state {
    padding: 80px 24px;
    text-align: center;

    .empty-icon-wrapper {
      width: 120px;
      height: 120px;
      margin: 0 auto 24px;
      background: linear-gradient(135deg, rgba(64, 158, 255, 0.1) 0%, rgba(103, 194, 58, 0.1) 100%);
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;

      .empty-icon {
        font-size: 64px;
        color: #409eff;
      }
    }
  }

  // 热门城市
  .hot-cities-section {
    margin: 40px auto;
    max-width: 1200px;
    padding: 0 20px;

    .hot-cities-title {
      text-align: center;
      margin-bottom: 24px;

      h3 {
        font-size: 28px;
        font-weight: 700;
        color: #1a1a1a;
        margin-bottom: 8px;
      }

      p {
        font-size: 14px;
        color: #6b7280;
      }
    }

    .hot-cities-list {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      justify-content: center;

      .hot-city-item {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 12px 20px;
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);

        &:hover {
          background: #f0f9ff;
          border-color: #409eff;
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(64, 158, 255, 0.15);
        }

        .city-icon {
          color: #409eff;
          font-size: 18px;
        }

        .city-name {
          font-size: 15px;
          font-weight: 600;
          color: #1a1a1a;
        }

        .city-province {
          font-size: 13px;
          color: #6b7280;
        }
      }
    }
  }

  // 系统功能特性
  .features-section {
    margin-top: 80px;
    padding: 60px 0;
    background: linear-gradient(180deg, #ffffff 0%, #f5f7fa 100%);
    border-radius: 24px;

    .features-title {
      text-align: center;
      margin-bottom: 48px;

      h2 {
        font-size: 36px;
        font-weight: 700;
        color: #1a1a1a;
        margin-bottom: 12px;
        letter-spacing: -0.5px;
      }

      p {
        font-size: 16px;
        color: #6b7280;
      }
    }

    .features-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 24px;
      max-width: 1200px;
      margin: 0 auto;

      .feature-card {
        padding: 32px;
        background: #fff;
        border-radius: 16px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
        transition: all 0.3s;
        text-align: center;

        &:hover {
          transform: translateY(-8px);
          box-shadow: 0 12px 32px rgba(0, 0, 0, 0.12);
        }

        .feature-card-icon {
          width: 64px;
          height: 64px;
          margin: 0 auto 20px;
          background: linear-gradient(135deg, #409eff 0%, #337ecc 100%);
          border-radius: 16px;
          display: flex;
          align-items: center;
          justify-content: center;

          .el-icon {
            font-size: 32px;
            color: #fff;
          }
        }

        h3 {
          font-size: 20px;
          font-weight: 700;
          color: #1a1a1a;
          margin-bottom: 12px;
        }

        p {
          font-size: 14px;
          color: #6b7280;
          line-height: 1.6;
        }
      }
    }
  }
}

.city-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 0;

  .city-icon {
    font-size: 18px;
    color: #409eff;
    flex-shrink: 0;
  }

  .city-info {
    display: flex;
    flex-direction: column;
    gap: 2px;
    flex: 1;

    .city-name {
      font-weight: 600;
      color: #1a1a1a;
      font-size: 15px;
    }

    .city-province {
      color: #6b7280;
      font-size: 13px;
    }
  }
}

// 响应式设计
@media (max-width: 1024px) {
  .home-container {
    .hero-section {
      .hero-content {
        flex-direction: column;
        text-align: center;
      }

      .hero-features {
        justify-content: center;
      }
    }

    .weather-section {
      grid-template-columns: 1fr;
    }

    .current-weather {
      .weather-main {
        flex-direction: column;
        gap: 24px;
        text-align: center;

        .temperature-section {
          align-items: center;
        }
      }
    }

    .forecast-card {
      .forecast-list {
        .forecast-item {
          grid-template-columns: 1fr;
          gap: 12px;
          text-align: center;
        }
      }
    }

    .hot-cities-section {
      padding: 0 16px;

      .hot-cities-title {
        h3 {
          font-size: 24px;
        }
      }

      .hot-cities-list {
        gap: 8px;

        .hot-city-item {
          padding: 10px 16px;
          font-size: 14px;

          .city-name {
            font-size: 14px;
          }

          .city-province {
            font-size: 12px;
          }
        }
      }
    }

    .features-section {
      .features-grid {
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
      }
    }
  }
}

@media (max-width: 640px) {
  .home-container {
    .hero-section {
      padding: 40px 20px;

      .hero-brand {
        .hero-title {
          font-size: 28px;
        }
      }

      .hero-features {
        flex-direction: column;
        gap: 16px;
      }
    }

    .search-section {
      .search-wrapper {
        flex-direction: column;
        gap: 12px;

        .city-search {
          width: 100%;
        }

        .action-buttons {
          width: 100%;
          display: flex;
          flex-shrink: 0;

          .location-button {
            flex: 1;
            border-radius: 12px 0 0 12px;
            padding: 0 16px;
            white-space: nowrap;
          }

          .temp-unit-button {
            width: 90px;
            min-width: 90px;
            border-radius: 0 12px 12px 0;
            flex-shrink: 0;
          }
        }
      }
    }

    .current-weather {
      .weather-header {
        flex-direction: column;
        gap: 16px;
      }

      .weather-details {
        grid-template-columns: 1fr;
      }
    }

    .air-quality-card {
      .air-quality-content {
        .aqi-value {
          flex-direction: column;
          gap: 20px;
        }
      }
    }
  }
}
</style>

