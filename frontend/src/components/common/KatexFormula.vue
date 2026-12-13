<script setup lang="ts">
import { computed } from 'vue';
import katex from 'katex';

const props = withDefaults(
  defineProps<{
    latex: string;
    displayMode?: boolean;
  }>(),
  {
    displayMode: false,
  },
);

const renderedHtml = computed(() => {
  try {
    return katex.renderToString(props.latex, {
      throwOnError: false,
      displayMode: props.displayMode,
    });
  } catch {
    return props.latex;
  }
});
</script>

<template>
  <span class="katex-wrapper" v-html="renderedHtml" />
</template>
