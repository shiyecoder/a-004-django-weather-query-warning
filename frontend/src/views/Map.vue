<template>
  <div class="map-container">
    <el-card class="map-card fade-in">
      <template #header>
        <div class="card-header">
          <el-icon><MapLocation /></el-icon>
          <span>地图查询天气</span>
        </div>
      </template>
      
      <!-- 搜索栏与图层切换 -->
      <div class="search-section">
        <el-autocomplete
          v-model="searchCity"
          :fetch-suggestions="searchCities"
          placeholder="搜索城市名称..."
          class="city-search"
          size="large"
          @select="handleCitySearchSelect"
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

        <div class="layer-toolbar">
          <span class="toolbar-label">气象图层：</span>
          <el-button
            :type="showTempLayer ? 'danger' : 'default'"
            :plain="!showTempLayer"
            size="large"
            round
            @click="toggleLayer('temp')"
          >
            <el-icon style="margin-right:4px"><Sunny /></el-icon>
            气温 {{ showTempLayer ? 'ON' : 'OFF' }}
          </el-button>
          <el-button
            :type="showRainLayer ? 'primary' : 'default'"
            :plain="!showRainLayer"
            size="large"
            round
            @click="toggleLayer('rain')"
          >
            <el-icon style="margin-right:4px"><Cloudy /></el-icon>
            降水 {{ showRainLayer ? 'ON' : 'OFF' }}
          </el-button>
          <el-button
            size="large"
            round
            :icon="Refresh"
            :loading="loadingOverlay"
            :disabled="!showTempLayer && !showRainLayer"
            @click="refreshOverlayData(true)"
          >
            刷新图层
          </el-button>
        </div>
      </div>
      
      <div class="map-wrapper">
        <div id="amap-container" class="amap-container"></div>

        <!-- 图例 -->
        <div v-if="showTempLayer || showRainLayer" class="map-legend">
          <div v-if="showTempLayer" class="legend-block">
            <div class="legend-title">气温 (°C)</div>
            <div class="legend-row">
              <div
                v-for="item in TEMP_LEGEND"
                :key="'t-' + item.label"
                class="legend-cell"
                :style="{ background: item.color }"
              >
                <span>{{ item.label }}</span>
              </div>
            </div>
          </div>
          <div v-if="showRainLayer" class="legend-block">
            <div class="legend-title">24h降水量 (mm)</div>
            <div class="legend-row">
              <div
                v-for="item in RAIN_LEGEND"
                :key="'r-' + item.label"
                class="legend-cell"
                :style="{ background: item.color }"
              >
                <span>{{ item.label }}</span>
              </div>
            </div>
          </div>
          <div v-if="loadingOverlay" class="legend-loading">
            <el-icon class="is-loading"><Loading /></el-icon>
            <span>加载图层数据...</span>
          </div>
        </div>

        <div v-if="selectedCity" class="city-info-panel">
          <el-card shadow="hover">
            <template #header>
              <div class="panel-header">
                <span>{{ selectedCity.city_name }}</span>
                <el-button
                  type="primary"
                  size="small"
                  :loading="loadingWeather"
                  @click="loadCityWeather"
                >
                  {{ loadingWeather ? '加载中...' : '查看天气' }}
                </el-button>
              </div>
            </template>
            <div class="city-details">
              <p><strong>省份：</strong>{{ selectedCity.province }}</p>
              <p><strong>经度：</strong>{{ selectedCity.longitude }}</p>
              <p><strong>纬度：</strong>{{ selectedCity.latitude }}</p>
            </div>
          </el-card>
        </div>
      </div>
    </el-card>

    <!-- 天气详情对话框 -->
    <el-dialog
      v-model="weatherDialogVisible"
      :title="`${selectedCity?.city_name} - 天气详情`"
      width="800px"
    >
      <div v-if="loadingWeather" class="weather-loading">
        <el-icon class="loading-icon"><Loading /></el-icon>
        <p>正在加载天气数据...</p>
      </div>
      <div v-else-if="mapWeatherData" class="weather-dialog-content">
        <el-card class="weather-card">
          <div class="weather-main">
            <div class="temperature">
              <span class="temp-value">{{ mapWeatherData.weather.temperature }}°</span>
              <span class="weather-text">{{ mapWeatherData.weather.weather_condition }}</span>
            </div>
            <div class="weather-details">
              <div class="detail-item">
                <span>湿度：{{ mapWeatherData.weather.humidity }}%</span>
              </div>
              <div class="detail-item">
                <span>风速：{{ mapWeatherData.weather.wind_direction }} {{ mapWeatherData.weather.wind_speed }}m/s</span>
              </div>
              <div class="detail-item">
                <span>气压：{{ mapWeatherData.weather.pressure }}hPa</span>
              </div>
            </div>
          </div>
        </el-card>
        <el-card v-if="mapForecasts.length > 0" class="forecast-card">
          <template #header>7天预报</template>
          <div class="forecast-list">
            <div
              v-for="forecast in mapForecasts"
              :key="forecast.id"
              class="forecast-item"
            >
              <div class="forecast-date">{{ formatDate(forecast.forecast_date) }}</div>
              <div class="forecast-weather">{{ forecast.weather_condition }}</div>
              <div class="forecast-temp">
                {{ forecast.max_temp }}° / {{ forecast.min_temp }}°
              </div>
            </div>
          </div>
        </el-card>
      </div>
    </el-dialog>

    <!-- 自动定位提示对话框 -->
    <el-dialog
      v-model="autoLocateDialogVisible"
      title="正在定位"
      width="380px"
      :show-close="false"
      :close-on-click-modal="false"
      :close-on-press-escape="false"
    >
      <div class="auto-locate-content">
        <el-icon class="loading-icon" :size="32"><Loading /></el-icon>
        <div class="text-main">正在根据您的位置加载地图和城市信息...</div>
        <div class="text-sub">如果长时间没有响应，可以手动拖动地图或点击地图选择城市。</div>
      </div>
    </el-dialog>

    <!-- IP地址对话框 -->
    <el-dialog
      v-model="ipDialogVisible"
      title="IP地址信息"
      width="500px"
    >
      <div class="ip-dialog-content">
        <el-card>
          <div class="ip-info">
            <div class="ip-item">
              <span class="ip-label">您的公网IP地址：</span>
              <span class="ip-value">{{ clientIP }}</span>
            </div>
            <div class="ip-item" v-if="ipInfo.client_ip && ipInfo.client_ip !== clientIP">
              <span class="ip-label">客户端IP：</span>
              <span class="ip-value-small">{{ ipInfo.client_ip }}</span>
            </div>
            <div class="ip-item">
              <el-tag :type="isPublicIP ? 'success' : 'warning'" size="large">
                {{ isPublicIP ? '公网IP' : '内网IP' }}
              </el-tag>
              <el-tag v-if="ipInfo.source" type="info" size="small" style="margin-left: 8px;">
                来源：{{ ipInfo.source === 'httpbin.org' ? 'httpbin.org' : '请求头' }}
              </el-tag>
            </div>
            <div class="ip-note">
              <el-alert
                v-if="!isPublicIP"
                title="提示"
                type="info"
                :closable="false"
                show-icon
              >
                <template #default>
                  <p>当前检测到的是内网IP地址。系统已通过第三方API（httpbin.org）尝试获取您的公网IP地址。</p>
                </template>
              </el-alert>
              <el-alert
                v-else
                title="提示"
                type="success"
                :closable="false"
                show-icon
              >
                <template #default>
                  <p>已成功通过 httpbin.org 获取您的公网IP地址。</p>
                </template>
              </el-alert>
              <el-alert
                v-if="ipInfo.note"
                title="注意"
                type="warning"
                :closable="false"
                show-icon
                style="margin-top: 12px;"
              >
                <template #default>
                  <p>{{ ipInfo.note }}</p>
                </template>
              </el-alert>
            </div>
          </div>
        </el-card>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { MapLocation, Location, Loading, Search, Refresh, Sunny, Cloudy } from '@element-plus/icons-vue'
