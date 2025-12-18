<template>
  <header class="app-header">
    <div class="header-content">
      <router-link to="/" class="logo">
        <h1>DeepMet2.0</h1>
      </router-link>
      <nav class="nav-menu">
        <router-link to="/" class="nav-link">首页</router-link>
        <router-link to="/browse" class="nav-link">浏览</router-link>
        <el-dropdown trigger="click">
          <span class="nav-link">
            搜索 <el-icon class="el-icon--right"><ArrowDown /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item>
                <router-link to="/search/mass">质量搜索</router-link>
              </el-dropdown-item>
              <el-dropdown-item>
                <router-link to="/search/formula">分子式搜索</router-link>
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
        <router-link to="/admin" class="nav-link">数据管理</router-link>
      </nav>
    </div>
  </header>
</template>

<script setup lang="ts">
import { ArrowDown } from '@element-plus/icons-vue'
</script>

<style scoped>
.app-header {
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-content {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.logo {
  text-decoration: none;
}

.logo h1 {
  font-size: 24px;
  font-weight: 700;
  color: #409eff;
  margin: 0;
}

.nav-menu {
  display: flex;
  align-items: center;
  gap: 24px;
}

.nav-link {
  color: #606266;
  font-size: 15px;
  cursor: pointer;
  transition: color 0.2s;
  display: flex;
  align-items: center;
}

.nav-link:hover {
  color: #409eff;
}

.router-link-active.nav-link {
  color: #409eff;
  font-weight: 500;
}
</style>
