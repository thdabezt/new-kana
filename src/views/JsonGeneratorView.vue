<template>
  <div class="flex-grow flex flex-col p-4 sm:p-6">
    <div class="w-full flex justify-center items-center gap-2 mb-4">
      <router-link to="/" class="btn-nav">
        <IconHome class="w-5 h-5" />
      </router-link>
    </div>
    <div class="max-w-xl mx-auto w-full">
      <h1 class="text-2xl font-bold mb-4 text-center">JSON Generator</h1>
      <div class="space-y-4 p-4 border rounded-md bg-gray-50 dark:bg-gray-800">
        <div>
          <label for="kana" class="block text-sm font-medium">Kana</label>
          <input id="kana" v-model="currentKana" type="text" class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-300 focus:ring focus:ring-indigo-200 focus:ring-opacity-50 bg-white dark:bg-gray-700 text-black dark:text-white">
        </div>
        <div>
          <label for="translation" class="block text-sm font-medium">Translation</label>
          <input id="translation" v-model="currentTranslation" type="text" class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-300 focus:ring focus:ring-indigo-200 focus:ring-opacity-50 bg-white dark:bg-gray-700 text-black dark:text-white">
        </div>
        <div>
          <label for="kanji" class="block text-sm font-medium">Kanji (optional)</label>
          <input id="kanji" v-model="currentKanji" type="text" class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-300 focus:ring focus:ring-indigo-200 focus:ring-opacity-50 bg-white dark:bg-gray-700 text-black dark:text-white">
        </div>
        <div class="flex gap-2">
          <button class="w-full text-white bg-blue-600 hover:bg-blue-700 focus:ring-4 focus:ring-blue-300 font-medium rounded-lg text-sm px-5 py-2.5 text-center dark:bg-blue-500 dark:hover:bg-blue-600 dark:focus:ring-blue-800" @click="addKana">Add Kana</button>
        </div>
      </div>

       <!-- Display Entries -->
      <div class="mt-6">
        <h2 class="text-xl font-semibold mb-2">Entries ({{ kanaList.length }})</h2>
        <div v-if="kanaList.length === 0" class="text-gray-500 dark:text-gray-400 p-4 border rounded-md bg-gray-50 dark:bg-gray-800">No entries added yet.</div>
        <div v-else class="max-h-64 overflow-y-auto space-y-2 pr-2 custom-scrollbar">
            <div v-for="(entry, index) in kanaList" :key="index" class="relative p-4 pl-8 border rounded-md bg-gray-50 dark:bg-gray-800">
              <button @click="removeKana(index)" class="absolute top-2 left-2 text-gray-400 hover:text-red-500 focus:outline-none">
                <IconX class="w-5 h-5" />
              </button>
              <div>
                <p><span class="font-semibold">Kana:</span> {{ entry.kana.join(', ') }}</p>
                <p><span class="font-semibold">Translation:</span> {{ entry.translation }}</p>
                <p v-if="entry.kanji"><span class="font-semibold">Kanji:</span> {{ entry.kanji }}</p>
              </div>
            </div>
        </div>
      </div>


      <div class="mt-6">
        <div class="flex justify-between items-center">
            <h2 class="text-xl font-semibold">JSON Preview</h2>
            <button class="text-sm font-medium text-blue-600 hover:text-blue-800 dark:text-blue-400 dark:hover:text-blue-300" @click="showJsonPreview = !showJsonPreview">
                {{ showJsonPreview ? 'Hide' : 'View' }} JSON
            </button>
        </div>
        <pre v-if="showJsonPreview" class="bg-gray-100 dark:bg-gray-900 p-4 rounded-md mt-2 overflow-auto max-h-60 text-sm">{{ jsonPreview }}</pre>
      </div>
      <div class="mt-4">
        <button class="w-full text-white bg-green-600 hover:bg-green-700 focus:ring-4 focus:ring-green-300 font-medium rounded-lg text-sm px-5 py-2.5 text-center dark:bg-green-500 dark:hover:bg-green-600 dark:focus:ring-green-800" @click="generateJson">Generate and Download JSON</button>
      </div>
    </div>
  </div>
</template>

<script lang="ts" setup>
import { ref, computed } from 'vue';
import IconHome from '@/components/icons/IconHome.vue';
import IconX from '@/components/icons/IconX.vue';

interface KanaEntry {
  kana: string[];
  translation: string;
  kanji?: string;
}

const kanaList = ref<KanaEntry[]>([]);
const currentKana = ref('');
const currentTranslation = ref('');
const currentKanji = ref('');
const showJsonPreview = ref(true);

const tokenizeKana = (text: string): string[] => {
  const smallKana = "ゃゅょぁぃぅぇぉァィゥェォャュョ";
  const sokuon = "っッ";
  const choonpu = "ー";
  const tokens: string[] = [];
  let i = 0;

  while (i < text.length) {
    let currentMora = text[i];
    let consumed = 1;

    // Check for sokuon (groups with the next mora)
    if (sokuon.includes(currentMora)) {
        // Look ahead for digraph (e.g., in っしゃ)
        if (i + 2 < text.length && smallKana.includes(text[i + 2])) {
            currentMora += text.substring(i + 1, i + 3);
            consumed = 3;
        } 
        // Look ahead for single kana
        else if (i + 1 < text.length) {
            currentMora += text[i + 1];
            consumed = 2;
        }
    } 
    // Check for digraph (youon)
    else if (i + 1 < text.length && smallKana.includes(text[i + 1])) {
        currentMora += text[i + 1];
        consumed = 2;
    }

    // After identifying the base mora, check if it's followed by a long vowel mark
    if (i + consumed < text.length && choonpu.includes(text[i + consumed])) {
         currentMora += text[i + consumed];
         consumed += 1;
    }

    tokens.push(currentMora);
    i += consumed;
  }
  return tokens;
};

const addKana = () => {
  if (currentKana.value && currentTranslation.value) {
    const newEntry: KanaEntry = {
      kana: tokenizeKana(currentKana.value),
      translation: currentTranslation.value,
    };
    if (currentKanji.value) {
      newEntry.kanji = currentKanji.value;
    }
    kanaList.value.push(newEntry);
    currentKana.value = '';
    currentTranslation.value = '';
    currentKanji.value = '';
  }
};

const removeKana = (index: number) => {
  kanaList.value.splice(index, 1);
};

const jsonPreview = computed(() => {
  return JSON.stringify(kanaList.value, null, 2);
});

const generateJson = () => {
  const jsonString = JSON.stringify(kanaList.value, null, 2);
  const blob = new Blob([jsonString], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'custom-kana.json';
  a.click();
  URL.revokeObjectURL(url);
};
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 8px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background-color: #a3a3a3; /* neutral-400 */
  border-radius: 10px;
  border: 2px solid transparent;
  background-clip: content-box;
}
.dark .custom-scrollbar::-webkit-scrollbar-thumb {
  background-color: #525252; /* neutral-600 */
}
</style>