import api from '@/api'

const map = ref(null)
const markers = ref([])
const selectedCity = ref(null)
const weatherDialogVisible = ref(false)
const mapWeatherData = ref(null)
const mapForecasts = ref([])
const locating = ref(false)
const userLocationMarker = ref(null)
const gettingIP = ref(false)
const ipDialogVisible = ref(false)
const clientIP = ref('')
const isPublicIP = ref(false)
const ipInfo = ref({})
const searchCity = ref('')
const autoLocateDialogVisible = ref(false)
const loadingWeather = ref(false)

// 图层状态
const showTempLayer = ref(false)
const showRainLayer = ref(false)
const loadingOverlay = ref(false)
const overlayData = ref([])           // 后端返回的多城市气象数据
// 不用 ref，避免 Vue 代理包装后 AMap 识别不到覆盖物对象
let tempLayer = null           // 气温 CustomLayer
let rainLayer = null           // 降水 CustomLayer
let tempLabels = []            // 气温文本标签
let rainLabels = []            // 降水文本标签

// 参考中央气象台色阶 - 气温（rgb 用于像素插值）
const TEMP_LEGEND = [
  { max: -10, color: '#3b1d6b', rgb: [59, 29, 107],    label: '<-10' },
  { max: 0,   color: '#2c5da8', rgb: [44, 93, 168],    label: '-10～0' },
  { max: 10,  color: '#3aa3d6', rgb: [58, 163, 214],   label: '0～10' },
  { max: 20,  color: '#7fc97f', rgb: [127, 201, 127],  label: '10～20' },
  { max: 25,  color: '#fdd835', rgb: [253, 216, 53],   label: '20～25' },
  { max: 30,  color: '#fb8c00', rgb: [251, 140, 0],    label: '25～30' },
  { max: 35,  color: '#e53935', rgb: [229, 57, 53],    label: '30～35' },
  { max: 999, color: '#8e0000', rgb: [142, 0, 0],      label: '>35' },
]

