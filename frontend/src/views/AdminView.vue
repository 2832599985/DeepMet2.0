<template>
  <div class="admin-view">
    <h1 class="page-title">数据管理</h1>

    <!-- 数据统计 -->
    <div class="stats-section card">
      <h2>数据库统计</h2>
      <div class="stats-grid" v-loading="loadingStats">
        <div class="stat-item">
          <div class="stat-value">{{ stats.total_count }}</div>
          <div class="stat-label">总数据量</div>
        </div>
        <div class="stat-item">
          <div class="stat-value success">{{ stats.quantified_count }}</div>
          <div class="stat-label">已定量</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">{{ stats.detected_count }}</div>
          <div class="stat-label">已检测</div>
        </div>
        <div class="stat-item">
          <div class="stat-value info">{{ stats.expected_count }}</div>
          <div class="stat-label">预测</div>
        </div>
      </div>
      <div class="stats-actions">
        <el-button @click="refreshStats" :loading="loadingStats">
          刷新统计
        </el-button>
        <el-popconfirm
          title="确定要清空所有数据吗？此操作不可恢复！"
          confirm-button-text="确定清空"
          cancel-button-text="取消"
          @confirm="handleClearData"
        >
          <template #reference>
            <el-button type="danger" :disabled="scraperStatus.is_running">
              清空数据
            </el-button>
          </template>
        </el-popconfirm>
      </div>
    </div>

    <!-- 爬取控制 -->
    <div class="scraper-section card">
      <h2>AllCCS 数据爬取</h2>

      <!-- 状态提示 -->
      <div v-if="hmdbStatus" class="hmdb-status" :class="hmdbStatus.status">
        <span>{{ hmdbStatus.message }}</span>
      </div>

      <div class="scraper-form">
        <el-form :inline="true" :model="scraperForm">
          <el-form-item label="爬取数量">
            <el-input-number
              v-model="scraperForm.count"
              :min="1"
              :max="10000"
              :step="100"
              :disabled="scraperStatus.is_running"
            />
          </el-form-item>
          <el-form-item label="起始偏移">
            <el-input-number
              v-model="scraperForm.start_from"
              :min="0"
              :disabled="scraperStatus.is_running"
              placeholder="0=自动"
            />
            <span class="form-tip">0 表示从现有数据之后继续</span>
          </el-form-item>
          <el-form-item>
            <el-button
              @click="handleCheckHealth"
              :loading="checkingHealth"
              :disabled="scraperStatus.is_running"
            >
              检测连接
            </el-button>
            <el-button
              type="primary"
              @click="handleStartScraper"
              :loading="starting"
              :disabled="scraperStatus.is_running"
            >
              {{ scraperStatus.is_running ? '爬取中...' : '开始爬取' }}
            </el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- 爬取状态 -->
      <div class="scraper-status" v-if="scraperStatus.task_id">
        <div class="status-header">
          <span class="status-label">任务状态:</span>
          <el-tag :type="getStatusType(scraperStatus.status)">
            {{ getStatusText(scraperStatus.status) }}
          </el-tag>
          <span class="task-id">任务ID: {{ scraperStatus.task_id }}</span>
        </div>

        <el-progress
          :percentage="scraperStatus.progress"
          :status="getProgressStatus(scraperStatus.status)"
          :stroke-width="20"
          :format="formatProgress"
          :duration="0.3"
          class="scraper-progress"
        />

        <div class="status-detail" :class="{ 'error-text': scraperStatus.status === 'failed' }">
          <span>{{ scraperStatus.message }}</span>
        </div>

        <div class="status-numbers">
          <span>目标: {{ scraperStatus.total }}</span>
          <span class="success">成功: <span class="num-animate">{{ scraperStatus.completed }}</span></span>
          <span class="danger">失败: {{ scraperStatus.failed }}</span>
        </div>
      </div>
    </div>

    <!-- 使用说明 -->
    <div class="help-section card">
      <h2>使用说明</h2>
      <ul>
        <li>数据来源于 <a href="http://allccs.zhulab.cn" target="_blank">AllCCS (All Collision Cross Section)</a> 数据库</li>
        <li>AllCCS 包含超过 200 万条代谢物数据，每条数据包含名称、分子式、精确质量、SMILES 等信息</li>
        <li>每次最多爬取 10000 条数据</li>
        <li>起始偏移为 0 时，系统会自动从数据库已有数量之后继续爬取</li>
        <li>爬取过程中请勿关闭页面，但可以切换到其他页面</li>
      </ul>
    </div>

    <!-- 数据列表管理 -->
    <div class="data-section card">
      <h2>数据列表</h2>
      <div class="data-toolbar">
        <el-input
          v-model="dataSearch"
          placeholder="搜索名称或ID..."
          style="width: 250px"
          clearable
          @keyup.enter="loadDataList"
        >
          <template #append>
            <el-button @click="loadDataList">搜索</el-button>
          </template>
        </el-input>
        <el-popconfirm
          v-if="selectedIds.length > 0"
          :title="`确定要删除选中的 ${selectedIds.length} 条数据吗？`"
          confirm-button-text="确定删除"
          cancel-button-text="取消"
          @confirm="handleBatchDelete"
        >
          <template #reference>
            <el-button type="danger">
              删除选中 ({{ selectedIds.length }})
            </el-button>
          </template>
        </el-popconfirm>
        <el-popconfirm
          title="确定要删除全部数据吗？此操作不可恢复！"
          confirm-button-text="确定删除"
          cancel-button-text="取消"
          @confirm="handleDeleteAll"
        >
          <template #reference>
            <el-button type="danger" :disabled="dataTotal === 0 || scraperStatus.is_running">
              全部删除 ({{ dataTotal }})
            </el-button>
          </template>
        </el-popconfirm>
      </div>

      <el-table
        :data="dataList"
        v-loading="loadingData"
        @selection-change="handleSelectionChange"
        style="width: 100%"
      >
        <el-table-column type="selection" width="50" />
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="metabolite_id" label="代谢物ID" width="150" />
        <el-table-column prop="name" label="名称" min-width="200" show-overflow-tooltip />
        <el-table-column prop="formula" label="分子式" width="120" />
        <el-table-column prop="exact_mass" label="精确质量" width="110">
          <template #default="{ row }">
            {{ row.exact_mass?.toFixed(4) || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-popconfirm
              title="确定要删除此数据吗？"
              confirm-button-text="删除"
              cancel-button-text="取消"
              @confirm="handleDeleteOne(row.id)"
            >
              <template #reference>
                <el-button type="danger" size="small" text>删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <div class="data-pagination">
        <el-pagination
          v-model:current-page="dataPage"
          v-model:page-size="dataPageSize"
          :total="dataTotal"
          :page-sizes="[20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          @size-change="loadDataList"
          @current-change="loadDataList"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  startScraper,
  getScraperStatus,
  getDatabaseStats,
  clearData,
  checkHmdbHealth,
  type ScraperStatus,
  type DatabaseStats,
} from '@/api/scraper'
import { getMetabolites, deleteMetabolite, batchDeleteMetabolites } from '@/api/metabolites'
import type { Metabolite } from '@/types'

const loadingStats = ref(false)
const starting = ref(false)
const checkingHealth = ref(false)
const hmdbStatus = ref<{ status: string; message: string } | null>(null)

const stats = reactive<DatabaseStats>({
  total_count: 0,
  quantified_count: 0,
  detected_count: 0,
  expected_count: 0,
})

const scraperStatus = reactive<ScraperStatus>({
  task_id: null,
  status: 'idle',
  total: 0,
  completed: 0,
  failed: 0,
  progress: 0,
  message: '',
  is_running: false,
})

const scraperForm = reactive({
  count: 100,
  start_from: 0,
})

let pollTimer: number | null = null

// Data management
const dataList = ref<Metabolite[]>([])
const dataSearch = ref('')
const dataPage = ref(1)
const dataPageSize = ref(20)
const dataTotal = ref(0)
const selectedIds = ref<number[]>([])
const loadingData = ref(false)

async function refreshStats() {
  loadingStats.value = true
  try {
    const data = await getDatabaseStats()
    Object.assign(stats, data)
  } catch (error) {
    console.error('Failed to load stats:', error)
  } finally {
    loadingStats.value = false
  }
}

async function refreshScraperStatus() {
  try {
    const data = await getScraperStatus()
    Object.assign(scraperStatus, data)
  } catch (error) {
    console.error('Failed to load scraper status:', error)
  }
}

async function handleStartScraper() {
  starting.value = true
  try {
    // 先检查 HMDB 网站状态
    const health = await checkHmdbHealth()
    hmdbStatus.value = health

    if (health.status === 'error') {
      ElMessage.error(health.message)
      return
    }

    if (health.status === 'warning') {
      ElMessage.warning(health.message)
    }

    const result = await startScraper({
      count: scraperForm.count,
      start_from: scraperForm.start_from,
    })
    ElMessage.success(result.message)
    startPolling()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '启动失败')
  } finally {
    starting.value = false
  }
}

