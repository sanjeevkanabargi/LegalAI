# LegalAI Frontend

A NextJS web application that lawyers use to interact with LegalAI.

## What is NextJS?

NextJS is a framework for building web applications with React. It provides:
- **File-based routing** - Files in `app/` become pages automatically
- **Server-side rendering** - Fast loading pages
- **Built-in API routes** - Backend endpoints in the same project
- **TypeScript support** - Type safety for JavaScript

## Pages

| Page | Route | What you can do |
|------|-------|-----------------|
| Dashboard | /dashboard | See overview of documents and conversations |
| Chat | /chat | Ask questions about your documents |
| Search | /search | Find documents by keywords |
| Documents | /documents | Upload and manage legal documents |
| Observability | /observability | See system health and metrics |
| Settings | /settings | Configure API keys and preferences |
| Admin | /admin | Manage users and system settings |
| History | /history | See past conversations |
| Login | /login | Sign in to your account |

## Quick Start

### Development (Local)

```bash
# Navigate to the frontend
cd frontend

# Install dependencies
pnpm install

# Run development server
pnpm dev

# Open browser
open http://localhost:3000
```

### Using Docker (Recommended)

```bash
# From the project root
cd legal-ai

# Build and run with docker-compose
docker compose up -d frontend

# Open browser
open http://localhost:3000
```

## Docker Configuration

The frontend is configured to run in a development container with hot-reload. The Dockerfile uses pnpm for dependency management to match the monorepo setup.

### Key Dockerfile Features:
- Uses Node 18 Alpine base image
- Installs pnpm globally
- Installs dependencies from monorepo root (using pnpm-lock.yaml)
- Mounts source code for hot-reload during development

### Environment Variables

Create `.env.local` file:
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_CHAT_ENDPOINT=/api/chat
NEXT_PUBLIC_SEARCH_ENDPOINT=/api/search
```

## Project Structure

```
frontend/
├── app/
│   ├── layout.tsx          # Main layout wrapper
│   ├── page.tsx            # Redirects to dashboard
│   ├── dashboard/          # Dashboard page
│   ├── chat/               # Chat page
│   ├── search/             # Search page
│   ├── documents/          # Documents page
│   ├── observability/      # Observability page
│   ├── settings/           # Settings page
│   ├── admin/              # Admin page
│   ├── history/            # History page
│   └── login/              # Login page
├── components/
│   ├── providers/
│   │   ├── theme-provider.tsx  # Dark/light theme context
│   │   └── query-provider.tsx  # React Query provider
│   └── ui/
│       ├── card.tsx        # Card component
│       ├── button.tsx      # Button component
│       ├── input.tsx       # Input field component
│       └── citation-card.tsx # Citation display
├── lib/
│   └── store/
│       └── chat-store.ts   # Chat state management
├── package.json
├── next.config.js          # Next.js configuration
├── tailwind.config.js      # Tailwind CSS config
└── README.md
```

## Key Features Explained

### Dark Theme
The app uses a dark theme (like Gemini) by default. Colors are defined in:
- `tailwind.config.js` - Color variables
- `app/globals.css` - CSS variables

### Streaming Chat
The chat page shows responses as they arrive:
- `app/chat/page.tsx` - Main chat UI
- Uses `fetch` with `response.body.getReader()` for streaming
- State managed by Zustand

### State Management
Uses Zustand for global state (chat messages, user settings):
- `lib/store/chat-store.ts` - Chat message store
- Simple API: `useChatStore()` to access state

### Components
Reusable UI pieces:
- `Card` - Container with shadow
- `Button` - Clickable button
- `Input` - Text input field
- `CitationCard` - Shows document sources

## Common Tasks

### Add a New Page
1. Create folder: `app/new-page/page.tsx`
2. Add code:
```tsx
'use client'

export default function NewPage() {
  return <h1>New Page</h1>
}
```
3. Navigate to: `http://localhost:3000/new-page`

### Add a New Component
1. Create file: `components/ui/new-component.tsx`
2. Export with types:
```tsx
interface Props {
  title: string
}

export function NewComponent({ title }: Props) {
  return <h2>{title}</h2>
}
```

### Add API Call
```tsx
const response = await fetch('/api/endpoint', {
  method: 'POST',
  body: JSON.stringify({ data: 'value' })
})
const result = await response.json()
```

## For Junior Developers

**Quick tips:**
- All pages go in `app/` folder
- Each page needs `'use client'` for interactivity
- Components in `components/` folder
- State management uses Zustand (`lib/store/`)
- Styles use Tailwind CSS classes
- Run linter: `pnpm lint`
- Run tests: `pnpm test`