// 参考中央气象台色阶 - 24小时降水量
const RAIN_LEGEND = [
  { max: 0.1,   color: '#e0e0e0', rgb: [224, 224, 224], label: '无雨' },
  { max: 10,    color: '#a5d6a7', rgb: [165, 214, 167], label: '0.1～10' },
  { max: 25,    color: '#43a047', rgb: [67, 160, 71],   label: '10～25' },
  { max: 50,    color: '#64b5f6', rgb: [100, 181, 246], label: '25～50' },
  { max: 100,   color: '#1976d2', rgb: [25, 118, 210],  label: '50～100' },
  { max: 250,   color: '#7b1fa2', rgb: [123, 31, 162],  label: '100～250' },
  { max: 99999, color: '#3b0a4d', rgb: [59, 10, 77],    label: '>250' },
]

function pickColor(value, table) {
  for (const item of table) {
    if (value < item.max) return item.color
  }
  return table[table.length - 1].color
}

// 根据数值查找分档颜色（不插值，和中央气象台一样是台阶色）
function pickRgb(value, table) {
  for (let i = 0; i < table.length; i++) {
    if (value < table[i].max) return table[i].rgb
  }
  return table[table.length - 1].rgb
}

onMounted(() => {
  initMap()
  // 地图初始化后延迟自动定位，并展示提示对话框
  setTimeout(autoLocateOnEnter, 500)
})

onUnmounted(() => {
  if (map.value) {
    map.value.destroy()
  }
})

// ===== 气象图层（温度 / 降水）=====

async function refreshOverlayData(force = false) {
  if (!showTempLayer.value && !showRainLayer.value && !force) return
  loadingOverlay.value = true
  try {
    const response = await api.get('/weather/grid_overlay/')
    const list = Array.isArray(response.data) ? response.data : []
    overlayData.value = list
    if (!list.length) {
      ElMessage.warning('未获取到任何城市的气象数据，请稍后重试')
    } else {
      ElMessage.success(`已加载 ${list.length} 个城市的气象数据`)
    }
    await ensureAMapPlugins()
    renderOverlay()
  } catch (error) {
    console.error('加载气象图层失败:', error)
    ElMessage.error('加载气象图层数据失败：' + (error?.message || '未知错误'))
  } finally {
    loadingOverlay.value = false
  }
}

// 确保 AMap 2.0 中需要用到的插件已加载
function ensureAMapPlugins() {
  return new Promise((resolve) => {
    if (!window.AMap) return resolve()
    try {
      AMap.plugin(['AMap.Text', 'AMap.CustomLayer'], () => resolve())
    } catch (e) {
      resolve()
    }
  })
}

function clearOverlay(kind) {
  if (kind === 'all' || !kind) {
    clearOverlay('temp')
    clearOverlay('rain')
    return
  }
  if (kind === 'temp') {
    if (tempLayer && map.value) { try { map.value.remove(tempLayer) } catch (e) {} }
    tempLayer = null
    if (map.value && tempLabels.length) {
      tempLabels.forEach((o) => { try { map.value.remove(o) } catch (e) {} })
    }
    tempLabels = []
  } else {
    if (rainLayer && map.value) { try { map.value.remove(rainLayer) } catch (e) {} }
    rainLayer = null
    if (map.value && rainLabels.length) {
      rainLabels.forEach((o) => { try { map.value.remove(o) } catch (e) {} })
    }
    rainLabels = []
  }
}

