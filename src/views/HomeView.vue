<template>
  <div class="flex-grow flex flex-col">
    <div class="fixed top-0 left-0 right-0 p-4 sm:p-6">
      <AppHeader /> 
    </div>
    <KanaDisplay v-if="word" class="flex-grow" :word="word" :is-match="isMatch" :word-type="store.words" />
    <div v-else class="flex-grow flex items-center justify-center text-center text-gray-500">
      <div v-if="!isStoreReady">Loading settings...</div>
      <div v-else>
        <p class="font-semibold">No words to practice.</p>
        <p class="text-sm mt-1">Please select a dictionary in Settings.</p>
      </div>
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
import { computed, ref, watch, onMounted } from 'vue';
import type { KanaEntry, KanaEntryWithRoumaji } from '@/types';
import { katakanaMap } from '@/util/katakana-map';
import { hiraganaMap } from '@/util/hiragana-map';
import { mapKana } from '@/util/kana';
import { useStore } from '@/stores/base';

const store = useStore();
const isStoreReady = ref(false);

onMounted(() => {
  store.$hydrate().then(() => {
    isStoreReady.value = true;
  });
});

const randomInt = (min: number, max: number) => Math.floor(Math.random() * (max - min + 1)) + min;   

const dictionaries = computed(() => {
  const allDicts: Record<string, KanaEntry[]> = {};
  
  // Process static dictionaries, keyed by filename without extension
  const importContext = import.meta.glob('@/assets/data/*.json', { eager: true });
  interface ImportContext {
    [key: string]: { default: KanaEntry[] };
  }
  for (const path in importContext) {
    if (path.includes('/old/')) continue;
    const fileName = path.match(/\/([^/]+)\.json$/)?.[1];
    if (fileName) {
      allDicts[fileName] = (importContext as ImportContext)[path].default; 
    }
  }

  // Process temporary dictionaries, also keying them by filename without extension
  for (const fullFileName in store.tempDictionaries) {
      const fileNameWithoutExt = fullFileName.replace('.json', '');
      allDicts[fileNameWithoutExt] = store.tempDictionaries[fullFileName];
  }

  return allDicts;
});


const dictionary = computed<KanaEntry[]>(() => {
  if (!isStoreReady.value) return [];

  const mode = store.words;
  const availableDicts = dictionaries.value;

  if (mode === 'hiragana') {
    return availableDicts.hiragana || [];
  }
  if (mode === 'katakana') {
    return availableDicts.katakana || [];
  }
  if (mode === 'custom') {
    // This logic now works because all keys in availableDicts are extension-less
    const validFiles = store.selectedFiles.filter(file => availableDicts[file.replace('.json', '')]);
    if (validFiles.length === 0) {
      return []; 
    }
    const customDict = validFiles.map(file => availableDicts[file.replace('.json', '')]).flat();
    return customDict;
  }
  
  return [];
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