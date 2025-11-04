# NovelForge Frontend

**Next.js 15 frontend with conversational UI and live manuscript editor.**

## Features

- **Conversational Interface** - Chat-based workflow for novel generation
- **Live Manuscript Editor** - Real-time preview with markdown rendering
- **Split-Pane Layout** - Work on conversation and manuscript simultaneously
- **Server-Sent Events** - Real-time progress updates during generation
- **Authentication** - Secure JWT-based user authentication
- **Project Management** - Create and manage multiple novel projects
- **Responsive Design** - Beautiful UI with shadcn/ui components
- **Type-Safe** - Full TypeScript support

## Tech Stack

- **Next.js 15** - React framework with App Router
- **React 19** - Latest React with modern hooks
- **TypeScript** - Type-safe development
- **Tailwind CSS** - Utility-first CSS framework
- **shadcn/ui** - High-quality React components
- **Zustand** - State management for auth
- **Lucide React** - Beautiful icons

## Getting Started

### Prerequisites

- Node.js 18+ or Bun
- NovelForge backend running on http://localhost:8000

### Installation

1. **Install dependencies:**

```bash
cd frontend
npm install
# or
bun install
```

2. **Set up environment:**

```bash
cp .env.example .env.local
```

Edit `.env.local` if your backend is on a different URL.

3. **Start development server:**

```bash
npm run dev
# or
bun dev
```

The app will be available at http://localhost:3000

## Project Structure

```
frontend/
├── src/
│   ├── app/                    # Next.js App Router pages
│   │   ├── layout.tsx          # Root layout
│   │   ├── page.tsx            # Home/Auth page
│   │   ├── dashboard/
│   │   │   └── page.tsx        # Project dashboard
│   │   └── project/[id]/
│   │       └── page.tsx        # Project workspace
│   ├── components/             # React components
│   │   ├── ui/                 # shadcn/ui components
│   │   │   ├── button.tsx
│   │   │   ├── card.tsx
│   │   │   ├── input.tsx
│   │   │   └── ...
│   │   ├── auth-page.tsx       # Login/Register
│   │   ├── chat-interface.tsx  # Conversational UI
│   │   ├── manuscript-editor.tsx # Markdown editor
│   │   └── new-project-dialog.tsx
│   └── lib/                    # Utilities
│       ├── api-client.ts       # Backend API client
│       ├── auth-store.ts       # Auth state management
│       └── utils.ts            # Helper functions
├── public/                     # Static assets
├── package.json
├── tsconfig.json
├── tailwind.config.ts
└── next.config.js
```

## Key Components

### AuthPage

Login and registration interface with form validation.

**Features:**
- Email/username/password validation
- Toggle between login and register
- Error handling and loading states

### Dashboard

Project management dashboard.

**Features:**
- List all user projects
- Create new projects
- View project status and progress
- Navigate to project workspace

### Project Workspace

Split-pane interface with chat and editor.

**Features:**
- Left: Conversational interface for generation
- Right: Live manuscript preview
- Real-time progress updates
- Quick action buttons

### ChatInterface

Conversational UI for novel generation.

**Features:**
- Message history
- Quick action buttons (Concept, Worldcast, Novel)
- Natural language commands
- SSE progress streaming
- Loading indicators

### ManuscriptEditor

Live markdown editor with preview.

**Features:**
- Syntax highlighting
- Word and character count
- Copy to clipboard
- Download as .md file
- Beautiful typography with prose styles

## API Integration

The frontend communicates with the backend via REST API + SSE:

```typescript
// API Client usage
import { apiClient } from '@/lib/api-client';

// Authentication
await apiClient.login('username', 'password');
const user = await apiClient.getCurrentUser();

// Projects
const projects = await apiClient.listProjects();
const project = await apiClient.createProject({
  user_prompt: 'A memory thief story',
  title: 'Memory Thief'
});

// Generation
await apiClient.generateConcept(projectId, userPrompt);
await apiClient.generateWorldcast(projectId);
await apiClient.startNovelGeneration(projectId);

// SSE Streaming
const cleanup = apiClient.streamProgress(
  projectId,
  (event) => console.log(event.data.message),
  (error) => console.error(error),
  () => console.log('Complete')
);
```