// 用 IDW（反距离加权）插值，把离散站点画成连续等值面
// kind: 'temp' | 'rain'
function buildIDWLayer(kind) {
  if (!window.AMap || !overlayData.value.length) return null

  const table = kind === 'temp' ? TEMP_LEGEND : RAIN_LEGEND
  // 提取有效站点
  const points = overlayData.value
    .map((d) => ({
      lng: Number(d.longitude),
      lat: Number(d.latitude),
      v: kind === 'temp' ? Number(d.temperature) : Number(d.precip || 0),
    }))
    .filter((p) => isFinite(p.lng) && isFinite(p.lat) && isFinite(p.v))

  if (!points.length) return null

  const canvas = document.createElement('canvas')

  const layer = new AMap.CustomLayer(canvas, {
    zooms: [3, 18],
    alwaysRender: true,
    zIndex: kind === 'temp' ? 110 : 120,
    opacity: kind === 'temp' ? 0.7 : 0.78,
  })

  // 用 rAF 节流：地图缩放动画会高频调用 render，每帧都重算 IDW 会卡顿
  let rafId = null
  let lastSig = ''

  function doRender() {
    rafId = null
    if (!map.value) return
    const size = map.value.getSize()
    const w = size.getWidth()
    const h = size.getHeight()
    if (canvas.width !== w) canvas.width = w
    if (canvas.height !== h) canvas.height = h

    const ctx = canvas.getContext('2d')
    ctx.clearRect(0, 0, w, h)

    // 低分辨率采样画布
    const scale = 8
    const lw = Math.max(1, Math.ceil(w / scale))
    const lh = Math.max(1, Math.ceil(h / scale))
    const off = document.createElement('canvas')
    off.width = lw
    off.height = lh
    const offCtx = off.getContext('2d')
    const img = offCtx.createImageData(lw, lh)
    const data = img.data

    // 预先把站点经纬度转为低分辨率像素（只调一次 AMap API）
    const stations = points.map((p) => {
      const px = map.value.lngLatToContainer(new AMap.LngLat(p.lng, p.lat))
      return { x: px.x / scale, y: px.y / scale, v: p.v }
    })

    // 影响半径：根据当前缩放级别动态调整。zoom 越大，单位经纬度对应像素越多
    // 用 100km 在屏幕上的像素长度作为基础半径
    const sample0 = map.value.lngLatToContainer(new AMap.LngLat(110, 35))
    const sample1 = map.value.lngLatToContainer(new AMap.LngLat(111, 35)) // 经度 1° 约 91km
    const kmPerPx = 91 / Math.max(1, Math.abs(sample1.x - sample0.x))
    const influenceKm = 350 // 一个站点影响半径
    const influencePx = influenceKm / kmPerPx / scale

    for (let y = 0; y < lh; y++) {
      for (let x = 0; x < lw; x++) {
        let num = 0
        let den = 0
        let nearest = Infinity
        // IDW
        for (let i = 0; i < stations.length; i++) {
          const dx = x - stations[i].x
          const dy = y - stations[i].y
          const dist2 = dx * dx + dy * dy
          if (dist2 < 1) {
            num = stations[i].v
            den = 1
            nearest = 0
            break
          }
          if (dist2 < nearest) nearest = dist2
          const w2 = 1 / (dist2 * dist2)
          num += stations[i].v * w2
          den += w2
        }

        // 距最近站点超过影响半径就不画 → 边缘自然贴合站点分布，不再是矩形
        if (nearest > influencePx * influencePx) continue

        const v = num / den
        if (kind === 'rain' && v < 0.1) continue

        const rgb = pickRgb(v, table)
        const idx = (y * lw + x) * 4
        data[idx] = rgb[0]
        data[idx + 1] = rgb[1]
        data[idx + 2] = rgb[2]
        // 离站点越远透明度越低，产生自然羽化边缘
        const fade = 1 - Math.min(1, Math.sqrt(nearest) / influencePx)
        const alpha = Math.max(0, Math.min(1, fade * 1.4)) * 255
        data[idx + 3] = alpha
      }
    }
    offCtx.putImageData(img, 0, 0)

    ctx.imageSmoothingEnabled = true
    ctx.imageSmoothingQuality = 'medium'
    ctx.drawImage(off, 0, 0, w, h)
  }

  // 高频动画时只保留最后一帧，避免卡顿
  layer.render = function () {
    if (!map.value) return
    const z = map.value.getZoom().toFixed(2)
    const c = map.value.getCenter()
    const sig = `${z}-${c.getLng().toFixed(3)}-${c.getLat().toFixed(3)}`
    if (sig === lastSig && canvas.width) return
    lastSig = sig
    if (rafId) cancelAnimationFrame(rafId)
    rafId = requestAnimationFrame(doRender)
  }

  return layer
}

