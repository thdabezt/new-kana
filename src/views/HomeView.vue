<template>
  <div class="flex-grow flex flex-col">
    <div class="fixed top-0 left-0 right-0 p-4 sm:p-6">
      <AppHeader /> 
    </div>
    <KanaDisplay v-if="word" class="flex-grow" :word="word" :is-match="isMatch" :word-type="store.words" />
    <div v-else class="flex-grow flex items-center justify-center text-gray-500">
      Loading dictionary...
    </div>
    <div class="fixed bottom-0 left-0 right-0 p-4 sm:p-6">
      <KanaInput
        v-if="word"
        :is-match="isMatch"
        :show-tip="store.count === 0 && isMatch"
        v-model:value="input"
        @submit="onSubmit"
        @next="handleNext"
      />
    </div>
    
    <Teleport to="body">
      <OverlayKana v-if="store.modal === 'kana'" />
      <OverlaySettings v-else-if="store.modal === 'settings'" />
    </Teleport>
  </div>
</template>

<script lang="ts" setup>
import { computed, ref, watch } from 'vue';
import type { KanaEntry, KanaEntryWithRoumaji } from '@/types';
import { katakanaMap } from '@/util/katakana-map';
import { hiraganaMap } from '@/util/hiragana-map';
import { mapKana } from '@/util/kana';
import { useStore } from '@/stores/base';

const store = useStore();

const randomInt = (min: number, max: number) => Math.floor(Math.random() * (max - min + 1)) + min;   

const importContext = import.meta.glob('@/assets/data/*.json', { eager: true });

interface ImportContext {
  [key: string]: { default: KanaEntry[] };
}

const dictionaries: Record<string, KanaEntry[]> = {};
for (const path in importContext) {
  if (path.includes('/old/')) continue;
  const fileName = path.match(/\/([^/]+)\.json$/)?.[1];
  if (fileName) {
    dictionaries[fileName] = (importContext as ImportContext)[path].default; 
  }
}

const dictionary = computed<KanaEntry[]>(() => {
  const mode = store.words;

  if (mode === 'hiragana' && dictionaries.hiragana) {
    return dictionaries.hiragana;
  }
  if (mode === 'katakana' && dictionaries.katakana) {
    return dictionaries.katakana;
  }
  if (mode === 'custom') {
    const validFiles = store.selectedFiles.filter(file => dictionaries[file.replace('.json', '')]);
    
    if (validFiles.length === 0) {
        console.warn("Custom dictionary files not found, defaulting to hiragana.");
        store.words = 'hiragana';
        return dictionaries.hiragana || [];
    }
    
    const customDict = validFiles.map(file => dictionaries[file.replace('.json', '')]).flat();
    return customDict.length > 0 ? customDict : (dictionaries.hiragana || []);
  }

  // Fallback for any invalid state from previous sessions
  console.warn(`Dictionary for "${mode}" not found, defaulting to hiragana.`);
  store.words = 'hiragana';
  return dictionaries.hiragana || [];
});

const allMaps = [...hiraganaMap, ...katakanaMap];

const input = ref('');
const index = ref(0);

const word = computed<KanaEntryWithRoumaji | null>(() => {
  if (!dictionary.value || dictionary.value.length === 0) {
    return null;
  }
  const entry = dictionary.value[index.value];
  if (!entry) return null;

  const roumaji = entry.kana.map(mapKana(allMaps));
  return {
    ...entry,
    roumaji
  };
});

const isMatch = computed(() => {
  if (!word.value) return false;
  const match = word.value.roumaji.join('');
  return input.value.toLowerCase().replace(/ /g, '') === match;
});

const onSubmit = () => {
  if (input.value.trim() === '') {
    store.skippedCount += 1; 
    handleNext(); 
  } else if (isMatch.value) {
    store.count += 1;
    handleNext(); 
  }
};

const handleNext = () => {
  if (dictionary.value.length > 0) {
    index.value = randomInt(0, dictionary.value.length - 1); 
  }
};

watch(
  () => index.value,
  () => (input.value = '')
);

watch(dictionary, (dict) => {
  if (dict && dict.length > 0) {
    index.value = randomInt(0, dict.length - 1);
  }
}, { immediate: true });
</script>

