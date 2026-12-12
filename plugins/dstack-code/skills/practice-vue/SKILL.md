---
name: practice-vue
description: 'Use when writing, reviewing, or refactoring Vue 3 single-file components, composables, and Nuxt applications built with TypeScript, Vue Router, and Pinia. Not for React or Svelte components, or for server-only Node services.'
---

# Vue practice

Applies Vue `3.5` Composition API forms, Nuxt `4` conventions, and `.vue` toolchain overrides on top of the project's TypeScript setup.

## Before you write

Language tooling (package manager, test runner, validation, and non-`.vue` rules) follows the project's TypeScript setup. Read `package.json`, the lockfile, `nuxt.config.ts`, `vite.config.ts`, `tsconfig.json`, `eslint.config.js` or `eslint.config.mjs`, and `.prettierrc` first. The project's pinned version and existing tools win over every row here; never raise a pin or migrate unless asked. Do not pin a Vue `3.6` pre-release (`3.6.0-rc.19` and earlier). Running `vue-tsc` on TypeScript `7` is `unconfirmed on 2026-12-12`; keep the project's `typescript` pin.

Grounded on 2026-12-12 against `vue` `3.5.47` and `nuxt` `4.7.1`.

## Picks for new code

| Job | Pick | Replaces | Why |
|---|---|---|---|
| Type checker | `vue-tsc` `3.4` | `tsc --noEmit` | Overrides TypeScript practice: `Vite` transpiles without checking, and only `vue-tsc` checks `.vue` templates (`vue-tsc` on TypeScript `7` is `unconfirmed on 2026-12-12`) |
| Linter (`.vue`) | ESLint `10` with `eslint-plugin-vue` `10` and `@vue/eslint-config-typescript` (`@nuxt/eslint` in Nuxt) | `oxlint` `vue` plugin and `biome` | Overrides TypeScript practice for `.vue` files: `oxlint` covers script tags only, and `biome` marks Vue support experimental and off by default |
| Formatter (`.vue`) | Prettier `3` | `biome` | Overrides TypeScript practice for `.vue` files: `biome` marks Vue support experimental and off by default |
| Component tests | `@vue/test-utils` `2.6` | `@testing-library/vue` | Vue docs warn about `Suspense` in `@testing-library/vue` (last released `2024-05-18`) |
| Nuxt runtime tests | `@nuxt/test-utils` `4.5` with `happy-dom` | Hand-built Nuxt mocks | Runs components inside a Nuxt runtime (`mountSuspended`, `mockNuxtImport`) |
| State | `Pinia` `4` setup stores | `Vuex` | `Vuex` is superseded and Vue `2` support was dropped in `2025` |

Picks apply to new code and new projects. In an existing project, follow its choice and say so once; never migrate unless asked.

## What changed

