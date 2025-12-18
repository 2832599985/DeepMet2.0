<template>
  <div class="browse-view">
    <h1 class="page-title">浏览化合物</h1>

    <FilterPanel :filters="filters" @update:filters="handleFilterUpdate" />

    <MetaboliteTable
      :metabolites="metabolites"
      :total="total"
      :page="filters.page"
      :per-page="filters.per_page"
      :loading="loading"
      @update:page="handlePageUpdate"
      @update:per-page="handlePerPageUpdate"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, watch } from 'vue'
import FilterPanel from '@/components/FilterPanel.vue'
import MetaboliteTable from '@/components/MetaboliteTable.vue'
import { getMetabolites } from '@/api/metabolites'
import type { Metabolite, MetaboliteFilters } from '@/types'

const metabolites = ref<Metabolite[]>([])
const total = ref(0)
const loading = ref(false)

const filters = reactive<MetaboliteFilters>({
  page: 1,
  per_page: 20,
})

async function loadData() {
  loading.value = true
  try {
    const response = await getMetabolites(filters)
    metabolites.value = response.items
    total.value = response.total
  } catch (error) {
    console.error('Failed to load metabolites:', error)
  } finally {
    loading.value = false
  }
}

function handleFilterUpdate(newFilters: MetaboliteFilters) {
  Object.assign(filters, newFilters)
  loadData()
}

function handlePageUpdate(page: number) {
  filters.page = page
  loadData()
}

function handlePerPageUpdate(perPage: number) {
  filters.per_page = perPage
  filters.page = 1
  loadData()
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.browse-view {
  max-width: 100%;
}
</style>
