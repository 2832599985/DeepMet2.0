<template>
  <div class="metabolite-table">
    <el-table
      :data="metabolites"
      v-loading="loading"
      stripe
      style="width: 100%"
      @row-click="handleRowClick"
    >
      <el-table-column prop="metabolite_id" label="ID" width="130" />
      <el-table-column prop="name" label="名称" min-width="180" show-overflow-tooltip />
      <el-table-column label="结构" width="100" align="center">
        <template #default="{ row }">
          <img
            v-if="row.smiles"
            :src="getStructureImage(row.smiles)"
            class="structure-thumb"
            @error="(e: Event) => (e.target as HTMLImageElement).style.display = 'none'"
          />
          <span v-else class="no-structure">-</span>
        </template>
      </el-table-column>
      <el-table-column prop="formula" label="分子式" width="120" />
      <el-table-column prop="exact_mass" label="精确质量" width="100">
        <template #default="{ row }">
          {{ row.exact_mass?.toFixed(4) || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="superclass" label="超类" width="150" show-overflow-tooltip />
      <el-table-column prop="status" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="getStatusType(row.status)" size="small">
            {{ getStatusText(row.status) }}
          </el-tag>
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination-container" v-if="total > 0">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import type { Metabolite, MetaboliteStatus } from '@/types'

interface Props {
  metabolites: Metabolite[]
  total: number
  page: number
  perPage: number
  loading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  loading: false,
})

const emit = defineEmits<{
  (e: 'update:page', page: number): void
  (e: 'update:perPage', perPage: number): void
}>()

const router = useRouter()

const currentPage = computed({
  get: () => props.page,
  set: (val) => emit('update:page', val),
})

const pageSize = computed({
  get: () => props.perPage,
  set: (val) => emit('update:perPage', val),
})

function getStructureImage(smiles: string): string {
  const encoded = encodeURIComponent(smiles)
  return `https://cactus.nci.nih.gov/chemical/structure/${encoded}/image?width=80&height=80`
}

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

function handleRowClick(row: Metabolite) {
  router.push(`/metabolite/${row.id}`)
}

function handleSizeChange(size: number) {
  emit('update:perPage', size)
}

function handlePageChange(page: number) {
  emit('update:page', page)
}
</script>

<style scoped>
.metabolite-table {
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.metabolite-table :deep(.el-table__row) {
  cursor: pointer;
}

.metabolite-table :deep(.el-table__cell) {
  padding: 16px 0;
}

.structure-thumb {
  width: 70px;
  height: 70px;
  object-fit: contain;
  background: #fafafa;
  border-radius: 4px;
  padding: 2px;
}

.no-structure {
  color: #c0c4cc;
}

.pagination-container {
  padding: 16px;
  display: flex;
  justify-content: flex-end;
  border-top: 1px solid #ebeef5;
}

.hmdb-link {
  color: #409eff;
  text-decoration: none;
}

.hmdb-link:hover {
  text-decoration: underline;
}
</style>
