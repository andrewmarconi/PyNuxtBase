# Quickstart: Frontend Foundation

**Feature**: 005-frontend-foundation  
**Date**: 2026-01-04

## Development Setup

### Prerequisites

- Node.js 20+ (LTS recommended)
- npm or pnpm (npm comes with Node.js)
- Backend server running (see `/specs/004-auth-system/quickstart.md`)
- PostgreSQL database running (via Docker)

### Installation

```bash
# Navigate to frontend directory
cd src/frontend

# Install dependencies
npm install

# Copy environment variables (if not already present)
cp .env.example .env

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:3000`.

### Environment Variables

```bash
# API base URL (points to backend)
NUXT_PUBLIC_API_BASE=http://localhost:8000/api
```

## Project Structure

```
src/frontend/
├── app.vue                 # Root application component
├── assets/
│   └── main.css           # Tailwind CSS imports
├── components/
│   ├── layout/            # Layout components (Header, Footer, Navigation)
│   │   ├── Header.vue
│   │   ├── Footer.vue
│   │   └── Navigation.vue
│   └── ui/                # UI primitive components
│       ├── Button.vue
│       ├── Input.vue
│       ├── Card.vue
│       └── Toast.vue
├── composables/
│   ├── api/               # API client composables
│   │   ├── useAuth.ts
│   │   └── useUsers.ts
│   ├── useNavigation.ts
│   └── useToast.ts
├── layouts/
│   └── default.vue        # Default page layout
├── pages/
│   ├── index.vue          # Home page
│   ├── login.vue          # Login page
│   └── ...
├── plugins/
├── store/                 # Pinia stores
│   └── auth.ts
├── nuxt.config.ts
└── package.json
```

## Key Components

### Layout Components

| Component | Purpose | Props |
|-----------|---------|-------|
| `Header` | Site header with logo and navigation trigger | - |
| `Navigation` | Main navigation menu (responsive) | `collapsed?: boolean` |
| `Footer` | Site footer with links and copyright | - |

### UI Components

| Component | Purpose | Props |
|-----------|---------|-------|
| `Button` | Interactive button | `variant`, `size`, `disabled`, `loading` |
| `Input` | Form input field | `modelValue`, `label`, `error`, `type` |
| `Card` | Content container | `title`, `padding`, `hoverable` |
| `Toast` | Notification message | `type`, `message`, `duration` |

### Composables

| Composable | Purpose | Key Functions |
|------------|---------|---------------|
| `useAuth` | Authentication state and actions | `login`, `logout`, `user`, `isAuthenticated` |
| `useUsers` | User API operations | `list`, `get`, `create`, `update` |
| `useToast` | Toast notifications | `show`, `success`, `error`, `warning` |
| `useNavigation` | Navigation utilities | `currentRoute`, `navigate` |

## Running Tests

```bash
# Run all tests
npm run test

# Run unit tests
npm run test:unit

# Run component tests
npm run test:component

# Run E2E tests
npm run test:e2e

# Run type checking
npm run typecheck

# Run linting
npm run lint
```

## Building for Production

```bash
# Build the application
npm run build

# Preview production build
npm run preview
```

## API Integration

### Using API Composables

```typescript
// Example: Fetching users
const { data: users, pending, error, refresh } = await useUsers().list({
  page: 1,
  pageSize: 10,
})

// Example: Login
const { login, isAuthenticated, user } = useAuth()
await login({ email: 'user@example.com', password: 'password' })
```

### Error Handling

All API composables handle errors and integrate with `useToast` for user feedback:

```typescript
try {
  await someApiCall()
} catch (error) {
  // Error is automatically displayed as toast
}
```

## Development Commands

| Command | Description |
|---------|-------------|
| `npm run dev` | Start development server with hot reload |
| `npm run build` | Build for production |
| `npm run preview` | Preview production build locally |
| `npm run typecheck` | Run TypeScript type checking |
| `npm run lint` | Run ESLint |
| `npm run lint:fix` | Run ESLint with auto-fix |
| `npm run test` | Run all tests |

## Troubleshooting

### Port Already in Use

```bash
# Find process using port 3000
lsof -i :3000

# Kill the process
kill -9 <PID>
```

### Module Not Found Errors

```bash
# Clear Nuxt cache and reinstall
rm -rf .nuxt node_modules
npm install
```

### TypeScript Errors

```bash
# Run typecheck to see all errors
npm run typecheck

# Fix common issues
npm run lint:fix
```
