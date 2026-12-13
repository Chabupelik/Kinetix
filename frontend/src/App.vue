<script setup lang="ts">
import { Calculator } from 'lucide-vue-next';
import { useSolverStore } from '@/stores/solver';
import ThemeToggle from '@/components/common/ThemeToggle.vue';
import TransportationPanel from '@/components/solvers/TransportationPanel.vue';
import SimplexPanel from '@/components/solvers/SimplexPanel.vue';
import GraphicalPanel from '@/components/solvers/GraphicalPanel.vue';
import QueueingPanel from '@/components/solvers/QueueingPanel.vue';
import type { MethodKey } from '@/types/solver';

const store = useSolverStore();

const methods: { key: MethodKey; label: string }[] = [
  { key: 'transportation', label: 'Метод потенциалов' },
  { key: 'simplex', label: 'Симплекс-метод' },
  { key: 'graphical', label: 'Графический метод' },
  { key: 'queueing', label: 'СМО' },
];
</script>

<template>
  <div class="min-h-screen flex flex-col bg-surface-canvas text-surface-text">
    <!-- Header -->
    <header class="sticky top-0 z-20 border-b border-surface-border bg-surface-card">
      <div class="max-w-6xl mx-auto px-4 sm:px-6">
        <div class="flex flex-wrap items-center justify-between gap-3 py-3">
          <!-- Brand -->
          <div class="flex items-center gap-2.5">
            <div class="w-8 h-8 rounded-md border border-surface-border bg-surface-subtle flex items-center justify-center">
              <Calculator class="w-4 h-4 text-surface-accent" />
            </div>
            <div>
              <h1 class="text-sm font-semibold tracking-tight leading-none">Kinetix</h1>
              <p class="text-[11px] text-surface-muted mt-0.5">Методы оптимальных решений и СМО</p>
            </div>
          </div>

          <!-- Mode switcher + Theme toggle -->
          <div class="flex items-center gap-2.5">
            <div
              class="inline-flex rounded-md border border-surface-border bg-surface-subtle p-0.5 text-xs"
              role="group"
              aria-label="Режим работы"
            >
              <button
                type="button"
                class="px-3 py-1.5 rounded font-medium transition-colors"
                :class="
                  store.mode === 'preset'
                    ? 'bg-surface-card text-surface-text border border-surface-border'
                    : 'text-surface-muted hover:text-surface-text border border-transparent'
                "
                @click="store.mode = 'preset'"
              >
                Вариант из методички
              </button>
              <button
                type="button"
                class="px-3 py-1.5 rounded font-medium transition-colors"
                :class="
                  store.mode === 'custom'
                    ? 'bg-surface-card text-surface-text border border-surface-border'
                    : 'text-surface-muted hover:text-surface-text border border-transparent'
                "
                @click="store.mode = 'custom'"
              >
                Свой ввод
              </button>
            </div>

            <ThemeToggle />
          </div>
        </div>

        <!-- Method Navigation -->
        <nav aria-label="Методы решения" class="flex gap-1 overflow-x-auto -mb-px">
          <button
            v-for="m in methods"
            :key="m.key"
            type="button"
            class="nav-tab px-3.5 py-2.5 text-sm font-medium whitespace-nowrap transition-colors"
            :class="
              store.activeMethod === m.key
                ? 'text-surface-accent bg-surface-subtle/60 rounded-t-md'
                : 'text-surface-muted hover:text-surface-text'
            "
            :aria-current="store.activeMethod === m.key ? 'page' : undefined"
            @click="store.activeMethod = m.key"
          >
            {{ m.label }}
          </button>
        </nav>
      </div>
    </header>

    <!-- Main workspace -->
    <main class="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 py-6 space-y-4">
      <div
        v-if="store.errorMessage"
        role="alert"
        class="rounded-md border border-surface-border px-4 py-3 text-sm"
        :style="{ backgroundColor: 'var(--danger-bg)', color: 'var(--danger-text)' }"
      >
        {{ store.errorMessage }}
      </div>

      <TransportationPanel v-if="store.activeMethod === 'transportation'" />
      <SimplexPanel v-else-if="store.activeMethod === 'simplex'" />
      <GraphicalPanel v-else-if="store.activeMethod === 'graphical'" />
      <QueueingPanel v-else-if="store.activeMethod === 'queueing'" />
    </main>
  </div>
</template>
