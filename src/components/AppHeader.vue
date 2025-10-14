<template>
  <div class="w-full flex justify-center items-center gap-2">
    <router-link to="/json-generator" class="btn-nav">
      <IconPencil class="w-5 h-5" />
    </router-link>
    <UseDark v-slot="{ isDark, toggleDark }">
      <button class="btn-nav" type="button" @click.prevent="toggleDark()">
        <Transition name="tr-sunset" mode="out-in">
          <IconDark v-if="isDark" class="w-5 h-5" />
          <IconLight v-else class="w-5 h-5" />
        </Transition>
      </button>
    </UseDark>
    <button class="btn-nav" type="button" @click.prevent="store.modal = 'kana'">
      <IconGrid class="w-5 h-5" :class="{ 'animate-spin': store.modal === 'kana' }" />
    </button>
    <button class="btn-nav" type="button" @click.prevent="store.modal = 'settings'">
      <IconSettings class="w-5 h-5" :class="{ 'animate-spin': store.modal === 'settings' }" />
    </button>
    <button
      class="btn-nav rounded-full w-10 h-10 flex items-center justify-center border border-gray-300"
      type="button"
      @click.prevent="toggleKana"
    >
      {{ store.showKana ? '😇' : '💀' }}
    </button>
  </div>
</template>

<script lang="ts" setup>
import { UseDark } from '@vueuse/components';
import { useStore } from '@/stores/base';
import IconPencil from '@/components/icons/IconPencil.vue';
import { onMounted, onBeforeUnmount } from 'vue';
const store = useStore();

const toggleKana = () => {
  store.showKana = !store.showKana;
};
const handleRightShiftToggle = (event: KeyboardEvent) => {
  if (event.code === 'ShiftRight') {
    toggleKana();
  }
};

onMounted(() => {
  window.addEventListener('keydown', handleRightShiftToggle);
});

onBeforeUnmount(() => {
  window.removeEventListener('keydown', handleRightShiftToggle);
});
</script>