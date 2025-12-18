<template>
  <div class="molecule-viewer">
    <el-image
      v-if="smiles"
      :src="imageUrl"
      :preview-src-list="[largeImageUrl]"
      fit="contain"
      :style="{ width: width + 'px', height: height + 'px' }"
      @error="onError"
    >
      <template #error>
        <div class="image-error">
          <span>结构图暂不可用</span>
        </div>
      </template>
      <template #placeholder>
        <div class="image-loading">加载中...</div>
      </template>
    </el-image>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'

interface Props {
  smiles: string
  width?: number
  height?: number
}

const props = withDefaults(defineProps<Props>(), {
  width: 300,
  height: 200,
})

const error = ref(false)

// 普通尺寸图片
const imageUrl = computed(() => {
  if (!props.smiles) return ''
  const encoded = encodeURIComponent(props.smiles)
  return `https://cactus.nci.nih.gov/chemical/structure/${encoded}/image?width=${props.width}&height=${props.height}`
})

// 放大预览用的大图
const largeImageUrl = computed(() => {
  if (!props.smiles) return ''
  const encoded = encodeURIComponent(props.smiles)
  return `https://cactus.nci.nih.gov/chemical/structure/${encoded}/image?width=600&height=500`
})

function onError() {
  error.value = true
}
</script>

<style scoped>
.molecule-viewer {
  display: flex;
  justify-content: center;
  align-items: center;
  background: #fafafa;
  border-radius: 8px;
  padding: 16px;
  min-height: 180px;
}

.molecule-viewer :deep(.el-image) {
  background: #fff;
  border-radius: 4px;
  cursor: zoom-in;
}

.image-loading, .image-error {
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
  height: 100%;
  color: #909399;
  font-size: 14px;
}

.image-error {
  color: #f56c6c;
}
</style>
