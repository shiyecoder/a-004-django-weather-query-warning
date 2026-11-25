import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api'

export const useUserStore = defineStore('user', () => {
  // 从localStorage恢复用户信息
  const savedUser = localStorage.getItem('user')
  const user = ref(savedUser ? JSON.parse(savedUser) : null)
  const token = ref(localStorage.getItem('token') || null)
  const userIP = ref(localStorage.getItem('userIP') || null)
  // 缓存首页天气数据
  const cachedLocationData = ref(null)
  const cachedCityInfo = ref(null)
  const cachedWeatherData = ref(null)
  const cachedForecasts = ref(null)
  const cachedWarnings = ref(null)

  const isAuthenticated = computed(() => {
    // 如果有token，即使user为null也认为已认证（session认证）
    // 但会尝试获取用户信息
    return !!token.value
  })

  // 保存用户信息到localStorage
  function saveUserToStorage(userData) {
    if (userData) {
      localStorage.setItem('user', JSON.stringify(userData))
    } else {
      localStorage.removeItem('user')
    }
  }

  // 从localStorage读取用户信息
  function getUserFromStorage() {
    const savedUser = localStorage.getItem('user')
    if (savedUser) {
      try {
        return JSON.parse(savedUser)
      } catch (error) {
        console.error('解析localStorage中的用户信息失败:', error)
        localStorage.removeItem('user')
        return null
      }
    }
    return null
  }

  // 初始化：如果有token，尝试获取用户信息
  async function initAuth() {
    if (token.value) {
      // 先从localStorage读取用户信息（包括角色）
      const savedUser = getUserFromStorage()
      if (savedUser) {
        user.value = savedUser
        console.log('从localStorage恢复用户信息:', savedUser)
      }
      
      // 然后从API获取最新用户信息（确保数据是最新的）
      try {
        await fetchProfile()
      } catch (error) {
        console.warn('初始化时获取用户信息失败:', error)
        // 只有在401错误（未授权）时才清除token和用户信息
        // 其他错误（如网络问题）不清除token，让session认证继续工作
        if (error.response?.status === 401) {
          console.warn('认证失败，清除token和用户信息')
          token.value = null
          user.value = null
          localStorage.removeItem('token')
          localStorage.removeItem('user')
        }
        // 如果localStorage中有用户信息，继续使用（可能是网络问题）
        // 抛出错误，让调用者知道API请求失败了
        throw error
      }
    }
  }

  async function login(username, password) {
    try {
      console.log('开始登录，用户名:', username)
      const response = await api.post('/auth/auth/login/', { username, password })
      console.log('登录响应:', response.data)
      user.value = response.data.user
      token.value = response.data.token || 'session'
      localStorage.setItem('token', token.value)
      // 保存用户信息（包括角色）到localStorage
      saveUserToStorage(response.data.user)
      
      // 登录成功后，如果缓存无效，再次预加载数据
      if (!isWeatherCacheValid()) {
        // 异步预加载，不阻塞登录流程
        preloadHomeWeatherData().catch(err => {
          console.warn('登录后预加载天气数据失败:', err)
        })
      }
      
      return { success: true }
    } catch (error) {
      console.error('登录错误:', error)
      console.error('错误详情:', {
        status: error.response?.status,
        data: error.response?.data,
        message: error.message,
        code: error.code,
      })
      
      // 处理超时错误
      if (error.code === 'ECONNABORTED' || error.message?.includes('timeout')) {
        return { 
          success: false, 
          message: '请求超时，请检查后端服务是否正常运行（http://localhost:8000）' 
        }
      }
      
      // 处理网络错误
      if (error.code === 'ERR_NETWORK' || !error.response) {
        return { 
          success: false, 
          message: '无法连接到服务器，请确保后端服务已启动（http://localhost:8000）' 
        }
      }
      
      // 处理不同的错误情况
      let errorMessage = '登录失败'
      if (error.response?.data) {
        // 如果是序列化器验证错误
        if (error.response.data.username) {
          errorMessage = error.response.data.username[0] || '用户名错误'
        } else if (error.response.data.password) {
          errorMessage = error.response.data.password[0] || '密码错误'
        } else if (error.response.data.non_field_errors) {
          errorMessage = error.response.data.non_field_errors[0] || '用户名或密码错误'
        } else if (typeof error.response.data === 'string') {
          errorMessage = error.response.data
        } else if (error.response.data.message) {
          errorMessage = error.response.data.message
        } else if (error.response.data.error) {
          errorMessage = error.response.data.error
        }
      }
      
      return { success: false, message: errorMessage }
    }
  }

  async function register(username, email, password) {
    try {
      const response = await api.post('/auth/auth/register/', {
        username,
        email,
        password,
        password_confirm: password,
      })
      user.value = response.data.user
      token.value = response.data.token || 'session'
      localStorage.setItem('token', token.value)
      // 保存用户信息（包括角色）到localStorage
      saveUserToStorage(response.data.user)
      
      // 注册成功后，如果缓存无效，再次预加载数据
      if (!isWeatherCacheValid()) {
        // 异步预加载，不阻塞注册流程
        preloadHomeWeatherData().catch(err => {
          console.warn('注册后预加载天气数据失败:', err)
        })
      }
      
      return { success: true }
    } catch (error) {
      console.error('注册错误:', error)
      console.error('错误详情:', {
        status: error.response?.status,
        data: error.response?.data,
        message: error.message,
        code: error.code,
      })
      
      // 处理超时错误
      if (error.code === 'ECONNABORTED' || error.message?.includes('timeout')) {
        return { 
          success: false, 
          message: '请求超时，请检查后端服务是否正常运行（http://localhost:8000）' 
        }
      }
      
      // 处理网络错误
      if (error.code === 'ERR_NETWORK' || !error.response) {
        return { 
          success: false, 
          message: '无法连接到服务器，请确保后端服务已启动（http://localhost:8000）' 
        }
      }
      
      // 处理不同的错误情况
      let errorMessage = '注册失败'
      if (error.response?.data) {
        // 处理序列化器验证错误
        if (error.response.data.username) {
          errorMessage = Array.isArray(error.response.data.username) 
            ? error.response.data.username[0] 
            : error.response.data.username
        } else if (error.response.data.email) {
          errorMessage = Array.isArray(error.response.data.email) 
            ? error.response.data.email[0] 
            : error.response.data.email
        } else if (error.response.data.password) {
          errorMessage = Array.isArray(error.response.data.password) 
            ? error.response.data.password[0] 
            : error.response.data.password
        } else if (error.response.data.password_confirm) {
          errorMessage = Array.isArray(error.response.data.password_confirm) 
            ? error.response.data.password_confirm[0] 
            : error.response.data.password_confirm
        } else if (error.response.data.non_field_errors) {
          errorMessage = Array.isArray(error.response.data.non_field_errors) 
            ? error.response.data.non_field_errors[0] 
            : error.response.data.non_field_errors
        } else if (typeof error.response.data === 'string') {
          errorMessage = error.response.data
        } else if (error.response.data.message) {
          errorMessage = error.response.data.message
        } else if (error.response.data.error) {
          errorMessage = error.response.data.error
        } else {
          // 如果是对象，尝试提取第一个错误消息
          const firstKey = Object.keys(error.response.data)[0]
          if (firstKey) {
            const firstError = error.response.data[firstKey]
            errorMessage = Array.isArray(firstError) ? firstError[0] : firstError
          }
        }
      }
      
      return { success: false, message: errorMessage }
    }
  }

  async function logout() {
    try {
      // 尝试调用后端logout API
      await api.post('/auth/auth/logout/')
    } catch (error) {
      console.error('Logout API error:', error)
      // 即使API调用失败，也清除本地状态
    } finally {
      // 清除用户状态
      user.value = null
      token.value = null
      localStorage.removeItem('token')
      localStorage.removeItem('user') // 清除localStorage中的用户信息
      // 清除天气缓存
      clearWeatherCache()
    }
  }

  async function fetchProfile() {
    try {
      const response = await api.get('/auth/users/profile/')
      user.value = response.data
      // 更新localStorage中的用户信息
      saveUserToStorage(response.data)
      return response.data
    } catch (error) {
      console.error('Fetch profile error:', error)
      throw error // 抛出错误，让调用者知道失败了
    }
  }

  async function updateSettings(settings) {
    try {
      const response = await api.put('/auth/users/settings/', settings)
      user.value = { ...user.value, ...response.data }
      // 更新localStorage中的用户信息
      saveUserToStorage(user.value)
      return { success: true }
    } catch (error) {
      return { success: false, message: error.response?.data?.message || '更新失败' }
    }
  }

  // 获取用户IP地址
  async function fetchUserIP() {
    try {
      // 如果已有IP地址且未过期（5分钟内），直接返回
      if (userIP.value) {
        const ipTimestamp = localStorage.getItem('userIPTimestamp')
        if (ipTimestamp && Date.now() - parseInt(ipTimestamp) < 5 * 60 * 1000) {
          console.log('使用缓存的IP地址:', userIP.value)
          return userIP.value
        }
      }
      
      console.log('开始获取IP地址...')
      const response = await api.get('/weather/amap/get_ip/')
      const ip = response.data.ip
      
      if (ip) {
        userIP.value = ip
        localStorage.setItem('userIP', ip)
        localStorage.setItem('userIPTimestamp', Date.now().toString())
        console.log('IP地址获取成功:', ip)
        return ip
      }
    } catch (error) {
      console.error('获取IP地址失败:', error)
    }
    return null
  }

  // 预加载首页天气数据（在登录页面调用）
  async function preloadHomeWeatherData() {
    try {
      console.log('开始预加载首页天气数据...')
      
      // 1. 获取IP地址
      const ip = await fetchUserIP()
      if (!ip) {
        console.warn('无法获取IP地址，跳过预加载')
        return
      }

      // 2. 根据IP定位城市
      try {
        const ipLocationResponse = await api.get('/weather/amap/ip_location/', {
          params: { ip: ip }
        })
        const locationData = ipLocationResponse.data
        cachedLocationData.value = locationData
        
        let cityInfo = null
        
        // 3. 获取城市信息
        if (locationData && locationData.city_info && locationData.city_info.city_code) {
          cityInfo = locationData.city_info
          cachedCityInfo.value = cityInfo
        } else if (locationData && locationData.city) {
          // 如果没有city_info，尝试搜索城市
          const cityName = locationData.city.replace('市', '').replace('县', '').replace('区', '')
          try {
            const cityResponse = await api.get('/weather/cities/search/', {
              params: { keyword: cityName }
            })
            if (cityResponse.data && cityResponse.data.length > 0) {
              const matchedCity = cityResponse.data.find(
                (c) => locationData.province && c.province && locationData.province.includes(c.province)
              ) || cityResponse.data[0]
              cityInfo = matchedCity
              cachedCityInfo.value = cityInfo
            }
          } catch (error) {
            console.warn('搜索城市失败:', error)
          }
        }

        // 4. 如果获取到城市信息，预加载天气数据
        if (cityInfo && cityInfo.city_code) {
          const cityCode = cityInfo.city_code
          
          // 并行请求所有天气数据
          const [weatherResponse, forecastResponse, warningResponse] = await Promise.allSettled([
            api.get('/weather/real_time/', { params: { city_code: cityCode } }),
            api.get('/weather/forecast/', { params: { city_code: cityCode, days: 7 } }),
            api.get('/weather/warnings/', { params: { city_code: cityCode } })
          ])

          // 缓存实时天气
          if (weatherResponse.status === 'fulfilled' && weatherResponse.value.data) {
            cachedWeatherData.value = weatherResponse.value.data
            console.log('实时天气数据已缓存')
          }

          // 缓存预报
          if (forecastResponse.status === 'fulfilled' && forecastResponse.value.data) {
            cachedForecasts.value = forecastResponse.value.data.forecasts || []
            console.log('预报数据已缓存')
          }

          // 缓存预警
          if (warningResponse.status === 'fulfilled' && warningResponse.value.data) {
            cachedWarnings.value = warningResponse.value.data.warnings || []
            console.log('预警数据已缓存')
          }

          // 保存缓存时间戳（5分钟有效期）
          localStorage.setItem('weatherCacheTimestamp', Date.now().toString())
          console.log('首页天气数据预加载完成')
        }
      } catch (error) {
        console.warn('IP定位失败，跳过预加载:', error)
      }
    } catch (error) {
      console.error('预加载天气数据失败:', error)
    }
  }

  // 清除缓存的天气数据
  function clearWeatherCache() {
    cachedLocationData.value = null
    cachedCityInfo.value = null
    cachedWeatherData.value = null
    cachedForecasts.value = null
    cachedWarnings.value = null
    localStorage.removeItem('weatherCacheTimestamp')
  }

  // 检查缓存是否有效（5分钟内）
  function isWeatherCacheValid() {
    const timestamp = localStorage.getItem('weatherCacheTimestamp')
    if (!timestamp) return false
    return Date.now() - parseInt(timestamp) < 5 * 60 * 1000
  }

  return {
    user,
    token,
    userIP,
    cachedLocationData,
    cachedCityInfo,
    cachedWeatherData,
    cachedForecasts,
    cachedWarnings,
    isAuthenticated,
    initAuth,
    login,
    register,
    logout,
    fetchProfile,
    updateSettings,
    fetchUserIP,
    preloadHomeWeatherData,
    clearWeatherCache,
    isWeatherCacheValid,
  }
})

