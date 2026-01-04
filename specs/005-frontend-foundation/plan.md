# Implementation Plan: Frontend Foundation

**Branch**: `005-frontend-foundation` | **Date**: 2026-01-04 | **Spec**: [link](../spec.md)
**Input**: Feature specification from `/specs/005-frontend-foundation/spec.md`

## Summary

This feature establishes the foundational frontend architecture for the PyNuxtBase application using Nuxt 4.x, Vue 3, TypeScript, and Tailwind CSS 4.x. The goal is to create a consistent, performant, and accessible user interface with proper navigation, layout components, state management, and API integration patterns.

## Technical Context

**Language/Version**: TypeScript 5.7+ (per constitution - latest stable)  
**Primary Dependencies**: Nuxt 4.x, Vue 3 (Composition API), Tailwind CSS 4.x, Pinia, Zod  
**Storage**: Local state (Pinia), API responses (server-side caching)  
**Testing**: Vitest (unit), @vue/test-utils (component), Playwright (E2E)  
**Target Platform**: Web browsers (modern, evergreen)  
**Performance Goals**: Page loads under 3 seconds (SC-002), feedback within 2 seconds (SC-003)  
**Constraints**: WCAG 2.1 AA accessibility (SC-005), mobile-responsive design  
**Scale/Scope**: Single-page application with multiple views, component library foundation

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Verify compliance with PyNuxtBase Constitution (.specify/memory/constitution.md):**

- [x] **Latest Stable Versions**: Nuxt 4.x, Vue 3, Tailwind CSS 4.x from official sources
- [x] **Strict Type Safety**: TypeScript strict config enabled, Zod for runtime validation
- [x] **Modern Full-Stack Architecture**: Nuxt 4 + Vue 3 frontend, FastAPI/Django backend (existing)
- [x] **JWT Authentication**: Token-based auth integration with existing auth system (004-auth-system)
- [x] **UUID Primary Keys**: N/A - frontend foundation doesn't add new data models
- [x] **Tailwind CSS-Only**: CSS-only configuration, no tailwind.config.ts
- [x] **No TDD Required**: Tests encouraged but not mandatory per constitution
- [x] **Repository Structure**: Code in src/frontend/ per constitution
- [x] **Python Environment**: N/A - frontend uses npm, backend uses uv (already validated)
- [x] **Code Quality**: ESLint/Prettier for frontend code quality

## Project Structure

### Documentation (this feature)

```text
specs/005-frontend-foundation/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
└── tasks.md             # Phase 2 output (/speckit.tasks - not created by /speckit.plan)
```

### Source Code (repository root)

```text
src/frontend/
├── app.vue              # Root component (at root level per Nuxt 4)
├── app/                 # Nuxt 4 app directory
│   ├── assets/
│   │   └── main.css     # Tailwind CSS configuration (CSS-only)
│   ├── components/
│   │   ├── layout/      # Layout components (Header, Footer, Navigation)
│   │   └── ui/          # UI primitive components (Button, Input, Card)
│   ├── composables/
│   │   ├── api/         # API clients by resource
│   │   └── useNavigation.ts # Navigation composable
│   ├── layouts/
│   │   └── default.vue  # Default layout with header/footer
│   ├── pages/
│   │   ├── index.vue    # Home page
│   │   └── ...
│   ├── plugins/
│   ├── store/           # Pinia stores
│   ├── middleware/      # Route middleware
│   ├── types/           # TypeScript types
│   └── constants/       # App constants
├── nuxt.config.ts
├── package.json
├── tsconfig.json
└── tests/
```

**Structure Decision**: Using Nuxt 4 directory structure per constitution. The `app/` directory contains all application code (assets, components, composables, layouts, pages, middleware, store, types, constants). The `app.vue` file stays at the root level of `src/frontend/`.

## Complexity Tracking

> No complexity violations - all constitution checks pass without deviation.

## Phase 0: Research - COMPLETE

Research findings documented in `research.md`:
- Nuxt 4 project structure decision
- Tailwind CSS configuration approach (CSS-only)
- State management with Pinia
- API integration pattern (useFetch with composables)
- Component organization by type
- Authentication integration strategy

## Phase 1: Design & Contracts - COMPLETE

### Generated Artifacts

| Artifact | Path | Description |
|----------|------|-------------|
| research.md | `/specs/005-frontend-foundation/research.md` | Technical decisions and rationale |
| data-model.md | `/specs/005-frontend-foundation/data-model.md` | Frontend types, state, Zod schemas |
| quickstart.md | `/specs/005-frontend-foundation/quickstart.md` | Development setup and commands |
| contracts/api.yaml | `/specs/005-frontend-foundation/contracts/api.yaml` | OpenAPI 3.1 specification |

### Agent Context Updated

- Updated `/Users/andrew/Develop/PyNuxtBase/AGENTS.md` with:
  - TypeScript 5.7+ (per constitution - latest stable)
  - Nuxt 4.x, Vue 3 (Composition API), Tailwind CSS 4.x, Pinia, Zod
  - Local state (Pinia), API responses (server-side caching)

## Next Steps

**Phase 2: Task Breakdown** - Run `/speckit.tasks` to generate `tasks.md` with implementation tasks.

## Summary

Frontend Foundation feature is ready for implementation. All design decisions comply with PyNuxtBase Constitution:
- Latest stable versions (Nuxt 4.x, Vue 3, Tailwind 4.x)
- Strict TypeScript configuration
- Tailwind CSS-only configuration (no tailwind.config.ts)
- Proper directory structure (src/frontend/)
- JWT auth integration with existing backend auth system
