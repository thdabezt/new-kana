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
          <label for="kanji" class="block text-sm font-medium">Kanji (optional)</label>
          <input id="kanji" v-model="currentKanji" @blur="autoTranslate" type="text" class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-300 focus:ring focus:ring-indigo-200 focus:ring-opacity-50 bg-white dark:bg-gray-700 text-black dark:text-white">
        </div>
        <div>
          <label for="kana" class="block text-sm font-medium">Kana</label>
          <input id="kana" v-model="currentKana" type="text" class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-300 focus:ring focus:ring-indigo-200 focus:ring-opacity-50 bg-white dark:bg-gray-700 text-black dark:text-white">
        </div>
        <div>
          <label for="translation" class="block text-sm font-medium">Translation</label>
          <input id="translation" v-model="currentTranslation" type="text" class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-300 focus:ring focus:ring-indigo-200 focus:ring-opacity-50 bg-white dark:bg-gray-700 text-black dark:text-white">
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-2">
          <button class="w-full text-white bg-blue-600 hover:bg-blue-700 focus:ring-4 focus:ring-blue-300 font-medium rounded-lg text-sm px-5 py-2.5 text-center dark:bg-blue-500 dark:hover:bg-blue-600 dark:focus:ring-blue-800" @click="addKana">Add Kana</button>
          <button class="w-full text-white bg-red-600 hover:bg-red-700 focus:ring-4 focus:ring-red-300 font-medium rounded-lg text-sm px-5 py-2.5 text-center dark:bg-red-500 dark:hover:bg-red-600 dark:focus:ring-red-800" @click="clearTranslation">Clear Translation</button>
          <button 
            class="w-full text-white font-medium rounded-lg text-sm px-5 py-2.5 text-center transition-colors" 
            :class="autoTranslateEnabled ? 'bg-green-600 hover:bg-green-700 focus:ring-4 focus:ring-green-300 dark:bg-green-500 dark:hover:bg-green-600 dark:focus:ring-green-800' : 'bg-gray-500 hover:bg-gray-600 focus:ring-4 focus:ring-gray-300 dark:bg-gray-600 dark:hover:bg-gray-700 dark:focus:ring-gray-800'"
            @click="toggleAutoTranslate"
          >
            Auto-Translate: {{ autoTranslateEnabled ? 'ON' : 'OFF' }}
          </button>
        </div>
      </div>
      
      <div class="mt-6">
        <h2 class="text-xl font-semibold">Current Entries</h2>
        <div v-if="kanaList.length === 0" class="text-gray-500 text-center py-4">No entries yet.</div>
        <div v-else class="mt-2 space-y-2 max-h-60 overflow-y-auto custom-scrollbar">
          <div v-for="(entry, index) in kanaList" :key="index" class="bg-gray-100 dark:bg-gray-800 p-3 rounded-md relative">
            <button @click="removeKana(index)" class="absolute top-2 left-2 text-gray-500 hover:text-red-500">
              <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
            </button>
            <div class="pl-6">
              <p v-if="entry.kanji"><strong class="font-medium">Kanji:</strong> {{ entry.kanji }}</p>
              <p><strong class="font-medium">Kana:</strong> {{ entry.kana.join(', ') }}</p>
              <p><strong class="font-medium">Translation:</strong> {{ entry.translation }}</p>
            </div>
          </div>
        </div>
      </div>

      <div class="mt-4 flex items-center gap-2">
        <button class="w-1/2 text-gray-900 bg-white border border-gray-300 focus:outline-none hover:bg-gray-100 focus:ring-4 focus:ring-gray-200 font-medium rounded-lg text-sm px-5 py-2.5 dark:bg-gray-800 dark:text-white dark:border-gray-600 dark:hover:bg-gray-700 dark:hover:border-gray-600 dark:focus:ring-gray-700" @click="toggleJsonPreview">{{ showPreview ? 'Hide' : 'View' }} JSON</button>
        <button class="w-1/2 text-white bg-blue-600 hover:bg-blue-700 focus:ring-4 focus:ring-blue-300 font-medium rounded-lg text-sm px-5 py-2.5 text-center dark:bg-blue-500 dark:hover:bg-blue-600 dark:focus:ring-blue-800" @click="generateJson">Download JSON</button>
      </div>
      
      <div v-if="showPreview" class="mt-4">
        <pre class="bg-gray-100 dark:bg-gray-800 p-4 rounded-md mt-2 overflow-auto max-h-60">{{ jsonPreview }}</pre>
      </div>

      <div class="mt-4 border-t pt-4">
          <label for="temp-json-upload" class="block text-sm font-medium">Upload Temporary JSON File</label>
          <p class="text-xs text-gray-500 mb-2">This file will be available in the 'Custom' tab in settings for this session.</p>
          <input id="temp-json-upload" type="file" @change="handleFileUpload" accept=".json" class="mt-1 block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-lime-50 file:text-lime-700 hover:file:bg-lime-100"/>
      </div>
    </div>
  </div>
</template>

<script lang="ts" setup>
import { ref, computed } from 'vue';
import IconHome from '@/components/icons/IconHome.vue';
import { useStore } from '@/stores/base';

