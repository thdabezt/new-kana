<template>
  <div
    class="flex flex-col items-center justify-center px-12 leading-none transition-colors"
    :class="{ 'text-green-500 dark:text-green-300': isMatch }"
  >
    <Transition name="tr-display" mode="out-in">
      <div class="text-center" :key="word.translation">
        <div
          v-if="showKanji"
          class="py-4 lg:py-12 text-base sm:text-2xl lg:text-4xl"
          :class="{ 'text-4xl sm:text-6xl lg:text-8xl': !showKana }"
        >
          {{ word.kanji || '&nbsp;' }}
        </div>
        <div
          v-if="showKana"
          class="text-4xl sm:text-6xl lg:text-8xl xl:text-kana hover:text-gray-500"
        >
          <KanaPart
            v-for="part in parts"
            :key="part.key"
            :kana="part.kana"
            :roumaji="part.roumaji"
          />
        </div>
        <div class="py-4 lg:py-12 text-base sm:text-lg lg:text-2xl">
          <Transition name="tr-answer" mode="out-in">
            <div v-if="shouldShowTranslation">{{ translationText }}</div>
            <div v-else>&nbsp;</div>
          </Transition>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script lang="ts" setup>
import { useStore } from '@/stores/base';
import type { KanaEntryWithRoumaji } from '@/types';
import { computed } from 'vue';

const store = useStore();

const props = defineProps<{
  word: KanaEntryWithRoumaji;
  isMatch: boolean;
  wordType: string;
}>();

const translationText = computed(() => props.word.translation);

const shouldShowTranslation = computed(() => {
  if (store.displayMode === 'custom') {
    return store.showCustomTranslation;
  }
  return props.isMatch;
});


const showKanji = computed(() => {
  if (store.displayMode === 'full') return true;
  if (store.displayMode === 'compact') return true;
  if (store.displayMode === 'custom') return store.showCustomKanji;
  return true;
});

const showKana = computed(() => {
  if (store.displayMode === 'full') return true;
  if (store.displayMode === 'compact') return false;
  if (store.displayMode === 'custom') return store.showCustomKana;
  return true;
});

const parts = computed(() => {
  return props.word.kana.map((kana, i) => {
    const roumaji = props.word.roumaji[i];
    return {
      key: `${i}-${kana}-${roumaji}`,
      kana,
      roumaji
    };
  });
});
</script>