function renderOverlay() {
  if (!map.value || !window.AMap) {
    console.warn('[overlay] map or AMap not ready')
    return
  }
  clearOverlay('all')
  if (!overlayData.value.length) {
    console.warn('[overlay] no data')
    return
  }

  console.log('[overlay] render', { temp: showTempLayer.value, rain: showRainLayer.value, n: overlayData.value.length })

  // 主要城市集合（省会/直辖市/副省级），缩放到全国时只显示这些标签，避免拥挤
  const MAJOR = new Set([
    '北京','天津','上海','重庆','哈尔滨','长春','沈阳','呼和浩特','石家庄','太原',
    '西安','济南','乌鲁木齐','拉萨','西宁','兰州','银川','郑州','南京','武汉',
    '杭州','合肥','福州','南昌','长沙','贵阳','成都','广州','深圳','昆明',
    '南宁','海口','香港','澳门','台北','大连','青岛','厦门','三亚',
  ])
  const isMajor = (name) => MAJOR.has(name)

  if (showTempLayer.value) {
    tempLayer = buildIDWLayer('temp')
    if (tempLayer) map.value.add(tempLayer)

    // 只为主要城市叠加温度数字标签
    overlayData.value.forEach((item) => {
      if (!isMajor(item.city_name)) return
      const t = Number(item.temperature)
      if (!isFinite(t)) return
      const label = new AMap.Text({
        text: `${item.city_name} ${Math.round(t)}°`,
        position: [Number(item.longitude), Number(item.latitude)],
        anchor: 'center',
        zIndex: 200,
        style: {
          background: 'rgba(255,255,255,0.92)',
          border: '1px solid #666',
          padding: '2px 6px',
          'border-radius': '4px',
          'font-size': '12px',
          'font-weight': '600',
          color: '#111',
          'white-space': 'nowrap',
          'box-shadow': '0 1px 3px rgba(0,0,0,0.2)',
        },
      })
      map.value.add(label)
      tempLabels.push(label)
    })
  }

  if (showRainLayer.value) {
    rainLayer = buildIDWLayer('rain')
    if (rainLayer) map.value.add(rainLayer)

    overlayData.value.forEach((item) => {
      const precip = Number(item.precip || 0)
      if (precip < 0.1) return
      if (!isMajor(item.city_name)) return
      const label = new AMap.Text({
        text: `${item.city_name} ${precip.toFixed(1)}mm`,
        position: [Number(item.longitude), Number(item.latitude)],
        offset: new AMap.Pixel(0, showTempLayer.value ? 22 : 0),
        anchor: 'center',
        zIndex: 210,
        style: {
          background: 'rgba(255,255,255,0.92)',
          border: '1px solid #1976d2',
          padding: '2px 6px',
          'border-radius': '4px',
          'font-size': '12px',
          'font-weight': '600',
          color: '#0d47a1',
          'white-space': 'nowrap',
          'box-shadow': '0 1px 3px rgba(0,0,0,0.2)',
        },
      })
      map.value.add(label)
      rainLabels.push(label)
    })
  }

  // 不主动调整视野，避免出现一点开关就高频重绘动画卡顿
}

async function onLayerToggle(kind) {
  // 任一图层开启时若无数据则加载
  if ((showTempLayer.value || showRainLayer.value) && !overlayData.value.length) {
    await refreshOverlayData()
    return
  }
  await ensureAMapPlugins()
  // 关闭后清掉对应图层
  if (kind === 'temp' && !showTempLayer.value) clearOverlay('temp')
  if (kind === 'rain' && !showRainLayer.value) clearOverlay('rain')
  // 还有图层开着则重绘（解决从仅温度切到温度+降水时标签偏移）
  if (showTempLayer.value || showRainLayer.value) renderOverlay()
}

// 按钮式切换：取反 + 触发逻辑
function toggleLayer(kind) {
  if (kind === 'temp') showTempLayer.value = !showTempLayer.value
  if (kind === 'rain') showRainLayer.value = !showRainLayer.value
  onLayerToggle(kind)
}

function initMap() {
  map.value = new AMap.Map('amap-container', {
    zoom: 5,
    center: [116.397428, 39.90923], // 北京
    mapStyle: 'amap://styles/normal',
  })

  // 添加点击事件
  map.value.on('click', async (e) => {
    const { lng, lat } = e.lnglat
    
    try {
      // 逆地理编码获取城市信息
      const response = await api.get('/weather/amap/reverse_geocode/', {
        params: { longitude: lng, latitude: lat },
      })
      
      const addressInfo = response.data
      if (addressInfo.city) {
        // 搜索城市
        const cityResponse = await api.get('/weather/cities/search/', {
          params: { keyword: addressInfo.city },
        })
        
        if (cityResponse.data && cityResponse.data.length > 0) {
          const city = cityResponse.data[0]
          selectedCity.value = {
            ...city,
            longitude: lng,
            latitude: lat,
          }
          
          // 添加标记
          addMarker(lng, lat, city.city_name)
        } else {
          ElMessage.warning('未找到该城市信息')
        }
      } else {
        ElMessage.warning('请点击城市区域')
      }
    } catch (error) {
      console.error('Reverse geocode error:', error)
      ElMessage.error('获取位置信息失败')
    }
  })
}

