<template>
  <div class="admin-cities">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>城市管理</span>
        </div>
      </template>
      <el-form inline :model="searchForm" class="search-form">
        <el-form-item label="关键字">
          <el-input
            v-model="searchForm.keyword"
            placeholder="输入城市名称搜索"
            clearable
            @keyup.enter="searchCities"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="searchCities">搜索</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="cities" border>
        <el-table-column prop="city_name" label="城市" />
        <el-table-column prop="province" label="省份" />
        <el-table-column prop="country" label="国家" width="120" />
        <el-table-column prop="city_code" label="城市编码" width="160" />
        <el-table-column prop="longitude" label="经度" width="120" />
        <el-table-column prop="latitude" label="纬度" width="120" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/api'

const cities = ref([])
const searchForm = reactive({
  keyword: '',
})

onMounted(async () => {
  await loadAllCities()
})

async function loadAllCities() {
  try {
    const response = await api.get('/weather/cities/')
    cities.value = response.data.results || response.data
  } catch (error) {
    console.error('加载城市列表失败:', error)
  }
}

async function searchCities() {
  if (!searchForm.keyword) {
    await loadAllCities()
    return
  }
  try {
    const response = await api.get('/weather/cities/search/', {
      params: { keyword: searchForm.keyword },
    })
    cities.value = response.data
  } catch (error) {
    console.error('搜索城市失败:', error)
    ElMessage.error('搜索城市失败')
  }
}

async function resetSearch() {
  searchForm.keyword = ''
  await loadAllCities()
}
</script>

<style scoped lang="scss">
.admin-cities {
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



