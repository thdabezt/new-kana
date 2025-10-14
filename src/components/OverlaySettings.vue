<template>
  <BaseOverlay v-slot="{ dismiss }" @dismiss="handleDismiss"> 
    <div class="max-w-md w-full rounded-lg p-6 shadow-xl bg-white border border-gray-200 dark:bg-gray-900 dark:border-gray-800">
      <div class="w-full flex justify-start items-center gap-2">
        <div>Settings</div>
        <button class="ml-auto btn-round text-gray-500 focus:bg-gray-300 hover:bg-gray-300 dark:focus:bg-gray-800 dark:hover:bg-gray-800" type="button" @click.prevent="dismiss">
          <IconX class="w-6 h-6" />
        </button>
      </div>

      <div class="w-full flex justify-start items-center gap-2 my-4">
        <div class="text-sm text-gray-500">Practice:</div>
        <BaseTabs class="text-sm" :options="[
          { title: 'Hiragana', value: 'hiragana' },
          { title: 'Katakana', value: 'katakana' },
          { title: 'Custom', value: 'custom' }
        ]" v-model="store.words" />
      </div>

      <div v-if="store.words === 'custom'" class="mt-4">
        <div class="custom-scrollbar max-h-40 overflow-y-auto"> 
          <ul v-if="displayableJsonFiles.length > 0">
            <li v-for="file in displayableJsonFiles" :key="file">
              <input 
                type="checkbox" 
                :id="file" 
                :value="file" 
                v-model="selectedFiles"
              >
              <label :for="file">{{ file }}</label>
            </li>
          </ul>
           <div v-else class="text-sm text-gray-500 text-center py-4">
            No custom dictionaries found.
          </div>
        </div>
      </div>

      <div class="w-full flex-col justify-start items-start gap-2 my-4 border-t border-gray-200 dark:border-gray-700 pt-4">
        <div class="text-sm text-gray-500 mb-2">📝 Custom Display Settings:</div>
        <div class="flex items-center gap-4">
            <label class="flex items-center gap-2 cursor-pointer">
              <input type="checkbox" v-model="store.showCustomKana" class="rounded text-lime-500 focus:ring-lime-500">
              <span>Kana</span>
            </label>
            <label class="flex items-center gap-2 cursor-pointer">
              <input type="checkbox" v-model="store.showCustomTranslation" class="rounded text-lime-500 focus:ring-lime-500">
              <span>Translation</span>
            </label>
            <label class="flex items-center gap-2 cursor-pointer">
              <input type="checkbox" v-model="store.showCustomKanji" class="rounded text-lime-500 focus:ring-lime-500">
              <span>Kanji</span>
            </label>
        </div>
        <p class="text-xs mt-2 text-gray-400">
            These settings apply when you select the 📝 mode in the header.
        </p>
      </div>

      <p class="text-xs mt-2 text-gray-500">
        Built by
        <a class="text-lime-500" href="https://rupertdunk.com" target="_blank"> rdunk</a>.
      </p>
    </div>
  </BaseOverlay>
</template>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 6px; 
}

.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent; 
}

.custom-scrollbar::-webkit-scrollbar-thumb {
  background-color: #d6d3d1; 
  border-radius: 10px; 
}
.dark .custom-scrollbar::-webkit-scrollbar-thumb {
    background-color: #4b5563;
}
</style>

<script lang="ts" setup>
import { useStore } from '@/stores/base';
import { ref, computed, watch } from 'vue'; 

const store = useStore();
const selectedFiles = ref<string[]>(store.selectedFiles);

const handleDismiss = () => {
  store.modal = null; 
};

watch(selectedFiles, (newSelectedFiles, oldSelectedFiles) => {
  const hadEmpty = oldSelectedFiles.includes('empty.json');
  const hasEmpty = newSelectedFiles.includes('empty.json');
  
  if (newSelectedFiles.filter(f => f !== 'empty.json').length === 0) {
    store.selectedFiles = ['empty.json'];
  }
  else if (hadEmpty && newSelectedFiles.length > 1) {
    store.selectedFiles = newSelectedFiles.filter(f => f !== 'empty.json');
  } 
  else {
    store.selectedFiles = newSelectedFiles;
  }
}, { deep: true });

const allJsonFiles = computed(() => {
  const staticFiles = Object.keys(import.meta.glob('@/assets/data/*.json', { eager: true }))
    .filter(path => !path.includes('/old/'))
    .map((key) => {
      const parts = key.split('/');
      return parts[parts.length - 1];
    });
  
  const tempFiles = Object.keys(store.tempDictionaries);
  
  return [...new Set([...staticFiles, ...tempFiles])];
});

const displayableJsonFiles = computed(() => {
  return allJsonFiles.value.filter(file => file !== 'empty.json');
});
</script>