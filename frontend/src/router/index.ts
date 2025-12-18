import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/HomeView.vue'),
  },
  {
    path: '/browse',
    name: 'Browse',
    component: () => import('@/views/BrowseView.vue'),
  },
  {
    path: '/metabolite/:id',
    name: 'MetaboliteDetail',
    component: () => import('@/views/MetaboliteDetailView.vue'),
    props: true,
  },
  {
    path: '/search/mass',
    name: 'MassSearch',
    component: () => import('@/views/MassSearchView.vue'),
  },
  {
    path: '/search/formula',
    name: 'FormulaSearch',
    component: () => import('@/views/FormulaSearchView.vue'),
  },
  {
    path: '/admin',
    name: 'Admin',
    component: () => import('@/views/AdminView.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
