import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'dashboard', component: () => import('../views/DashboardView.vue'), meta: { title: '向量可视化' } },
  { path: '/questionnaire', name: 'questionnaire', component: () => import('../views/QuestionnaireView.vue'), meta: { title: '问诊录入' } },
  { path: '/collect', name: 'collect', component: () => import('../views/CollectView.vue'), meta: { title: '舌象/声纹采集' } },
  { path: '/report', name: 'report', component: () => import('../views/ReportView.vue'), meta: { title: '报告查看' } },
  { path: '/knowledge-base', name: 'knowledge-base', component: () => import('../views/KnowledgeBaseView.vue'), meta: { title: '知识库管理' } },
  { path: '/users', name: 'users', component: () => import('../views/UserManageView.vue'), meta: { title: '用户管理' } },
  { path: '/notifications', name: 'notifications', component: () => import('../views/NotificationsView.vue'), meta: { title: '提醒通知' } },
  { path: '/:pathMatch(.*)*', redirect: '/' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.afterEach((to) => {
  document.title = to.meta?.title ? `${to.meta.title} · 青囊生活管家` : '青囊生活管家 · SPUM 引擎'
})

export default router
