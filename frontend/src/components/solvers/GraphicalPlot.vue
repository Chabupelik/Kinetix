<script setup lang="ts">
import { computed } from 'vue';
import type { GraphicalPlotData } from '@/types/solver';

const props = defineProps<{
  plot: GraphicalPlotData;
}>();

const width = 560;
const height = 420;
const pad = 44;

const innerW = width - pad * 2;
const innerH = height - pad * 2;

const spanX = computed(() => Math.max(props.plot.x_max - props.plot.x_min, 1));
const spanY = computed(() => Math.max(props.plot.y_max - props.plot.y_min, 1));

function toSvgX(x: number): number {
  return pad + ((x - props.plot.x_min) / spanX.value) * innerW;
}

function toSvgY(y: number): number {
  return height - pad - ((y - props.plot.y_min) / spanY.value) * innerH;
}

function computeTicks(minVal: number, maxVal: number): number[] {
  const span = maxVal - minVal;
  const rawStep = span / 6;
  const mag = Math.pow(10, Math.floor(Math.log10(rawStep)));
  const norm = rawStep / mag;
  const step = norm <= 1 ? mag : norm <= 2 ? 2 * mag : norm <= 5 ? 5 * mag : 10 * mag;
  const ticks: number[] = [];
  const start = Math.ceil(minVal / step) * step;
  for (let v = start; v <= maxVal + 1e-9; v += step) {
    ticks.push(Number(v.toFixed(4)));
  }
  return ticks;
}

const xTicks = computed(() => computeTicks(props.plot.x_min, props.plot.x_max));
const yTicks = computed(() => computeTicks(props.plot.y_min, props.plot.y_max));

const polygonPoints = computed(() =>
  props.plot.feasible_polygon.map(([x, y]) => `${toSvgX(x)},${toSvgY(y)}`).join(' '),
);

const linePalette = ['#2563eb', '#059669', '#d97706', '#7c3aed', '#db2777', '#0891b2'];

const gradientEnd = computed(() => {
  const [gx, gy] = props.plot.gradient_vector;
  const len = Math.hypot(gx, gy);
  if (len < 1e-9) return null;
  const ux = gx / len;
  const uy = gy / len;
  let maxScale = Math.min(spanX.value, spanY.value) * 0.22;
  if (ux > 1e-9) maxScale = Math.min(maxScale, (props.plot.x_max * 0.85) / ux);
  if (ux < -1e-9) maxScale = Math.min(maxScale, (props.plot.x_min * 0.85) / ux);
  if (uy > 1e-9) maxScale = Math.min(maxScale, (props.plot.y_max * 0.85) / uy);
  if (uy < -1e-9) maxScale = Math.min(maxScale, (props.plot.y_min * 0.85) / uy);
  if (maxScale <= 0) return null;
  return {
    x: ux * maxScale,
    y: uy * maxScale,
  };
});
</script>

