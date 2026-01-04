# Research: Frontend Foundation

**Feature**: 005-frontend-foundation  
**Date**: 2026-01-04

## Technical Decisions

### Nuxt 4 Project Structure

**Decision**: Use Nuxt 4 directory structure with `app.vue` at root, `pages/` for routes, `components/` for reusable components, `layouts/` for page wrappers, `composables/` for shared logic, and `store/` for Pinia state management.

**Rationale**: This structure follows Nuxt 4 best practices and aligns with the PyNuxtBase constitution. It provides clear separation of concerns while enabling Nuxt's auto-import features.

**Alternatives Considered**:
- Flat structure with all files in src/: Rejected - doesn't scale for larger applications
- Domain-driven structure: Rejected - overhead for initial foundation phase

### Tailwind CSS Configuration

**Decision**: Use CSS-only configuration via `@nuxt/ui` module, no `tailwind.config.ts`.

**Rationale**: Per constitution principle VI, Tailwind 4.x uses CSS-only configuration. The `@nuxt/ui` module provides pre-built components and design tokens that follow this pattern.

**Alternatives Considered**:
- Custom Tailwind config with tailwind.config.ts: Rejected - violates constitution
- CSS-in-JS styling: Rejected - not aligned with Tailwind-first approach

### State Management

**Decision**: Use Pinia for global state management, Vue's `ref`/`reactive` for local state.

**Rationale**: Pinia is the official Vue state management library, works seamlessly with TypeScript, and follows the composition API pattern. Per constitution, it's the required state management solution.

**Alternatives Considered**:
- Vuex: Rejected - deprecated in favor of Pinia
- Simple composables with provide/inject: Rejected - doesn't scale for complex state

### API Integration Pattern

**Decision**: Use Nuxt's `useFetch`/`useAsyncData` with composable wrappers in `composables/api/` directory.

**Rationale**: Nuxt provides built-in data fetching with SSR support. Composables provide clean API for components while centralizing auth handling and error processing.

**Alternatives Considered**:
- Axios with interceptors: Rejected - `fetch` is built-in and sufficient
- TanStack Query: Rejected - adds complexity, Nuxt's built-in is sufficient

### Component Organization

**Decision**: Organize components by type (`components/layout/`, `components/ui/`) rather than by feature.

**Rationale**: This pattern provides clear separation between layout components (Header, Footer, Navigation) and reusable UI primitives (Button, Input, Card).

**Alternatives Considered**:
- Feature-based organization: Rejected - premature organization before feature set is known
- Alphabetical: Rejected - doesn't communicate component purpose

### Authentication Integration

**Decision**: Integrate with existing 004-auth-system JWT authentication via composable and middleware.

**Rationale**: The backend auth system is already implemented. Frontend needs to handle token storage, automatic refresh, and protected route handling.

**Components Needed**:
- `useAuth` composable: Login, logout, token management
- Auth middleware: Protect routes requiring authentication
- API client interceptor: Attach JWT to requests

### Navigation Pattern

**Decision**: Use Nuxt's file-based routing with a layout wrapper containing persistent navigation.

**Rationale**: File-based routing is idiomatic Nuxt and provides automatic route generation from the pages directory.

**Structure**:
- `layouts/default.vue`: Contains Header, Navigation, Footer, and `<slot />`
- `pages/*.vue`: Individual route components

## Unknowns Resolved

No unknowns required research - all technical decisions were guided by:
1. PyNuxtBase constitution principles
2. Official Nuxt 4 documentation
3. Established Vue 3/Nuxt best practices
