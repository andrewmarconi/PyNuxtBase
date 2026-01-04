# Tasks: Frontend Foundation

**Input**: Design documents from `/specs/005-frontend-foundation/`  
**Prerequisites**: plan.md, spec.md, data-model.md, contracts/api.yaml, research.md, quickstart.md

**Tests**: NOT requested in feature specification - tests are encouraged but TDD is not required per constitution

**Organization**: Tasks grouped by user story to enable independent implementation and testing

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create directory structure per plan.md in src/frontend/
- [x] T002 [P] Create app/assets/main.css with Tailwind CSS imports
- [x] T003 [P] Create app/types/index.ts with common TypeScript interfaces from data-model.md
- [x] T004 [P] Create app/constants/index.ts with API endpoints and feature flags

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**CRITICAL**: No user story work can begin until this phase is complete

- [x] T005 [P] Create app/store/auth.ts for authentication state
- [x] T006 [P] Create app/composables/useToast.ts for notification system
- [x] T007 [P] Create app/composables/api/base.ts for API client with auth interceptor
- [x] T008 Create app.vue root component with NuxtLayout and NuxtPage
- [x] T009 Create app/layouts/default.vue with Header, Navigation, Footer, and slot
- [x] T010 Create app/middleware/auth.ts for protected route handling
- [x] T011 Create app/pages/error.vue for 404 and error state handling

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Navigate the Application (Priority: P1) 🎯 MVP

**Goal**: Users can navigate between sections using header and responsive navigation menu

**Independent Test**: Load application and verify navigation links appear, clicking navigates within 2 seconds, mobile shows hamburger menu

### UI Components for Navigation

- [x] T012 [P] [US1] Create app/components/layout/Header.vue with logo and nav trigger
- [x] T013 [P] [US1] Create app/components/layout/Footer.vue with copyright and links
- [x] T014 [P] [US1] Create app/components/layout/Navigation.vue with nav items and mobile drawer
- [x] T015 [US1] Create app/composables/useNavigation.ts for route utilities

### Pages for Navigation Testing

- [x] T016 [US1] Create app/pages/index.vue (home page)
- [x] T017 [US1] Create app/pages/login.vue (login page for auth testing)

### Implementation

- [x] T018 [US1] Update app/layouts/default.vue with Header, Navigation, Footer components
- [x] T019 [US1] Add navigation items configuration in app/composables/useNavigation.ts
- [x] T020 [US1] Add responsive mobile navigation in Navigation.vue
- [x] T021 [US1] Add navigation click handlers and route transitions

**Checkpoint**: User Story 1 complete - navigation works on all pages, mobile responsive

---

## Phase 4: User Story 2 - View and Interact with Pages (Priority: P1)

**Goal**: Consistent page layout with visual feedback and back-to-top navigation

**Independent Test**: Load any page, verify header/footer structure, hover states on buttons, back-to-top appears on scroll

### UI Components for Page Interaction

- [x] T022 [P] [US2] Create components/ui/Button.vue with variants and sizes
- [x] T023 [P] [US2] Create components/ui/BackToTop.vue with scroll detection
- [x] T024 [P] [US2] Create types/component-props.ts with Button, Card, Input interfaces

### Layout Enhancements

- [x] T025 [US2] Update layouts/default.vue with slot content wrapper
- [x] T026 [US2] Add scroll event handling for back-to-top visibility
- [x] T027 [US2] Add CSS transitions for hover and focus states in main.css
- [x] T028 [US2] Create pages/dashboard.vue to test layout consistency
- [x] T029 [US2] Create pages/settings.vue to test long page scrolling

**Checkpoint**: User Story 2 complete - all pages have consistent layout with interaction feedback

---

## Phase 5: User Story 3 - See Feedback for User Actions (Priority: P1)

**Goal**: Loading indicators, success messages, and error messages for user actions

**Independent Test**: Submit form, verify loading spinner; complete action, verify success toast; fail action, verify error message

### UI Components for Feedback

- [x] T030 [P] [US3] Create components/ui/Loading.vue with spinner and skeleton variants
- [x] T031 [P] [US3] Create components/ui/Toast.vue with type variants (success, error, warning, info)
- [x] T032 [P] [US3] Create components/ui/Input.vue with label, error, and disabled states

### Toast System Implementation

- [x] T033 [US3] Implement toast queue management in composables/useNotifications.ts
- [x] T034 [US3] Add toast component to layouts/default.vue
- [x] T035 [US3] Add loading state handling to composables/api/base.ts

### Form Feedback Testing

- [x] T036 [US3] Update pages/login.vue with loading states and toast feedback
- [x] T037 [US3] Update composables/api/useAuth.ts to integrate with useNotifications

**Checkpoint**: User Story 3 complete - all user actions show appropriate feedback

---

## Phase 6: User Story 4 - View Data from Backend (Priority: P2)

**Goal**: Display backend data with loading states, error handling, and retry options

**Independent Test**: Navigate to data page, verify data loads within 3 seconds, loading skeleton shown, error shows retry button

### API Composables

- [x] T038 [P] [US4] Create composables/api/useAuth.ts with login, logout, token management
- [x] T039 [P] [US4] Create composables/api/useUsers.ts with list, get user operations
- [x] T040 [US4] Create composables/api/useFetch.ts wrapper around Nuxt useFetch with auth

### Data Display Components

- [x] T041 [P] [US4] Create components/ui/Card.vue for content containers
- [x] T042 [P] [US4] Create components/ui/Skeleton.vue for loading states
- [x] T043 [US4] Create components/ui/ErrorState.vue with retry button

### Pages for Data Display