<template>
  <div class="rounded-lg border border-surface-border bg-surface-card p-4">
    <div class="flex items-center justify-between mb-3">
      <h4 class="text-sm font-semibold">Геометрическая интерпретация (ОДР и линия уровня)</h4>
      <span class="text-xs text-surface-muted font-mono">
        c = ({{ plot.gradient_vector[0] }}, {{ plot.gradient_vector[1] }})
      </span>
    </div>

    <svg
      :viewBox="`0 0 ${width} ${height}`"
      class="w-full h-auto max-h-[440px] select-none"
      role="img"
      aria-label="График области допустимых решений задачи линейного программирования"
    >
      <defs>
        <marker
          id="grad-arrow"
          viewBox="0 0 10 10"
          refX="8"
          refY="5"
          markerWidth="6"
          markerHeight="6"
          orient="auto-start-reverse"
        >
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#dc2626" />
        </marker>
      </defs>

      <!-- Gridlines -->
      <g stroke="var(--border-color)" stroke-width="1" opacity="0.65">
        <line
          v-for="tx in xTicks"
          :key="`gx-${tx}`"
          :x1="toSvgX(tx)"
          :y1="pad"
          :x2="toSvgX(tx)"
          :y2="height - pad"
        />
        <line
          v-for="ty in yTicks"
          :key="`gy-${ty}`"
          :x1="pad"
          :y1="toSvgY(ty)"
          :x2="width - pad"
          :y2="toSvgY(ty)"
        />
      </g>

      <!-- Axes -->
      <g stroke="var(--text-secondary)" stroke-width="1.5">
        <line
          v-if="plot.y_min <= 0 && plot.y_max >= 0"
          :x1="pad"
          :y1="toSvgY(0)"
          :x2="width - pad"
          :y2="toSvgY(0)"
        />
        <line
          v-if="plot.x_min <= 0 && plot.x_max >= 0"
          :x1="toSvgX(0)"
          :y1="pad"
          :x2="toSvgX(0)"
          :y2="height - pad"
        />
      </g>

      <!-- Feasible region polygon -->
      <polygon
        v-if="plot.feasible_polygon.length >= 3"
        :points="polygonPoints"
        fill="#2563eb"
        fill-opacity="0.14"
        stroke="#2563eb"
        stroke-width="1.5"
      />

      <!-- Constraint boundary lines -->
      <g v-for="(line, idx) in plot.lines" :key="line.index">
        <line
          v-if="line.segment"
          :x1="toSvgX(line.segment[0][0])"
          :y1="toSvgY(line.segment[0][1])"
          :x2="toSvgX(line.segment[1][0])"
          :y2="toSvgY(line.segment[1][1])"
          :stroke="linePalette[idx % linePalette.length]"
          stroke-width="1.75"
        />
      </g>

      <!-- Optimal edge highlight -->
      <line
        v-if="plot.optimal_edge"
        :x1="toSvgX(plot.optimal_edge[0][0])"
        :y1="toSvgY(plot.optimal_edge[0][1])"
        :x2="toSvgX(plot.optimal_edge[1][0])"
        :y2="toSvgY(plot.optimal_edge[1][1])"
        stroke="#059669"
        stroke-width="3.5"
      />

      <!-- Optimal level line -->
      <line
        v-if="plot.optimal_level_line"
        :x1="toSvgX(plot.optimal_level_line[0][0])"
        :y1="toSvgY(plot.optimal_level_line[0][1])"
        :x2="toSvgX(plot.optimal_level_line[1][0])"
        :y2="toSvgY(plot.optimal_level_line[1][1])"
        stroke="#dc2626"
        stroke-width="1.5"
        stroke-dasharray="5 4"
      />

      <!-- Gradient vector from origin -->
      <line
        v-if="gradientEnd"
        :x1="toSvgX(0)"
        :y1="toSvgY(0)"
        :x2="toSvgX(gradientEnd.x)"
        :y2="toSvgY(gradientEnd.y)"
        stroke="#dc2626"
        stroke-width="2"
        marker-end="url(#grad-arrow)"
      />

      <!-- Vertices -->
      <g v-for="v in plot.vertices" :key="v.label">
        <circle
          v-if="v.is_optimal"
          :cx="toSvgX(v.x1.value)"
          :cy="toSvgY(v.x2.value)"
          r="7"
          fill="none"
          stroke="#dc2626"
          stroke-width="1.75"
        />
        <circle
          :cx="toSvgX(v.x1.value)"
          :cy="toSvgY(v.x2.value)"
          r="3.75"
          :fill="v.is_optimal ? '#dc2626' : '#2563eb'"
        />
        <text
          :x="toSvgX(v.x1.value) + 7"
          :y="toSvgY(v.x2.value) - 7"
          font-size="11"
          font-weight="600"
          fill="var(--text-primary)"
        >
          {{ v.label }}({{ v.x1.exact }}; {{ v.x2.exact }})
        </text>
      </g>

      <!-- Tick labels -->
      <g font-size="10" fill="var(--text-secondary)" class="font-mono">
        <text
          v-for="tx in xTicks"
          :key="`tx-${tx}`"
          :x="toSvgX(tx)"
          :y="height - pad + 16"
          text-anchor="middle"
        >
          {{ tx }}
        </text>
        <text
          v-for="ty in yTicks"
          :key="`ty-${ty}`"
          :x="pad - 8"
          :y="toSvgY(ty) + 3"
          text-anchor="end"
        >
          {{ ty }}
        </text>
        <text :x="width - pad + 10" :y="toSvgY(0) + 4" font-weight="600">x₁</text>
        <text :x="toSvgX(0) - 6" :y="pad - 10" font-weight="600">x₂</text>
      </g>
    </svg>

    <!-- Legend -->
    <div class="mt-3 flex flex-wrap gap-3 text-xs text-surface-muted border-t border-surface-border pt-3">
      <span
        v-for="(line, idx) in plot.lines"
        :key="line.index"
        class="inline-flex items-center gap-1.5"
      >
        <span
          class="inline-block w-3 h-0.5"
          :style="{ backgroundColor: linePalette[idx % linePalette.length] }"
        />
        <span>{{ line.label }}: пересечения {{ line.intercepts_text }}</span>
      </span>
      <span class="inline-flex items-center gap-1.5">
        <span class="inline-block w-3 h-0.5 border-t-2 border-dashed border-red-600" />
        <span>Линия уровня F* и градиент</span>
      </span>
    </div>
  </div>
</template>
