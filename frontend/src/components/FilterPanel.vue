<template>
  <div class="filter-panel">
    <el-form :inline="true" @submit.prevent>
      <el-form-item label="搜索">
        <el-input
          v-model="localFilters.search"
          placeholder="名称、ID、分子式..."
          clearable
          @clear="emitFilters"
          @keyup.enter="emitFilters"
          style="width: 200px"
        />
      </el-form-item>

      <el-form-item label="超类">
        <el-select
          v-model="localFilters.superclass"
          placeholder="全部"
          clearable
          @change="emitFilters"
          style="width: 180px"
        >
          <el-option
            v-for="item in classifications.superclasses"
            :key="item.name"
            :label="`${item.name} (${item.count})`"
            :value="item.name"
          />
        </el-select>
      </el-form-item>

      <el-form-item label="类别">
        <el-select
          v-model="localFilters.class_name"
          placeholder="全部"
          clearable
          @change="emitFilters"
          style="width: 180px"
        >
          <el-option
            v-for="item in classifications.classes"
            :key="item.name"
            :label="`${item.name} (${item.count})`"
            :value="item.name"
          />
        </el-select>
      </el-form-item>

      <el-form-item label="子类">
        <el-select
          v-model="localFilters.subclass"
          placeholder="全部"
          clearable
          @change="emitFilters"
          style="width: 180px"
        >
          <el-option
            v-for="item in classifications.subclasses"
            :key="item.name"
            :label="`${item.name} (${item.count})`"
            :value="item.name"
          />
        </el-select>
      </el-form-item>

      <el-form-item label="状态">
        <el-select
          v-model="localFilters.status"
          placeholder="全部"
          clearable
          @change="emitFilters"
          style="width: 130px"
        >
          <el-option label="已定量" value="quantified" />
          <el-option label="已检测" value="detected" />
          <el-option label="预测" value="expected" />
        </el-select>
      </el-form-item>

      <el-form-item>
        <el-button type="primary" @click="emitFilters">搜索</el-button>
        <el-button @click="resetFilters">重置</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import type { MetaboliteFilters, ClassificationResponse, MetaboliteStatus } from '@/types'
import { getClassifications } from '@/api/metabolites'

interface Props {
  filters: MetaboliteFilters
}

const props = defineProps<Props>()
const emit = defineEmits<{
  (e: 'update:filters', filters: MetaboliteFilters): void
}>()

const localFilters = reactive<{
  search: string
  superclass: string
  class_name: string
  subclass: string
  status: MetaboliteStatus | ''
}>({
  search: props.filters.search || '',
  superclass: props.filters.superclass || '',
  class_name: props.filters.class_name || '',
  subclass: props.filters.subclass || '',
  status: props.filters.status || '',
})

const classifications = ref<ClassificationResponse>({
  superclasses: [],
  classes: [],
  subclasses: [],
})

onMounted(async () => {
  try {
    classifications.value = await getClassifications()
  } catch (error) {
    console.error('Failed to load classifications:', error)
  }
})

function emitFilters() {
  const newFilters: MetaboliteFilters = {
    page: 1,
    per_page: props.filters.per_page,
  }
  if (localFilters.search) newFilters.search = localFilters.search
  if (localFilters.superclass) newFilters.superclass = localFilters.superclass
  if (localFilters.class_name) newFilters.class_name = localFilters.class_name
  if (localFilters.subclass) newFilters.subclass = localFilters.subclass
  if (localFilters.status) newFilters.status = localFilters.status as MetaboliteStatus

  emit('update:filters', newFilters)
}

function resetFilters() {
  localFilters.search = ''
  localFilters.superclass = ''
  localFilters.class_name = ''
  localFilters.subclass = ''
  localFilters.status = ''
  emitFilters()
}
</script>

<style scoped>
.filter-panel {
  background: #fff;
  padding: 16px 20px;
  border-radius: 8px;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}
</style>