- [x] T044 [US4] Update pages/index.vue to fetch and display user data
- [x] T045 [US4] Create pages/users/index.vue to display user list

**Checkpoint**: User Story 4 complete - data displays with proper loading and error states

---

## Phase 7: User Story 5 - Handle Errors Gracefully (Priority: P2)

**Goal**: Offline indicator, helpful error pages, form data preservation on error

**Independent Test**: Disconnect network, verify offline indicator; navigate to invalid URL, verify error page; submit form with error, verify data preserved

### Error Handling Components

- [x] T046 [P] [US5] Create components/ui/OfflineIndicator.vue
- [x] T047 [P] [US5] Update components/ui/ErrorState.vue with more details
- [x] T048 [US5] Create components/ui/FormPreserver.vue for form state preservation
- [x] T049 [US5] Add online/offline detection in composables/useNavigation.ts
- [x] T050 [US5] Add error page routing in pages/error.vue
- [x] T051 [US5] Add form state preservation logic to composables/api/base.ts

### Pages for Error Testing

- [x] T052 [US5] Update pages/login.vue with form preservation
- [x] T053 [US5] Create pages/[...slug].vue catch-all route for 404 handling

**Checkpoint**: User Story 5 complete - errors handled gracefully with recovery options

---

## Phase 8: User Story 6 - Consistent Design System (Priority: P3)

**Goal**: Consistent styling across all components and pages

**Independent Test**: Compare buttons across pages, verify consistent styling; compare inputs, verify consistent behavior; verify color scheme consistency

### UI Components Completion

- [x] T054 [P] [US6] Create components/ui/Card.vue hoverable variant
- [x] T055 [P] [US6] Create components/ui/Select.vue dropdown component
- [x] T056 [P] [US6] Create components/ui/Modal.vue dialog component
- [x] T057 [US6] Create types/design-system.ts with design tokens interfaces

### Design System Implementation

- [x] T058 [US6] Add design token CSS variables to assets/main.css
- [x] T059 [US6] Update all UI components to use design tokens
- [x] T060 [US6] Add global styles for consistency in assets/main.css

### Verification

- [x] T061 [US6] Compare all button instances for styling consistency
- [x] T062 [US6] Compare all input instances for behavior consistency
- [x] T063 [US6] Verify color scheme across all pages

**Checkpoint**: User Story 6 complete - consistent design system throughout application

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T064 [P] Run npm run typecheck and fix all TypeScript errors
- [x] T065 [P] Run npm run lint and fix all linting issues
- [x] T066 [P] Add page transition animations in layouts/default.vue
- [x] T067 Add document title management in composables/useNavigation.ts
- [x] T068 [P] Add favicon and meta tags configuration in nuxt.config.ts
- [x] T069 Add accessibility attributes (ARIA labels) to all interactive elements
- [x] T070 [P] Create composables/index.ts for auto-import configuration
- [ ] T071 Run quickstart.md validation - verify npm run dev works
- [ ] T072 Update README.md with frontend documentation

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-8)**: All depend on Foundational phase completion
  - User stories can proceed in parallel after Foundational (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Phase 9)**: Depends on all desired user stories being complete

### User Story Dependencies

| Story | Priority | Dependencies | Can Start After |
|-------|----------|--------------|-----------------|
| US1 | P1 | Foundational (Phase 2) | T005-T011 |
| US2 | P1 | Foundational (Phase 2) | T005-T011 |
| US3 | P1 | Foundational (Phase 2) | T005-T011 |
| US4 | P2 | Foundational (Phase 2) | T005-T011 |
| US5 | P2 | Foundational (Phase 2) | T005-T011 |
| US6 | P3 | Foundational (Phase 2) | T005-T011 |

### Within Each User Story

- Core components before pages
- Composables before components that use them
- Story complete before considering it done

### Parallel Opportunities

- All Setup tasks (T001-T004) can run in parallel
- All Foundational tasks marked [P] (T005-T007) can run in parallel
- Once Foundational is done, all user stories can start in parallel
- Components within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all UI components for User Story 1 together:
Task T012: "Create components/layout/Header.vue"
Task T013: "Create components/layout/Footer.vue"
Task T014: "Create components/layout/Navigation.vue"

# These can run in parallel since they're different files with no dependencies
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T004)
2. Complete Phase 2: Foundational (T005-T011) - CRITICAL - blocks all stories
3. Complete Phase 3: User Story 1 (T012-T021)
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Add User Story 4 → Test independently → Deploy/Demo
6. Add User Story 5 → Test independently → Deploy/Demo
7. Add User Story 6 → Test independently → Deploy/Demo
8. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
3. Stories complete and integrate independently

---

## Task Summary

| Phase | Tasks | Description |
|-------|-------|-------------|
| Phase 1: Setup | T001-T004 | Project structure, CSS, types, constants |
| Phase 2: Foundational | T005-T011 | Pinia store, toast, API client, app.vue, layout, middleware |
| Phase 3: US1 (P1) | T012-T021 | Navigation components, pages |
| Phase 4: US2 (P1) | T022-T029 | Page layout, button, back-to-top |
| Phase 5: US3 (P1) | T030-T037 | Loading, toast, input components |
| Phase 6: US4 (P2) | T038-T045 | API composables, data display |
| Phase 7: US5 (P2) | T046-T053 | Error handling, offline detection |
| Phase 8: US6 (P3) | T054-T063 | Design system consistency |
| Phase 9: Polish | T064-T072 | Type check, lint, accessibility, docs |

**Total Tasks**: 72

---

## Notes

- [P] tasks = different files, no dependencies on incomplete tasks
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Tests are encouraged but TDD is not required per constitution
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
