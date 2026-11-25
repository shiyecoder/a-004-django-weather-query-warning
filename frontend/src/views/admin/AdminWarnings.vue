<template>
  <div class="admin-warnings">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>预警管理（按城市编码查询）</span>
        </div>
      </template>
      <el-form inline :model="form" class="search-form">
        <el-form-item label="城市编码">
          <el-input
            v-model="form.city_code"
            placeholder="例如：101010100（北京）"
            clearable
            @keyup.enter="loadWarnings"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadWarnings">查询预警</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="warnings" border>
        <el-table-column prop="city_name" label="城市" width="140" />
        <el-table-column prop="warning_type" label="类型" width="160" />
        <el-table-column prop="warning_level" label="级别" width="100">
          <template #default="{ row }">
            <el-tag :type="getWarningType(row.warning_level)" size="small">
              {{ levelLabel(row.warning_level) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="发布时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.issue_time) }}
          </template>
        </el-table-column>
        <el-table-column label="失效时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.expire_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="warning_content" label="内容" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/api'

const form = reactive({
  city_code: '',
})

const warnings = ref([])

async function loadWarnings() {
  if (!form.city_code) {
    ElMessage.warning('请先输入城市编码')
    return
  }
  try {
    const response = await api.get('/weather/warnings/', {
      params: { city_code: form.city_code },
    })
    warnings.value = response.data.warnings || []
    if (warnings.value.length === 0) {
      ElMessage.info('当前城市暂无活跃预警')
    }
  } catch (error) {
    console.error('加载预警失败:', error)
    ElMessage.error('加载预警失败')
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

function levelLabel(level) {
  const map = {
    red: '红色',
    orange: '橙色',
    yellow: '黄色',
    blue: '蓝色',
  }
  return map[level] || level
}
</script>

<style scoped lang="scss">
.admin-warnings {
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