function addMarker(lng, lat, title) {
  // 清除之前的标记（保留用户位置标记）
  if (userLocationMarker.value) {
    map.value.remove(userLocationMarker.value)
  }
  map.value.clearMap()
  
  // 重新添加用户位置标记
  if (userLocationMarker.value) {
    map.value.add(userLocationMarker.value)
  }
  
  // 添加新标记
  const marker = new AMap.Marker({
    position: [lng, lat],
    title: title,
  })
  
  map.value.add(marker)
  map.value.setCenter([lng, lat])
  map.value.setZoom(10)
}

// 定位用户位置
async function locateUser() {
  if (!navigator.geolocation) {
    ElMessage.error('您的浏览器不支持地理定位功能')
    return
  }
  
  locating.value = true
  
  navigator.geolocation.getCurrentPosition(
    async (position) => {
      try {
        const { longitude, latitude } = position.coords
        
        // 清除之前的用户位置标记
        if (userLocationMarker.value) {
          map.value.remove(userLocationMarker.value)
        }
        
        // 创建用户位置标记（使用默认标记，添加自定义内容）
        userLocationMarker.value = new AMap.Marker({
          position: [longitude, latitude],
          title: '我的位置',
          zIndex: 1000,
          // 使用自定义内容显示"我的位置"文字
          content: '<div style="background: #409eff; color: white; padding: 4px 8px; border-radius: 4px; font-size: 12px; white-space: nowrap;">我的位置</div>',
          offset: new AMap.Pixel(0, -10)
        })
        
        map.value.add(userLocationMarker.value)
        map.value.setCenter([longitude, latitude])
        map.value.setZoom(15)
        
        // 获取城市信息
        try {
          const response = await api.get('/weather/amap/reverse_geocode/', {
            params: { longitude, latitude },
          })
          
          const addressInfo = response.data
          if (addressInfo.city) {
            // 搜索城市
            const cityResponse = await api.get('/weather/cities/search/', {
              params: { keyword: addressInfo.city },
            })
            
            if (cityResponse.data && cityResponse.data.length > 0) {
              const city = cityResponse.data[0]
              selectedCity.value = {
                ...city,
                longitude,
                latitude,
              }
              ElMessage.success(`已定位到：${addressInfo.city}`)
            }
          }
        } catch (error) {
          console.warn('获取城市信息失败:', error)
          ElMessage.success('定位成功')
        }
        
        locating.value = false
      } catch (error) {
        console.error('定位失败:', error)
        ElMessage.error('定位失败，请检查权限设置')
        locating.value = false
      }
    },
    (error) => {
      locating.value = false
      let errorMessage = '定位失败'
      switch (error.code) {
        case error.PERMISSION_DENIED:
          errorMessage = '定位权限被拒绝，请在浏览器设置中允许位置访问'
          break
        case error.POSITION_UNAVAILABLE:
          errorMessage = '无法获取位置信息'
          break
        case error.TIMEOUT:
          errorMessage = '定位请求超时'
          break
      }
      ElMessage.error(errorMessage)
    },
    {
      enableHighAccuracy: true,
      timeout: 10000,
      maximumAge: 0
    }
  )
}

async function loadCityWeather() {
  if (!selectedCity.value) return
  
  loadingWeather.value = true
  weatherDialogVisible.value = true // 先打开对话框显示loading
  
  try {
    // 并行加载实时天气和7天预报
    const [weatherResponse, forecastResponse] = await Promise.all([
      api.get('/weather/real_time/', {
        params: { city_code: selectedCity.value.city_code },
      }),
      api.get('/weather/forecast/', {
        params: { city_code: selectedCity.value.city_code, days: 7 },
      })
    ])
    
    mapWeatherData.value = weatherResponse.data
    mapForecasts.value = forecastResponse.data.forecasts || []
    
    ElMessage.success('天气数据加载成功')
  } catch (error) {
    ElMessage.error('加载天气数据失败')
    console.error('Load weather error:', error)
    // 如果加载失败，关闭对话框
    weatherDialogVisible.value = false
  } finally {
    loadingWeather.value = false
  }
}

function formatDate(date) {
  const d = new Date(date)
  return `${d.getMonth() + 1}/${d.getDate()}`
}

// 获取IP地址并定位
async function getMyIP(showDialog = true) {
  gettingIP.value = true
  try {
    const response = await api.get('/weather/amap/get_ip/')
    clientIP.value = response.data.ip
    isPublicIP.value = response.data.is_public
    ipInfo.value = response.data
    
    // 根据IP地址定位到地图
    if (clientIP.value) {
      await locateByIP(clientIP.value)
    }
    
    // 根据参数决定是否显示对话框（自动定位时不显示）
    if (showDialog) {
      ipDialogVisible.value = true
    }
  } catch (error) {
    console.error('获取IP失败:', error)
    if (showDialog) {
      ElMessage.error('获取IP地址失败，请检查网络连接')
    }
  } finally {
    gettingIP.value = false
  }
}