async function handleCheckHealth() {
  checkingHealth.value = true
  try {
    const health = await checkHmdbHealth()
    hmdbStatus.value = health
    if (health.status === 'ok') {
      ElMessage.success(health.message)
    } else if (health.status === 'warning') {
      ElMessage.warning(health.message)
    } else {
      ElMessage.error(health.message)
    }
  } catch (error: any) {
    ElMessage.error('检测失败')
  } finally {
    checkingHealth.value = false
  }
}

async function handleClearData() {
  try {
    await clearData()
    ElMessage.success('数据已清空')
    refreshStats()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '清空失败')
  }
}

function startPolling() {
  if (pollTimer) return

  pollTimer = window.setInterval(async () => {
    await refreshScraperStatus()

    if (!scraperStatus.is_running && scraperStatus.status !== 'idle') {
      // 任务结束，刷新统计并停止轮询
      refreshStats()
      if (scraperStatus.status === 'completed') {
        ElMessage.success(scraperStatus.message || '爬取完成！')
      } else if (scraperStatus.status === 'failed') {
        ElMessage.error(scraperStatus.message || '爬取失败')
      }
      stopPolling()
    }
  }, 300)
}

function stopPolling() {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
}

function getStatusType(status: string): '' | 'success' | 'warning' | 'danger' | 'info' {
  switch (status) {
    case 'completed':
      return 'success'
    case 'running':
      return 'warning'
    case 'failed':
      return 'danger'
    default:
      return 'info'
  }
}

