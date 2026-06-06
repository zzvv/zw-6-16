import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

const routes = [
  { path: '/login', component: () => import('../views/Login.vue') },
  { path: '/register', component: () => import('../views/Register.vue') },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      { path: '/dashboard', component: () => import('../views/Dashboard.vue') },
      { path: '/services', component: () => import('../views/customer/ServiceList.vue') },
      { path: '/services/:id', component: () => import('../views/customer/ServiceDetail.vue') },
      { path: '/orders', component: () => import('../views/customer/MyOrders.vue') },
      { path: '/worker/orders', component: () => import('../views/worker/MyTasks.vue') },
      { path: '/worker/schedule', component: () => import('../views/worker/Schedule.vue') },
      { path: '/admin/stats', component: () => import('../views/admin/Stats.vue') },
      { path: '/admin/users', component: () => import('../views/admin/Users.vue') },
      { path: '/admin/orders', component: () => import('../views/admin/Orders.vue') },
      { path: '/admin/categories', component: () => import('../views/admin/Categories.vue') },
      { path: '/admin/services', component: () => import('../views/admin/Services.vue') }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const store = useUserStore()
  const publicPaths = ['/login', '/register']
  if (!publicPaths.includes(to.path) && !store.token) {
    next('/login')
  } else {
    next()
  }
})

export default router
