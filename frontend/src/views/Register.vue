<template>
  <div class="auth-container">
    <!-- 左侧品牌区域 -->
    <div class="auth-brand">
      <div class="brand-content">
        <div class="brand-logo">
          <div class="logo-circle">
            <el-icon class="logo-icon"><Sunny /></el-icon>
          </div>
          <h1 class="brand-title">WeatherPro</h1>
          <p class="brand-subtitle">专业气象数据服务平台</p>
        </div>
        
        <div class="brand-features">
          <div class="feature-item">
            <el-icon class="feature-icon"><DataLine /></el-icon>
            <div class="feature-content">
              <h3>实时数据</h3>
              <p>精准的实时天气信息</p>
            </div>
          </div>
          <div class="feature-item">
            <el-icon class="feature-icon"><Warning /></el-icon>
            <div class="feature-content">
              <h3>智能预警</h3>
              <p>及时的气象灾害提醒</p>
            </div>
          </div>
          <div class="feature-item">
            <el-icon class="feature-icon"><MapLocation /></el-icon>
            <div class="feature-content">
              <h3>多维度查询</h3>
              <p>支持地图可视化查询</p>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 背景装饰 -->
      <div class="brand-bg">
        <div class="cloud cloud-1"></div>
        <div class="cloud cloud-2"></div>
        <div class="cloud cloud-3"></div>
      </div>
    </div>

    <!-- 右侧注册表单 -->
    <div class="auth-form-wrapper">
      <div class="auth-form-container">
        <div class="form-header">
          <h2>创建账户</h2>
          <p>注册新账户以开始使用我们的服务</p>
        </div>

        <el-form
          ref="registerFormRef"
          :model="registerForm"
          :rules="registerRules"
          class="auth-form"
          label-position="top"
        >
          <el-form-item prop="username" label="用户名">
            <el-input
              v-model="registerForm.username"
              placeholder="请输入用户名"
              size="large"
              prefix-icon="User"
              class="form-input"
            />
          </el-form-item>
          
          <el-form-item prop="email" label="邮箱地址">
            <el-input
              v-model="registerForm.email"
              type="email"
              placeholder="请输入邮箱地址"
              size="large"
              prefix-icon="Message"
              class="form-input"
            />
          </el-form-item>
          
          <el-form-item prop="password" label="密码">
            <el-input
              v-model="registerForm.password"
              type="password"
              placeholder="请输入密码"
              size="large"
              prefix-icon="Lock"
              show-password
              class="form-input"
            />
          </el-form-item>
          
          <el-form-item prop="passwordConfirm" label="确认密码">
            <el-input
              v-model="registerForm.passwordConfirm"
              type="password"
              placeholder="请再次输入密码"
              size="large"
              prefix-icon="Lock"
              show-password
              class="form-input"
              @keyup.enter="handleRegister"
            />
          </el-form-item>

          <el-form-item>
            <el-button
              type="primary"
              size="large"
              class="submit-button"
              :loading="loading"
              @click="handleRegister"
            >
              {{ loading ? '注册中...' : '创建账户' }}
            </el-button>
          </el-form-item>
        </el-form>

        <div class="form-footer">
          <span class="footer-text">已有账户？</span>
          <el-link type="primary" class="footer-link" @click="$router.push('/login')">
            立即登录
          </el-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import { Sunny, DataLine, Warning, MapLocation } from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()
const registerFormRef = ref(null)
const loading = ref(false)

// 页面加载时提前获取IP地址和天气数据
onMounted(async () => {
  await userStore.preloadHomeWeatherData()
})

const registerForm = reactive({
  username: '',
  email: '',
  password: '',
  passwordConfirm: '',
})

const validatePasswordConfirm = (rule, value, callback) => {
  if (value !== registerForm.password) {
    callback(new Error('两次密码输入不一致'))
  } else {
    callback()
  }
}

const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度应在3-20个字符之间', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少为6个字符', trigger: 'blur' }
  ],
  passwordConfirm: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validatePasswordConfirm, trigger: 'blur' },
  ],
}

async function handleRegister() {
  if (!registerFormRef.value) return
  
  await registerFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      const result = await userStore.register(
        registerForm.username,
        registerForm.email,
        registerForm.password
      )
      loading.value = false
      
      if (result.success) {
        ElMessage.success('注册成功')
        router.push('/')
      } else {
        ElMessage.error(result.message || '注册失败')
      }
    }
  })
}
</script>

<style scoped lang="scss">
.auth-container {
  min-height: 100vh;
  display: flex;
  background: #f5f7fa;
}