## State Management

Authentication state is managed with Zustand:

```typescript
import { useAuthStore } from '@/lib/auth-store';

function MyComponent() {
  const { user, isAuthenticated, login, logout } = useAuthStore();

  useEffect(() => {
    loadUser(); // Load user from token
  }, []);

  return <div>Welcome {user?.username}</div>;
}
```

## UI Components

The app uses shadcn/ui components, which are built on Radix UI and Tailwind CSS.

**Available components:**
- `Button` - Action buttons with variants
- `Card` - Content containers
- `Input`, `Textarea` - Form inputs
- `Dialog` - Modal dialogs
- `Progress` - Progress bars
- `ScrollArea` - Custom scrollbars
- `Separator` - Dividers
- `Avatar` - User avatars

**Usage:**

```tsx
import { Button } from '@/components/ui/button';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';

<Card>
  <CardHeader>
    <CardTitle>My Card</CardTitle>
  </CardHeader>
  <CardContent>
    <Button>Click me</Button>
  </CardContent>
</Card>
```

## Styling

The app uses Tailwind CSS with a custom theme:

```tsx
// Use utility classes
<div className="flex items-center space-x-4 p-4 bg-background text-foreground">

// Use theme colors
<div className="bg-primary text-primary-foreground">

// Responsive design
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3">
```

## Development

### Type Checking

```bash
npm run type-check
```

### Linting

```bash
npm run lint
```

### Building

```bash
npm run build
npm run start
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | `http://localhost:8000` |
| `NEXT_PUBLIC_API_PREFIX` | API path prefix | `/api/v1` |

## Features Walkthrough

### 1. Authentication

- Navigate to http://localhost:3000
- Register a new account or login
- JWT token is stored in localStorage
- Auto-redirect to dashboard when authenticated

### 2. Create Project

- Click "New Project" on dashboard
- Enter your story idea
- Optional: Add title and description
- Project is created and you're redirected to workspace

### 3. Generate Novel

**Step-by-step:**

1. Click "Concept" to generate story concept
   - Genre, tone, themes, premise
2. Click "Story Bible" to build world
   - Characters, locations, timeline
3. Click "Generate Novel" for complete manuscript
   - Real-time progress updates
   - Manuscript appears in editor

**Natural language:**

- Type "generate concept" in chat
- Type "create the story bible"
- Type "write the complete novel"

### 4. View Manuscript

- Manuscript renders in real-time on the right
- Beautiful typography with prose styles
- Copy to clipboard or download as .md
- Word count and character count displayed

## Deployment

### Vercel (Recommended)

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel

# Production
vercel --prod
```

Set environment variables in Vercel dashboard:
- `NEXT_PUBLIC_API_URL` - Your production backend URL

### Docker

```bash
# Build image
docker build -t novelforge-frontend .

# Run container
docker run -p 3000:3000 \
  -e NEXT_PUBLIC_API_URL=https://api.yoursite.com \
  novelforge-frontend
```

### Static Export (Optional)

```bash
# Add to next.config.js
output: 'export'

# Build
npm run build

# Serve from /out directory
```

## Troubleshooting

### CORS Errors

Make sure the backend has `http://localhost:3000` in `ALLOWED_ORIGINS`.

### SSE Not Working

SSE requires the same-origin or proper CORS setup. Check backend CORS configuration.

### Authentication Fails

1. Check backend is running
2. Verify `NEXT_PUBLIC_API_URL` is correct
3. Check browser console for errors

### Manuscript Not Updating

Refresh the browser or check if generation completed successfully in backend logs.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test locally
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

---

**Built with Next.js 15 + shadcn/ui**
