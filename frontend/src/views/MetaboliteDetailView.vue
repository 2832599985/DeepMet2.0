<template>
  <div class="detail-view" v-loading="loading">
    <div v-if="metabolite" class="metabolite-detail">
      <div class="detail-header">
        <el-button @click="$router.back()" :icon="ArrowLeft">返回</el-button>
        <h1>{{ metabolite.name }}</h1>
        <el-tag :type="getStatusType(metabolite.status)" size="large">
          {{ getStatusText(metabolite.status) }}
        </el-tag>
      </div>

      <div class="detail-grid">
        <div class="detail-card main-info">
          <h2>基本信息</h2>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="代谢物 ID">
              {{ metabolite.metabolite_id }}
            </el-descriptions-item>
            <el-descriptions-item label="名称">
              {{ metabolite.name }}
            </el-descriptions-item>
            <el-descriptions-item label="分子式">
              {{ metabolite.formula || '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="精确质量">
              {{ metabolite.exact_mass?.toFixed(6) || '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="HMDB ID">
              <a
                v-if="metabolite.hmdb_id"
                :href="`https://hmdb.ca/metabolites/${metabolite.hmdb_id}`"
                target="_blank"
                class="external-link"
              >
                {{ metabolite.hmdb_id }}
                <el-icon><Link /></el-icon>
              </a>
              <span v-else>-</span>
            </el-descriptions-item>
            <el-descriptions-item label="检测频率">
              {{ metabolite.frequency }}
            </el-descriptions-item>
          </el-descriptions>
        </div>

        <div class="detail-card classification">
          <h2>分类信息</h2>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="超类">
              {{ metabolite.superclass || '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="类别">
              {{ metabolite.class_name || '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="子类">
              {{ metabolite.subclass || '-' }}
            </el-descriptions-item>
          </el-descriptions>
        </div>

        <div class="detail-card structure" v-if="metabolite.smiles">
          <h2>分子结构</h2>
          <div class="structure-container">
            <MoleculeViewer :smiles="metabolite.smiles" :width="350" :height="250" />
          </div>
          <div class="smiles-container">
            <span class="smiles-label">SMILES:</span>
            <code class="smiles-code">{{ metabolite.smiles }}</code>
            <el-button size="small" @click="copySmiles">复制</el-button>
          </div>
        </div>

        <div class="detail-card description" v-if="metabolite.description">
          <h2>描述</h2>
          <p>{{ metabolite.description }}</p>
        </div>
      </div>
    </div>

    <el-empty v-else-if="!loading" description="未找到该代谢物" />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ArrowLeft, Link } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { getMetabolite } from '@/api/metabolites'
import MoleculeViewer from '@/components/MoleculeViewer.vue'
import type { Metabolite, MetaboliteStatus } from '@/types'

const route = useRoute()
const metabolite = ref<Metabolite | null>(null)
const loading = ref(true)

function getStatusType(status: MetaboliteStatus): '' | 'success' | 'warning' | 'info' {
  switch (status) {
    case 'quantified':
      return 'success'
    case 'detected':
      return ''
    case 'expected':
      return 'info'
    default:
      return 'info'
  }
}

function getStatusText(status: MetaboliteStatus): string {
  switch (status) {
    case 'quantified':
      return '已定量'
    case 'detected':
      return '已检测'
    case 'expected':
      return '预测'
    default:
      return status
  }
}

async function copySmiles() {
  if (metabolite.value?.smiles) {
    await navigator.clipboard.writeText(metabolite.value.smiles)
    ElMessage.success('SMILES 已复制到剪贴板')
  }
}

onMounted(async () => {
  try {
    const id = Number(route.params.id)
    metabolite.value = await getMetabolite(id)
  } catch (error) {
    console.error('Failed to load metabolite:', error)
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.detail-view {
  max-width: 1000px;
  margin: 0 auto;
}

.detail-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}

.detail-header h1 {
  flex: 1;
  font-size: 28px;
  margin: 0;
  color: #303133;
}

.detail-grid {
  display: grid;
  gap: 20px;
}

.detail-card {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.detail-card h2 {
  font-size: 18px;
  margin: 0 0 16px;
  color: #303133;
  border-bottom: 1px solid #ebeef5;
  padding-bottom: 12px;
}

.external-link {
  color: #409eff;
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.external-link:hover {
  text-decoration: underline;
}

.smiles-container {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #ebeef5;
}

.smiles-label {
  color: #909399;
  font-size: 13px;
  white-space: nowrap;
}

.smiles-code {
  flex: 1;
  background: #f5f7fa;
  padding: 8px 12px;
  border-radius: 4px;
  word-break: break-all;
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 12px;
  color: #606266;
}

.structure-container {
  display: flex;
  justify-content: center;
  background: #fafafa;
  border-radius: 8px;
  padding: 16px;
}

.description p {
  color: #606266;
  line-height: 1.8;
}
</style>
