<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue';
import { Moon, Sun } from 'lucide-vue-next';

const STORAGE_KEY = 'kinetix-color-scheme';
const isDark = ref(false);

function resolveRenderedDark(): boolean {
  const meta = document.querySelector('meta[name="color-scheme"]')?.getAttribute('content');
  if (meta === 'dark') return true;
  if (meta === 'light') return false;
  return window.matchMedia('(prefers-color-scheme: dark)').matches;
}

function syncFromMeta() {
  isDark.value = resolveRenderedDark();
}

function toggleScheme() {
  const systemDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
  const target: 'light' | 'dark' = isDark.value ? 'light' : 'dark';
  const targetIsSystem = (target === 'dark') === systemDark;

  try {
    if (targetIsSystem) {
      localStorage.removeItem(STORAGE_KEY);
    } else {
      localStorage.setItem(STORAGE_KEY, target);
    }
  } catch {
    // Ignore storage restriction
  }

  const meta = document.querySelector('meta[name="color-scheme"]');
  if (meta) {
    meta.setAttribute('content', targetIsSystem ? 'light dark' : target);
  }
  syncFromMeta();
}

function handleStorage(e: StorageEvent) {
  if (e.key !== STORAGE_KEY) return;
  const meta = document.querySelector('meta[name="color-scheme"]');
  if (meta) {
    meta.setAttribute('content', e.newValue === 'light' || e.newValue === 'dark' ? e.newValue : 'light dark');
  }
  syncFromMeta();
}

let mediaQuery: MediaQueryList | null = null;

onMounted(() => {
  syncFromMeta();
  window.addEventListener('storage', handleStorage);
  mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
  mediaQuery.addEventListener('change', syncFromMeta);
});

onUnmounted(() => {
  window.removeEventListener('storage', handleStorage);
  mediaQuery?.removeEventListener('change', syncFromMeta);
});
</script>

<template>
  <button
    type="button"
    class="inline-flex items-center justify-center w-9 h-9 rounded-md border border-surface-border bg-surface-card text-surface-muted hover:text-surface-text transition-colors"
    :aria-label="isDark ? 'Переключить на светлую тему' : 'Переключить на тёмную тему'"
    :title="isDark ? 'Светлая тема' : 'Тёмная тема'"
    @click="toggleScheme"
  >
    <Sun v-if="isDark" class="w-4 h-4" />
    <Moon v-else class="w-4 h-4" />
  </button>
</template>