// 进入页面时自动定位的封装
async function autoLocateOnEnter() {
  if (!map.value) return
  autoLocateDialogVisible.value = true
  try {
    await getMyIP(false) // 不弹出IP详情对话框，只进行定位
  } finally {
    autoLocateDialogVisible.value = false
  }
}

// 根据IP地址定位到地图
async function locateByIP(ip) {
  try {
    ElMessage.info('正在根据IP地址定位...')
    
    // 调用IP定位API
    const ipLocationResponse = await api.get('/weather/amap/ip_location/', {
      params: { ip: ip }
    })
    
    const locationData = ipLocationResponse.data
    if (locationData && locationData.rectangle) {
      // 解析rectangle格式：左上角经度,左上角纬度;右下角经度,右下角纬度
      const rectParts = locationData.rectangle.split(';')
      if (rectParts.length === 2) {
        const topLeft = rectParts[0].split(',')
        const bottomRight = rectParts[1].split(',')
        
        if (topLeft.length === 2 && bottomRight.length === 2) {
          const centerLng = (parseFloat(topLeft[0]) + parseFloat(bottomRight[0])) / 2
          const centerLat = (parseFloat(topLeft[1]) + parseFloat(bottomRight[1])) / 2
          
          // 移动地图中心到IP定位位置
          map.value.setCenter([centerLng, centerLat])
          map.value.setZoom(12)
          
          // 添加标记
          if (userLocationMarker.value) {
            map.value.remove(userLocationMarker.value)
          }
          
          userLocationMarker.value = new AMap.Marker({
            position: [centerLng, centerLat],
            title: `IP定位: ${locationData.city || '未知位置'}`,
            zIndex: 1000,
            content: `<div style="background: #67c23a; color: white; padding: 4px 8px; border-radius: 4px; font-size: 12px; white-space: nowrap;">IP定位: ${locationData.city || '未知'}</div>`,
            offset: new AMap.Pixel(0, -10)
          })
          
          map.value.add(userLocationMarker.value)
          
          // 如果有城市信息，尝试搜索城市并显示
          if (locationData.city_info && locationData.city_info.city_code) {
            const cityInfo = locationData.city_info
            selectedCity.value = {
              ...cityInfo,
              longitude: centerLng,
              latitude: centerLat,
            }
            ElMessage.success(`已定位到：${locationData.province} ${locationData.city}`)
          } else if (locationData.city) {
            // 如果没有city_info，尝试搜索城市
            const cityName = locationData.city.replace('市', '').replace('县', '').replace('区', '')
            const cityResponse = await api.get('/weather/cities/search/', {
              params: { keyword: cityName },
            })
            
            if (cityResponse.data && cityResponse.data.length > 0) {
              const matchedCity = cityResponse.data.find(
                (c) => locationData.province && c.province && locationData.province.includes(c.province)
              ) || cityResponse.data[0]
              
              selectedCity.value = {
                ...matchedCity,
                longitude: centerLng,
                latitude: centerLat,
              }
              ElMessage.success(`已定位到：${locationData.province} ${locationData.city}`)
            } else {
              ElMessage.success(`已定位到：${locationData.province} ${locationData.city}`)
            }
          } else {
            ElMessage.success('IP定位成功')
          }
        }
      }
    } else {
      ElMessage.warning('无法根据IP地址获取位置信息')
    }
  } catch (error) {
    console.error('IP定位失败:', error)
    ElMessage.warning('根据IP地址定位失败，但已显示IP信息')
  }
}

// 搜索城市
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

