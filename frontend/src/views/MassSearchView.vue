<template>
  <div class="search-view">
    <h1 class="page-title">质量搜索</h1>

    <div class="search-form card">
      <el-form :model="searchParams" label-width="120px" @submit.prevent="handleSearch">
        <el-form-item label="精确质量">
          <el-input-number
            v-model="searchParams.mass"
            :precision="6"
            :step="0.001"
            :min="0"
            placeholder="输入精确质量"
            style="width: 200px"
          />
        </el-form-item>
        <el-form-item label="误差范围 (Da)">
          <el-input-number
            v-model="searchParams.tolerance"
            :precision="4"
            :step="0.001"
            :min="0"
            :max="1"
            style="width: 200px"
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
          :title="`找到 ${total} 个代谢物，质量范围：${searchParams.mass} ± ${searchParams.tolerance} Da`"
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
import { searchByMass } from '@/api/metabolites'
import type { Metabolite, MassSearchParams } from '@/types'

const metabolites = ref<Metabolite[]>([])
const total = ref(0)
const loading = ref(false)
const searched = ref(false)

const searchParams = reactive<MassSearchParams>({
  mass: 180.0634,
  tolerance: 0.01,
  page: 1,
  per_page: 20,
})

async function handleSearch() {
  if (!searchParams.mass) return

  loading.value = true
  searched.value = true
  try {
    const response = await searchByMass(searchParams)
    metabolites.value = response.items
    total.value = response.total
  } catch (error) {
    console.error('Search failed:', error)
  } finally {
    loading.value = false
  }
}

function resetSearch() {
  searchParams.mass = 180.0634
  searchParams.tolerance = 0.01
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