// 左侧品牌区域
.auth-brand {
  flex: 1;
  position: relative;
  background: linear-gradient(135deg, #1e3c72 0%, #2a5298 50%, #3b6cb0 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 60px 80px;
  overflow: hidden;
  
  .brand-content {
    position: relative;
    z-index: 2;
    width: 100%;
    max-width: 500px;
  }
  
  .brand-logo {
    margin-bottom: 60px;
    
    .logo-circle {
      width: 80px;
      height: 80px;
      background: rgba(255, 255, 255, 0.15);
      backdrop-filter: blur(10px);
      border-radius: 20px;
      display: flex;
      align-items: center;
      justify-content: center;
      margin-bottom: 24px;
      border: 1px solid rgba(255, 255, 255, 0.2);
      
      .logo-icon {
        font-size: 40px;
        color: #fff;
      }
    }
    
    .brand-title {
      font-size: 42px;
      font-weight: 700;
      color: #fff;
      margin-bottom: 12px;
      letter-spacing: -0.5px;
    }
    
    .brand-subtitle {
      font-size: 16px;
      color: rgba(255, 255, 255, 0.8);
      font-weight: 400;
    }
  }
  
  .brand-features {
    .feature-item {
      display: flex;
      align-items: flex-start;
      gap: 16px;
      margin-bottom: 32px;
      
      .feature-icon {
        font-size: 24px;
        color: rgba(255, 255, 255, 0.9);
        margin-top: 4px;
        flex-shrink: 0;
      }
      
      .feature-content {
        h3 {
          font-size: 18px;
          font-weight: 600;
          color: #fff;
          margin-bottom: 4px;
        }
        
        p {
          font-size: 14px;
          color: rgba(255, 255, 255, 0.7);
          line-height: 1.5;
        }
      }
    }
  }
  
  // 背景装饰云朵
  .brand-bg {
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

// 右侧表单区域
.auth-form-wrapper {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
  background: #fff;
}

.auth-form-container {
  width: 100%;
  max-width: 440px;
  animation: slideIn 0.6s ease-out;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateX(30px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.form-header {
  margin-bottom: 40px;
  
  h2 {
    font-size: 32px;
    font-weight: 700;
    color: #1a1a1a;
    margin-bottom: 8px;
    letter-spacing: -0.5px;
  }
  
  p {
    font-size: 15px;
    color: #6b7280;
    line-height: 1.5;
  }
}

.auth-form {
  .form-input {
    :deep(.el-input__wrapper) {
      border-radius: 10px;
      box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
      transition: all 0.3s;
      
      &:hover {
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.12);
      }
      
      &.is-focus {
        box-shadow: 0 0 0 3px rgba(64, 158, 255, 0.1);
      }
    }
  }
  
  :deep(.el-form-item__label) {
    font-weight: 500;
    color: #374151;
    font-size: 14px;
    margin-bottom: 8px;
    padding: 0;
  }
  
  .submit-button {
    width: 100%;
    height: 48px;
    font-size: 16px;
    font-weight: 600;
    border-radius: 10px;
    margin-top: 8px;
    background: linear-gradient(135deg, #409eff 0%, #337ecc 100%);
    border: none;
    transition: all 0.3s;
    
    &:hover {
      background: linear-gradient(135deg, #337ecc 0%, #2a6bb3 100%);
      transform: translateY(-1px);
      box-shadow: 0 4px 12px rgba(64, 158, 255, 0.3);
    }
    
    &:active {
      transform: translateY(0);
    }
  }
}

.form-footer {
  margin-top: 32px;
  text-align: center;
  font-size: 14px;
  
  .footer-text {
    color: #6b7280;
    margin-right: 8px;
  }
  
  .footer-link {
    font-weight: 500;
    text-decoration: none;
    
    &:hover {
      text-decoration: underline;
    }
  }
}

// 响应式设计
@media (max-width: 1024px) {
  .auth-container {
    flex-direction: column;
  }
  
  .auth-brand {
    padding: 40px;
    min-height: 300px;
    
    .brand-logo {
      margin-bottom: 40px;
      
      .brand-title {
        font-size: 32px;
      }
    }
    
    .brand-features {
      .feature-item {
        margin-bottom: 24px;
      }
    }
  }
  
  .auth-form-wrapper {
    padding: 32px 24px;
  }
}

@media (max-width: 640px) {
  .auth-brand {
    padding: 32px 24px;
    
    .brand-logo {
      .logo-circle {
        width: 64px;
        height: 64px;
        
        .logo-icon {
          font-size: 32px;
        }
      }
      
      .brand-title {
        font-size: 28px;
      }
    }
    
    .brand-features {
      .feature-item {
        .feature-content {
          h3 {
            font-size: 16px;
          }
          
          p {
            font-size: 13px;
          }
        }
      }
    }
  }
  
  .form-header {
    h2 {
      font-size: 28px;
    }
  }
}
</style>
