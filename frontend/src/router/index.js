import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresAuth: false },
  },
  {
    path: '/admin',
    component: () => import('@/layouts/AdminLayout.vue'),
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      {
        path: '',
        name: 'AdminDashboard',
        component: () => import('@/views/admin/AdminDashboard.vue'),
      },
      {
        path: 'users',
        name: 'AdminUsers',
        component: () => import('@/views/admin/AdminUsers.vue'),
      },
      {
        path: 'cities',
        name: 'AdminCities',
        component: () => import('@/views/admin/AdminCities.vue'),
      },
      {
        path: 'weather',
        name: 'AdminWeather',
        component: () => import('@/views/admin/AdminWeather.vue'),
      },
      {
        path: 'warnings',
        name: 'AdminWarnings',
        component: () => import('@/views/admin/AdminWarnings.vue'),
      },
    ],
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { requiresAuth: false },
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    redirect: '/home',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'home',
        name: 'Home',
        component: () => import('@/views/Home.vue'),
      },
      {
        path: 'map',
        name: 'Map',
        component: () => import('@/views/Map.vue'),
      },
      {
        path: 'history',
        name: 'History',
        component: () => import('@/views/History.vue'),
      },
      {
        path: 'settings',
        name: 'Settings',
        component: () => import('@/views/Settings.vue'),
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to, from, next) => {
  const userStore = useUserStore()

  // 如果需要认证但还没有初始化，先尝试初始化
  if ((to.meta.requiresAuth || to.meta.requiresAdmin) && userStore.token && !userStore.user) {
    try {
      await userStore.initAuth()
    } catch (error) {
      console.error('初始化认证失败:', error)
      // 如果初始化失败，但token还存在，可能是临时网络问题
      // 不立即跳转，让后端API来决定是否认证失败
      // 如果token被清除了，isAuthenticated会变成false，下面的检查会处理
    }
  }

  // 在可能的初始化之后再计算管理员状态，避免刷新时误判
  const isAdmin = !!(userStore.user && (userStore.user.is_staff || userStore.user.is_superuser))

  // 检查认证状态 - 只有在没有token时才跳转到登录页
  if (to.meta.requiresAuth && !userStore.isAuthenticated) {
    // 如果没有token，跳转到登录页
    if (!userStore.token) {
      next('/login')
      return
    }
    // 如果有token但用户信息加载失败，可能是session认证，允许访问让后端决定
  }

  // 检查管理员权限
  if (to.meta.requiresAdmin) {
    // 如果没有用户信息，尝试再次加载
    if (!userStore.user && userStore.token) {
      try {
        await userStore.initAuth()
      } catch (error) {
        console.error('管理员权限检查时加载用户信息失败:', error)
      }
    }
    
    const currentIsAdmin = !!(userStore.user && (userStore.user.is_staff || userStore.user.is_superuser))
    if (!currentIsAdmin) {
      // 非管理员访问后台，强制回前台首页
      console.log('非管理员访问后台，跳转到前台', { 
        user: userStore.user, 
        is_staff: userStore.user?.is_staff,
        is_superuser: userStore.user?.is_superuser,
        isAdmin: currentIsAdmin 
      })
      next('/home')
      return
    }
  }

  // 已登录用户访问登录/注册页，根据角色跳转
  if ((to.path === '/login' || to.path === '/register') && userStore.isAuthenticated) {
    const currentIsAdmin = !!(userStore.user && (userStore.user.is_staff || userStore.user.is_superuser))
    next(currentIsAdmin ? '/admin' : '/home')
    return
  }

  // 其他情况正常通过
  next()
})

export default router