// 处理城市搜索选择
async function handleCitySearchSelect(item) {
  if (!item || !item.city_code) {
    ElMessage.warning('请选择有效的城市')
    return
  }
  
  // 更新搜索框显示值
  searchCity.value = item.value || `${item.city_name}${item.province ? ` - ${item.province}` : ''}`
  
  // 定位到该城市
  if (item.longitude && item.latitude) {
    const lng = typeof item.longitude === 'string' ? parseFloat(item.longitude) : item.longitude
    const lat = typeof item.latitude === 'string' ? parseFloat(item.latitude) : item.latitude
    
    // 设置地图中心
    map.value.setCenter([lng, lat])
    map.value.setZoom(12)
    
    // 设置选中的城市
    selectedCity.value = {
      ...item,
      longitude: lng,
      latitude: lat,
    }
    
    // 添加标记
    addMarker(lng, lat, item.city_name)
    
    ElMessage.success(`已定位到：${item.city_name}`)
  } else {
    ElMessage.warning('该城市缺少坐标信息')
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
  await handleCitySearchSelect(cities[0])
}
</script>

<style scoped lang="scss">
.map-container {
  .map-card {
    .search-section {
      margin-bottom: 20px;
      display: flex;
      align-items: center;
      gap: 16px;
      flex-wrap: wrap;

      .city-search {
        width: 100%;
        max-width: 600px;
        flex: 1 1 360px;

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

      .layer-toolbar {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 8px 14px;
        background: linear-gradient(135deg, #eef4ff 0%, #f5f7fa 100%);
        border: 1px solid #dcdfe6;
        border-radius: 24px;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.06);
        flex-wrap: wrap;

        .toolbar-label {
          font-weight: 600;
          color: #303133;
          font-size: 14px;
        }
      }
    }

    .map-wrapper {
      position: relative;
      height: 600px;

      .amap-container {
        width: 100%;
        height: 100%;
        border-radius: 8px;
      }

      .map-legend {
        position: absolute;
        left: 16px;
        bottom: 16px;
        z-index: 1000;
        background: rgba(255, 255, 255, 0.95);
        border-radius: 8px;
        padding: 10px 12px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.12);
        max-width: 520px;

        .legend-block + .legend-block {
          margin-top: 8px;
        }

        .legend-title {
          font-size: 12px;
          font-weight: 600;
          color: #333;
          margin-bottom: 4px;
        }

        .legend-row {
          display: flex;
          flex-wrap: wrap;
        }

        .legend-cell {
          min-width: 56px;
          padding: 2px 6px;
          font-size: 11px;
          color: #fff;
          text-align: center;
          text-shadow: 0 0 2px rgba(0, 0, 0, 0.6);
          border-right: 1px solid rgba(255, 255, 255, 0.6);

          &:first-child { border-radius: 4px 0 0 4px; }
          &:last-child { border-radius: 0 4px 4px 0; border-right: none; }
        }

        .legend-loading {
          display: flex;
          align-items: center;
          gap: 6px;
          font-size: 12px;
          color: #666;
          margin-top: 6px;
        }
      }

      .city-info-panel {
        position: absolute;
        top: 20px;
        right: 20px;
        width: 300px;
        z-index: 1000;

        .panel-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
        }

        .city-details {
          p {
            margin: 8px 0;
            color: #606266;
          }
        }
      }
    }
  }

  .weather-loading {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 60px 20px;
    text-align: center;

    .loading-icon {
      font-size: 48px;
      color: #409eff;
      animation: rotate 1s linear infinite;
      margin-bottom: 16px;
    }

    p {
      font-size: 16px;
      color: #6b7280;
      margin: 0;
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

  .weather-dialog-content {
    .weather-card {
      margin-bottom: 24px;

      .weather-main {
        .temperature {
          text-align: center;
          margin-bottom: 24px;

          .temp-value {
            font-size: 64px;
            font-weight: bold;
            color: #409eff;
            display: block;
          }

          .weather-text {
            font-size: 20px;
            color: #606266;
            display: block;
            margin-top: 8px;
          }
        }

        .weather-details {
          display: flex;
          justify-content: space-around;
          flex-wrap: wrap;
          gap: 16px;

          .detail-item {
            color: #606266;
          }
        }
      }
    }

    .forecast-card {
      .forecast-list {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
        gap: 16px;

        .forecast-item {
          text-align: center;
          padding: 16px;
          background: #f5f7fa;
          border-radius: 8px;

          .forecast-date {
            font-weight: bold;
            margin-bottom: 8px;
          }

          .forecast-weather {
            margin-bottom: 8px;
            color: #606266;
          }

          .forecast-temp {
            color: #409eff;
            font-weight: bold;
          }
        }
      }
    }
  }

  .card-header {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 18px;
    font-weight: bold;
    width: 100%;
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

  .ip-dialog-content {
    .ip-info {
      .ip-item {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 16px;
        padding: 12px;
        background: #f5f7fa;
        border-radius: 8px;

        .ip-label {
          font-weight: bold;
          color: #606266;
        }

        .ip-value {
          font-size: 18px;
          font-weight: bold;
          color: #409eff;
          font-family: 'Courier New', monospace;
        }

        .ip-value-small {
          font-size: 14px;
          color: #909399;
          font-family: 'Courier New', monospace;
        }
      }

      .ip-note {
        margin-top: 16px;
      }
    }
  }

  .auto-locate-content {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 12px;

    .loading-icon {
      color: #409eff;
      animation: rotate 1s linear infinite;
    }

    .text-main {
      font-size: 15px;
      color: #303133;
      font-weight: 500;
    }

    .text-sub {
      font-size: 13px;
      color: #909399;
      line-height: 1.5;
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
</style>

