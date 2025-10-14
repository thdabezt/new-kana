import { createRouter, createWebHistory } from 'vue-router';
import HomeView from '../views/HomeView.vue';
import CatchView from '../views/CatchView.vue';
import JsonGeneratorView from '../views/JsonGeneratorView.vue';

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView
    },
    {
      path: '/json-generator',
      name: 'json-generator',
      component: JsonGeneratorView
    }
    ,
    {
      path: '/:pathMatch(.*)*',
      name: 'catch',
      component: CatchView
    }
  ]
});

export default router;