const store = useStore();

interface KanaEntry {
  kana: string[];
  translation: string;
  kanji?: string;
}

const kanaList = ref<KanaEntry[]>([]);
const currentKana = ref('');
const currentTranslation = ref('');
const currentKanji = ref('');
const showPreview = ref(false);
const autoTranslateEnabled = ref(true);

const tokenizeKana = (text: string): string[] => {
  const smallKana = "ゃゅょぁぃぅぇぉァィゥェォャュョ";
  const sokuon = "っッ";
  const choonpu = "ー";
  const tokens: string[] = [];
  let i = 0;

  while (i < text.length) {
    let currentMora = text[i];
    let consumed = 1;

    if (sokuon.includes(currentMora)) {
        if (i + 2 < text.length && smallKana.includes(text[i + 2])) {
             currentMora += text.substring(i + 1, i + 3);
             consumed = 3;
        } 
        else if (i + 1 < text.length) {
            currentMora += text[i + 1];
            consumed = 2;
        }
    } 
    else if (i + 1 < text.length && smallKana.includes(text[i + 1])) {
        currentMora += text[i + 1];
        consumed = 2;
    }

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

const autoTranslate = async () => {
  if (!autoTranslateEnabled.value) return;

  const textToTranslate = currentKanji.value || currentKana.value;
  if (!textToTranslate) {
    return;
  }

  const apiKey = import.meta.env.VITE_GOOGLE_TRANSLATE_API_KEY;
  const apiUrl = `https://translation.googleapis.com/language/translate/v2?key=${apiKey}`;

  if (!apiKey || apiKey === 'YOUR_GOOGLE_CLOUD_API_KEY') {
    alert('API key is not set. Please add VITE_GOOGLE_TRANSLATE_API_KEY to your .env.local file.');
    currentTranslation.value = 'API key missing';
    return;
  }

  const requestBody = {
    q: textToTranslate,
    source: 'ja',
    target: 'en',
    format: 'text'
  };

  console.log('Sending translation request:', { apiUrl, requestBody });

  try {
    const response = await fetch(apiUrl, {
      method: 'POST',
      body: JSON.stringify(requestBody),
      headers: {
        'Content-Type': 'application/json'
      }
    });
    
    const responseData = await response.json();

    if (!response.ok) {
      console.error('Google Translate API responded with an error:', responseData);
      throw new Error(`Google Translate API error: ${response.statusText}`);
    }

    if (responseData.data && responseData.data.translations && responseData.data.translations.length > 0) {
      currentTranslation.value = responseData.data.translations[0].translatedText;
    } else {
      currentTranslation.value = 'Translation not found';
    }
  } catch (error) {
    console.error('Translation failed:', error);
    currentTranslation.value = 'Translation failed';
  }
};

const clearTranslation = () => {
  currentTranslation.value = '';
};

const toggleAutoTranslate = () => {
  autoTranslateEnabled.value = !autoTranslateEnabled.value;
};

const removeKana = (index: number) => {
  kanaList.value.splice(index, 1);
};

const toggleJsonPreview = () => {
  showPreview.value = !showPreview.value;
};

const jsonPreview = computed(() => {
  return JSON.stringify(kanaList.value, null, 2);
});

const generateJson = () => {
  if (kanaList.value.length === 0) {
    alert("No entries to download.");
    return;
  }
  const jsonString = JSON.stringify(kanaList.value, null, 2);
  const blob = new Blob([jsonString], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'custom-kana.json';
  a.click();
  URL.revokeObjectURL(url);
};

const handleFileUpload = (event: Event) => {
  const target = event.target as HTMLInputElement;
  if (target.files && target.files[0]) {
    const file = target.files[0];
    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        const content = e.target?.result as string;
        const data = JSON.parse(content);
        if (Array.isArray(data) && data.every(item => 'kana' in item && 'translation' in item)) {
          store.addTempDictionary(file.name, data);
          if (!store.selectedFiles.includes(file.name)) {
              store.selectedFiles.push(file.name);
          }
          store.words = 'custom';
          alert(`Successfully loaded ${file.name}! Switched to Custom practice mode.`);
        } else {
          alert('Invalid JSON format. Each entry must have "kana" and "translation" keys.');
        }
      } catch (error) {
        alert('Error parsing JSON file.');
        console.error(error);
      }
    };
    reader.readAsText(file);
    target.value = '';
  }
};
</script>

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

.btn-primary {
    @apply text-white bg-blue-600 hover:bg-blue-700 focus:ring-4 focus:ring-blue-300 font-medium rounded-lg text-sm px-5 py-2.5 text-center dark:bg-blue-500 dark:hover:bg-blue-600 dark:focus:ring-blue-800;
}

.btn-secondary {
    @apply text-gray-900 bg-white border border-gray-300 focus:outline-none hover:bg-gray-100 focus:ring-4 focus:ring-gray-200 font-medium rounded-lg text-sm px-5 py-2.5 dark:bg-gray-800 dark:text-white dark:border-gray-600 dark:hover:bg-gray-700 dark:hover:border-gray-600 dark:focus:ring-gray-700;
}
</style>