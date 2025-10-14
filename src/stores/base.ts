import { ref , watch } from 'vue';
import { defineStore } from 'pinia';
import type { KanaEntry } from '@/types';

export const useStore = defineStore('base', () => {
  const count = ref(0);
  const skippedCount = ref(0);
  
  const words = ref<'hiragana' | 'katakana' | 'custom'>('hiragana');
  const modal = ref<'kana' | 'settings'| null>(null);
  const table = ref<'hiragana' | 'katakana'>('hiragana');
  const displayMode = ref<'full' | 'compact' | 'custom'>('full');
  const showCustomKana = ref(true);
  const showCustomTranslation = ref(true);
  const showCustomKanji = ref(true);
  
  const selectedFiles = ref<string[]>(['empty.json']);
  const tempDictionaries = ref<Record<string, KanaEntry[]>>({});

  // This action handles loading the state from localStorage.
  const $hydrate = async () => {
    if (typeof localStorage !== 'undefined') {
      const savedWords = localStorage.getItem('words');
      if (savedWords === 'hiragana' || savedWords === 'katakana' || savedWords === 'custom') {
        words.value = savedWords;
      }

      const savedFiles = localStorage.getItem('selectedFiles');
      if (savedFiles) {
        try {
          const parsed = JSON.parse(savedFiles);
          if (Array.isArray(parsed) && parsed.length > 0) {
            selectedFiles.value = parsed;
          }
        } catch (e) {
          console.error("Failed to parse selectedFiles from localStorage", e);
          selectedFiles.value = ['empty.json'];
        }
      }
    }
  };


  watch(words, (newValue) => {
    if (typeof localStorage !== 'undefined') {
      localStorage.setItem('words', newValue);
    }
  });

  watch(selectedFiles, (newValue) => {
    if (typeof localStorage !== 'undefined') {
      localStorage.setItem('selectedFiles', JSON.stringify(newValue));
    }
  }, { deep: true });

  const addTempDictionary = (filename: string, data: KanaEntry[]) => {
    tempDictionaries.value[filename] = data;
  };


  return {
    count,
    skippedCount,
    modal,
    table,
    words,
    selectedFiles, 
    displayMode,
    showCustomKana,
    showCustomTranslation,
    showCustomKanji,
    tempDictionaries,
    addTempDictionary,
    $hydrate
  };
});