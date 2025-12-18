<template>
  <div class="search-view">
    <h1 class="page-title">分子式搜索</h1>

    <div class="search-form card">
      <el-form :model="searchParams" label-width="120px" @submit.prevent="handleSearch">
        <el-form-item label="分子式">
          <el-input
            v-model="searchParams.formula"
            placeholder="例如：C6H12O6"
            style="width: 300px"
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch" :loading="loading">
            搜索
          </el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>

      <div class="search-info" v-if="searched">
        <el-alert
          :title="`找到 ${total} 个代谢物，分子式包含 '${searchParams.formula}'`"
          type="info"
          show-icon
          :closable="false"
        />
      </div>
    </div>

    <MetaboliteTable
      v-if="searched"
      :metabolites="metabolites"
      :total="total"
      :page="searchParams.page"
      :per-page="searchParams.per_page"
      :loading="loading"
      @update:page="handlePageUpdate"
      @update:per-page="handlePerPageUpdate"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import MetaboliteTable from '@/components/MetaboliteTable.vue'
import { searchByFormula } from '@/api/metabolites'
import type { Metabolite, FormulaSearchParams } from '@/types'

const metabolites = ref<Metabolite[]>([])
const total = ref(0)
const loading = ref(false)
const searched = ref(false)

const searchParams = reactive<FormulaSearchParams>({
  formula: '',
  page: 1,
  per_page: 20,
})

async function handleSearch() {
  if (!searchParams.formula.trim()) return

  loading.value = true
  searched.value = true
  try {
    const response = await searchByFormula(searchParams)
    metabolites.value = response.items
    total.value = response.total
  } catch (error) {
    console.error('Search failed:', error)
  } finally {
    loading.value = false
  }
}

function resetSearch() {
  searchParams.formula = ''
  searchParams.page = 1
  metabolites.value = []
  total.value = 0
  searched.value = false
}

function handlePageUpdate(page: number) {
  searchParams.page = page
  handleSearch()
}

function handlePerPageUpdate(perPage: number) {
  searchParams.per_page = perPage
  searchParams.page = 1
  handleSearch()
}
</script>

<style scoped>
.search-view {
  max-width: 100%;
}

.search-form {
  margin-bottom: 20px;
  padding: 24px;
}

.search-info {
  margin-top: 16px;
}
</style>
