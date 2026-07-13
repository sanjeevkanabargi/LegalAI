# Frontend Module

## Purpose

Next.js 14+ React frontend providing user interface for legal document analysis and chat.

## Responsibilities

1. **Chat Interface**: User-AI conversation UI
2. **Document Search**: Search and browse legal documents
3. **Document Management**: View and manage uploaded documents
4. **Dashboard**: System overview and statistics
5. **Observability UI**: Monitor system health

## Structure

```
frontend/
├── app/                   # Next.js App Router
│   ├── chat/             # Chat page
│   ├── search/           # Search page
│   ├── documents/        # Documents page
│   ├── dashboard/        # Dashboard page
│   ├── observability/    # Observability page
│   ├── settings/         # Settings page
│   ├── admin/            # Admin page
│   └── history/          # History page
├── components/
│   ├── ui/               # Reusable UI (Button, Card, Input)
│   └── providers/        # React context providers
└── lib/
    └── api/              # API client hooks
```

## Key Pages

| Page | Purpose | Route |
|------|---------|-------|
| Chat | AI conversation | `/chat` |
| Search | Document search | `/search` |
| Documents | Document management | `/documents` |
| Dashboard | Overview | `/dashboard` |
| Observability | System monitoring | `/observability` |
| Settings | Configuration | `/settings` |
| Admin | Admin panel | `/admin` |
| History | Conversation history | `/history` |

## Tech Stack

- **Framework**: Next.js 14+ (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **State**: React Query (TanStack Query)
- **Component Library**: Custom UI components

## API Integration

All API calls go through the API Gateway at port 8000. Key endpoints used:

- `POST /api/v1/chat` - Chat with AI
- `POST /api/v1/search` - Search documents
- `GET /api/v1/documents` - List documents

## Known Limitations

- No offline support
- No PWA features implemented

## Future Improvements

- Add PWA support
- Implement dark mode toggle
- Add internationalization