function getStatusText(status: string): string {
  switch (status) {
    case 'pending':
      return '等待中'
    case 'running':
      return '运行中'
    case 'completed':
      return '已完成'
    case 'failed':
      return '失败'
    default:
      return '空闲'
  }
}

function getProgressStatus(status: string): '' | 'success' | 'exception' | 'warning' {
  switch (status) {
    case 'completed':
      return 'success'
    case 'failed':
      return 'exception'
    case 'running':
      return ''
    default:
      return ''
  }
}

function formatProgress(percentage: number): string {
  return `${percentage.toFixed(1)}%`
}

// Data management functions
async function loadDataList() {
  loadingData.value = true
  try {
    const response = await getMetabolites({
      page: dataPage.value,
      per_page: dataPageSize.value,
      search: dataSearch.value || undefined,
    })
    dataList.value = response.items
    dataTotal.value = response.total
  } catch (error) {
    console.error('Failed to load data list:', error)
    ElMessage.error('加载数据列表失败')
  } finally {
    loadingData.value = false
  }
}

function handleSelectionChange(selection: Metabolite[]) {
  selectedIds.value = selection.map((item) => item.id)
}

async function handleDeleteOne(id: number) {
  try {
    await deleteMetabolite(id)
    ElMessage.success('删除成功')
    loadDataList()
    refreshStats()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '删除失败')
  }
}

async function handleBatchDelete() {
  if (selectedIds.value.length === 0) return

  try {
    const result = await batchDeleteMetabolites(selectedIds.value)
    ElMessage.success(`成功删除 ${result.deleted} 条数据`)
    selectedIds.value = []
    loadDataList()
    refreshStats()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '批量删除失败')
  }
}

async function handleDeleteAll() {
  try {
    await clearData()
    ElMessage.success('全部数据已删除')
    selectedIds.value = []
    loadDataList()
    refreshStats()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '删除失败')
  }
}

onMounted(async () => {
  await Promise.all([refreshStats(), refreshScraperStatus(), loadDataList()])

  // 如果有任务在运行，开始轮询
  if (scraperStatus.is_running) {
    startPolling()
  }
})

onUnmounted(() => {
  stopPolling()
})
</script>

<style scoped>
.admin-view {
  max-width: 900px;
  margin: 0 auto;
}

.card {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.card h2 {
  font-size: 18px;
  margin: 0 0 20px;
  color: #303133;
  border-bottom: 1px solid #ebeef5;
  padding-bottom: 12px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 20px;
}

.stat-item {
  text-align: center;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #303133;
}

.stat-value.success {
  color: #67c23a;
}

.stat-value.info {
  color: #909399;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 8px;
}

.stats-actions {
  display: flex;
  gap: 12px;
}

.scraper-form {
  margin-bottom: 24px;
}

.hmdb-status {
  padding: 12px 16px;
  border-radius: 6px;
  margin-bottom: 16px;
  font-size: 14px;
}

.hmdb-status.ok {
  background: #f0f9ff;
  color: #67c23a;
  border: 1px solid #b3e19d;
}

.hmdb-status.warning {
  background: #fdf6ec;
  color: #e6a23c;
  border: 1px solid #f3d19e;
}

.hmdb-status.error {
  background: #fef0f0;
  color: #f56c6c;
  border: 1px solid #fbc4c4;
}

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-left: 8px;
}

.scraper-status {
  background: #f5f7fa;
  border-radius: 8px;
  padding: 20px;
}

.status-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.status-label {
  color: #606266;
}

.task-id {
  font-size: 12px;
  color: #909399;
  margin-left: auto;
}

.status-detail {
  margin-top: 12px;
  font-size: 14px;
  color: #606266;
}

.status-detail.error-text {
  color: #f56c6c;
  font-weight: 500;
}

.status-numbers {
  margin-top: 12px;
  display: flex;
  gap: 20px;
  font-size: 14px;
}

.status-numbers .success {
  color: #67c23a;
}

.status-numbers .danger {
  color: #f56c6c;
}

/* 进度条动画 */
.scraper-progress {
  transition: all 0.3s ease;
}

.scraper-progress :deep(.el-progress-bar__inner) {
  transition: width 0.3s ease !important;
}

.num-animate {
  display: inline-block;
  min-width: 50px;
  font-weight: bold;
  transition: all 0.2s ease;
}

.help-section ul {
  padding-left: 20px;
  color: #606266;
  line-height: 2;
}

.help-section a {
  color: #409eff;
  text-decoration: none;
}

.help-section a:hover {
  text-decoration: underline;
}

/* Data management section */
.data-toolbar {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.data-pagination {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
</style>
