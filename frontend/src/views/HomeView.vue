<template>
  <div class="home-view">
    <section class="hero">
      <h1>DeepMet2.0</h1>
      <p class="subtitle">代谢物数据库 - 存储、浏览与检索</p>
      <div class="hero-actions">
        <el-button type="primary" size="large" @click="$router.push('/browse')">
          浏览化合物
        </el-button>
      </div>
    </section>

    <section class="features">
      <h2>搜索方式</h2>
      <div class="feature-grid">
        <div class="feature-card" @click="$router.push('/browse')">
          <el-icon size="40" color="#409eff"><Grid /></el-icon>
          <h3>浏览全部</h3>
          <p>按分类层级筛选浏览所有代谢物</p>
        </div>
        <div class="feature-card" @click="$router.push('/search/mass')">
          <el-icon size="40" color="#67c23a"><Aim /></el-icon>
          <h3>质量搜索</h3>
          <p>按精确质量搜索，支持自定义误差范围</p>
        </div>
        <div class="feature-card" @click="$router.push('/search/formula')">
          <el-icon size="40" color="#e6a23c"><Document /></el-icon>
          <h3>分子式搜索</h3>
          <p>按化学分子式查找代谢物</p>
        </div>
      </div>
    </section>

    <section class="stats" v-if="stats">
      <h2>数据库统计</h2>
      <div class="stats-grid">
        <div class="stat-card">
          <span class="stat-value">{{ stats.total.toLocaleString() }}</span>
          <span class="stat-label">代谢物总数</span>
        </div>
        <div class="stat-card">
          <span class="stat-value">{{ stats.superclasses }}</span>
          <span class="stat-label">超类数量</span>
        </div>
        <div class="stat-card">
          <span class="stat-value">{{ stats.classes }}</span>
          <span class="stat-label">类别数量</span>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Grid, Aim, Document } from '@element-plus/icons-vue'
import { getMetabolites, getClassifications } from '@/api/metabolites'

const stats = ref<{
  total: number
  superclasses: number
  classes: number
} | null>(null)

onMounted(async () => {
  try {
    const [metabolites, classifications] = await Promise.all([
      getMetabolites({ page: 1, per_page: 1 }),
      getClassifications(),
    ])
    stats.value = {
      total: metabolites.total,
      superclasses: classifications.superclasses.length,
      classes: classifications.classes.length,
    }
  } catch (error) {
    console.error('Failed to load stats:', error)
  }
})
</script>

<style scoped>
.home-view {
  max-width: 1000px;
  margin: 0 auto;
}

.hero {
  text-align: center;
  padding: 60px 20px;
}

.hero h1 {
  font-size: 48px;
  font-weight: 700;
  color: #303133;
  margin-bottom: 16px;
}

.subtitle {
  font-size: 20px;
  color: #606266;
  margin-bottom: 32px;
}

.hero-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
}

.features {
  padding: 40px 20px;
}

.features h2 {
  text-align: center;
  font-size: 28px;
  margin-bottom: 32px;
  color: #303133;
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 24px;
}

.feature-card {
  background: #fff;
  padding: 32px;
  border-radius: 12px;
  text-align: center;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.feature-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.feature-card h3 {
  font-size: 20px;
  margin: 16px 0 8px;
  color: #303133;
}

.feature-card p {
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
}

.stats {
  padding: 40px 20px;
}

.stats h2 {
  text-align: center;
  font-size: 28px;
  margin-bottom: 32px;
  color: #303133;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 24px;
}

.stat-card {
  background: #fff;
  padding: 32px;
  border-radius: 12px;
  text-align: center;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.stat-value {
  display: block;
  font-size: 36px;
  font-weight: 700;
  color: #409eff;
}

.stat-label {
  display: block;
  margin-top: 8px;
  color: #606266;
  font-size: 14px;
}
</style>