| Stale form | Current form | Since |
|---|---|---|
| Options API (`data`, `methods`, `this`) | `<script setup lang="ts">` | `unconfirmed on 2026-12-12` |
| `defineProps({ title: String })`, `defineEmits(['change'])` | `defineProps<{ title: string }>()`, `defineEmits<{ change: [id: number] }>()` | Vue `3.3` |
| `:value` plus `@update:modelValue` | `defineModel<string>({ required: true })` (prefer `required: true` over `default` so parent is not left `undefined`) | Vue `3.4` |
| Re-running a watcher for one shot | `{ once: true }` option on `watch` | Vue `3.4` |
| `withDefaults(defineProps<Props>(), { size: 'md' })` | `const { size = 'md' } = defineProps<Props>()`; pass a destructured prop to a composable as a getter `() => size` and read with `toValue()` in `watchEffect` | Vue `3.5` |
| `const input = ref(null)` matching `ref="input"`, or `$refs.input` | `useTemplateRef('input')` | Vue `3.5` |
| Hand-rolled watcher cancellation flags | `onWatcherCleanup(() => controller.abort())` inside the watcher | Vue `3.5` |
| `{ deep: true }` on a large tree | `deep: <number>` depth limit, or `watchEffect` | Vue `3.5` |
| Counter for DOM ids; module-level `reactive()` shared state | `useId()` for SSR-safe DOM ids; `Pinia` store, app-level `provide`, or Nuxt `useState()` instead of module singletons that leak across SSR requests | Vue `3.5` (`useId`) |
| `defineModel` options referencing a destructured prop | Do not reference a destructured prop in `defineModel` options (compile error) | Vue `3.5.44` |
| `this.$refs` on a `<script setup>` child; untyped `useSlots()` | `defineExpose({ focus })` before any `await`; `defineSlots<{ default(props: { item: T }): any }>()` | `unconfirmed on 2026-12-12` |
| `pages/`, `components/`, `composables/` at project root | `app/pages/`, `app/components/`, `app/composables/`, `app/app.vue`, `app/error.vue`, and `server/` | Nuxt `4.0` (Nuxt `3` root layout `unconfirmed on 2026-12-12`) |
| `future.compatibilityVersion: 5` | Leave unset until Nuxt `5` ships | Nuxt `4.2` |
| `$fetch('/api/x')` in setup, or `useAsyncData(fn)` with a generated key | `await useFetch('/api/x')` or `useAsyncData('user:' + id, fn)` in setup (use `$fetch` only in event handlers); use `callOnce()` for Pinia actions instead of `useAsyncData`; drop `lazy` when `await` must block navigation | `unconfirmed on 2026-12-12` |
| `h3` `defineEventHandler` and auto-imported helpers | `defineHandler` and helpers from `nuxt/server` (mixing with `h3`'s `defineEventHandler` fails with `NUXT_E8012`; `nuxt/server` validators take a Standard Schema or a function) | Nuxt `4.6` (`defineHandler` in `4.7`) |
| `createError({ statusCode, statusMessage })` | `createError({ status, statusText })` from `nuxt/server` | Nuxt `4.6` |
| `isError(e)` | `isNuxtError(e)` from `nuxt/server` | Nuxt `4.6` |
| `event.node`, `event.path` | `event.req`, `event.res`, `getRequestURL(event).pathname` | Nuxt `4.6` |
| `getRouterParam` assumed decoded | Pass `{ decode: true }` | Nuxt `4.6` |
| `sendRedirect(event, path)` without `return` | `return sendRedirect(event, path)` | Nuxt `4.6` |
| Adding `nitro` dependency by habit | Keep default `nitropack` `v2` unless the task asks for Nitro `v3` (listing `nitro` selects Nitro `v3` RC, changing route rule patterns and error formats) | Nuxt `4.7` |

- Reactivity and SSR: `watchEffect` tracks dependencies only before its first `await`; refs inside `v-for` fill an array in no guaranteed order; under SSR, touch the DOM only in `onMounted()` and remove listeners in `onUnmounted()`.
- Config files: ESLint `10` uses flat config (`eslint.config.js` or `eslint.config.mjs`), and `@nuxt/eslint` does not support legacy `.eslintrc`. Vite apps pair `eslint-plugin-vue` `flat/recommended` with `@vue/eslint-config-typescript` via `withVueTs`; Nuxt uses `@nuxt/eslint` with `withNuxt` (installed via `npx nuxt add eslint`). Categories for `vue/html-self-closing`, `vue/no-mutating-props`, and `vue/require-default-prop` are `unconfirmed on 2026-12-12`; check the plugin rule list before configuring them. Nuxt `4.7.1` requires Node `^22.22.3 || ^24.15.0 || >=26.0.0`.
- Testing setup: Vite DOM tests run Vitest with `environment: 'happy-dom'` and `@vue/test-utils`. A Nuxt test file runs in one environment only (`@nuxt/test-utils/runtime` or `@nuxt/test-utils/e2e`); split them into separate Vitest projects with `await defineVitestProject({ test: { name: 'nuxt', environment: 'nuxt' } })` from `@nuxt/test-utils/config`.
- Build and declarations: `Vite` never type-checks; a passing build proves nothing about types. Emit `.vue` declarations with `pnpm exec vue-tsc --declaration --emitDeclarationOnly`. Upgrade Nuxt only when asked with `pnpm nuxt upgrade`.

## Check the work

On a checkout you do not trust, such as a contributor pull request, read the `package.json` scripts first. Run them only with the user's consent or in a sandbox that holds no credentials, because a script runs with your process access and `timeout` limits only its duration.

Run the project's own scripts first (and its language test command), each under a timeout. Without project scripts, run the `.vue` checks directly:

```sh
timeout 120 pnpm exec prettier --check .
timeout 300 pnpm exec eslint .
timeout 300 pnpm exec vue-tsc --noEmit
```

In Nuxt projects, also run:

```sh
timeout 600 pnpm exec nuxt build
```

## Keep this skill current

These facts age. When the grounding date is more than 90 days old, or a command here fails as written, open the release pages listed in references/versions-and-sources.md, correct the facts, and update the grounding date.
