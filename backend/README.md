# NovelForge Backend

**FastAPI backend with PostgreSQL, SSE streaming, and NovelForge SDK integration.**

## Features

- **REST API** - Complete CRUD operations for projects and artifacts
- **Server-Sent Events (SSE)** - Real-time progress streaming
- **Authentication** - JWT-based user authentication
- **PostgreSQL Database** - Persistent storage with SQLAlchemy
- **Async-First** - Built on asyncio for high performance
- **Type-Safe** - Comprehensive Pydantic validation
- **Auto Documentation** - OpenAPI/Swagger docs at `/docs`

## Architecture

```
┌─────────────────────────────────────────┐
│         Next.js Frontend                │
│    (WebSockets/SSE Connection)          │
└─────────────────┬───────────────────────┘
                  │
                  │ HTTP/SSE
                  ▼
┌─────────────────────────────────────────┐
│         FastAPI Backend                 │
│  ┌─────────────────────────────────┐   │
│  │  Routes:                        │   │
│  │  - /api/v1/auth                 │   │
│  │  - /api/v1/projects             │   │
│  │  - /api/v1/generate             │   │
│  │  - /api/v1/artifacts            │   │
│  └─────────────────────────────────┘   │
│  ┌─────────────────────────────────┐   │
│  │  NovelForge SDK Client          │   │
│  │  (All 10 specialized agents)    │   │
│  └─────────────────────────────────┘   │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│      PostgreSQL Database                │
│  - users, projects, artifacts, events   │
└─────────────────────────────────────────┘
```

## Installation

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Redis 6+ (for background workers, Phase 3B)

### Setup

1. **Install dependencies:**

```bash
cd backend
pip install -e ".[dev]"
```

2. **Set up environment variables:**

```bash
cp .env.example .env
# Edit .env with your configuration
```

3. **Create database:**

```bash
createdb novelforge
```

4. **Run migrations:**

```bash
alembic upgrade head
```

5. **Start the server:**

```bash
uvicorn api.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`.

## API Documentation

Once the server is running:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **OpenAPI Schema:** http://localhost:8000/openapi.json

## API Endpoints

### Authentication

| Method | Endpoint          | Description           |
|--------|-------------------|-----------------------|
| POST   | /api/v1/auth/register | Register new user   |
| POST   | /api/v1/auth/login    | Login and get token |
| GET    | /api/v1/auth/me       | Get current user    |

### Projects

| Method | Endpoint                  | Description          |
|--------|---------------------------|----------------------|
| POST   | /api/v1/projects          | Create project       |
| GET    | /api/v1/projects          | List all projects    |
| GET    | /api/v1/projects/{id}     | Get project details  |
| PATCH  | /api/v1/projects/{id}     | Update project       |
| DELETE | /api/v1/projects/{id}     | Delete project       |

### Generation

| Method | Endpoint                      | Description                  |
|--------|-------------------------------|------------------------------|
| POST   | /api/v1/generate/concept      | Generate story concept       |
| POST   | /api/v1/generate/worldcast    | Generate story bible         |
| POST   | /api/v1/generate/plot         | Generate plot outline        |
| POST   | /api/v1/generate/scenes       | Generate scene plan          |
| POST   | /api/v1/generate/novel        | Start complete novel gen     |
| GET    | /api/v1/generate/stream/{id}  | Stream progress (SSE)        |

### Artifacts

| Method | Endpoint                      | Description             |
|--------|-------------------------------|-------------------------|
| GET    | /api/v1/artifacts/{project}   | List all artifacts      |
| GET    | /api/v1/artifacts/{project}/{key} | Get artifact        |
| GET    | /api/v1/artifacts/{project}/{key}/raw | Get raw content |

## Usage Examples

### 1. Register and Login

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "novelist",
    "password": "securepass123"
  }'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -u "novelist:securepass123"

# Response: {"access_token": "eyJ...", "token_type": "bearer"}
```

### 2. Create Project

```bash
curl -X POST http://localhost:8000/api/v1/projects \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "user_prompt": "A memory thief discovers she is stealing her own past",
    "title": "Memory Thief",
    "style_config": {
      "pov": "third_person_limited",
      "tense": "past",
      "tone": "dramatic",
      "genre": "psychological thriller",
      "target_length": 80000
    }
  }'

# Response: {"id": 1, "project_id": "novel_abc123", ...}
```

### 3. Generate Concept

```bash
curl -X POST http://localhost:8000/api/v1/generate/concept \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": "novel_abc123",
    "user_prompt": "A memory thief discovers she is stealing her own past"
  }'
```

### 4. Stream Progress (SSE)

```bash
curl -N http://localhost:8000/api/v1/generate/stream/novel_abc123 \
  -H "Authorization: Bearer YOUR_TOKEN"

# SSE Stream:
# event: agent_start
# data: {"message": "Starting concept generation...", "progress": 0.0}
#
# event: agent_progress
# data: {"message": "Analyzing themes...", "progress": 0.3}
#
# event: agent_complete
# data: {"message": "Concept complete!", "progress": 1.0}
```

### 5. Python Client Example

```python
import httpx
import asyncio

async def generate_novel():
    async with httpx.AsyncClient() as client:
        # Login
        response = await client.post(
            "http://localhost:8000/api/v1/auth/login",
            auth=("novelist", "securepass123")
        )
        token = response.json()["access_token"]

        headers = {"Authorization": f"Bearer {token}"}

        # Create project
        project_response = await client.post(
            "http://localhost:8000/api/v1/projects",
            headers=headers,
            json={
                "user_prompt": "A memory thief story",
                "style_config": {
                    "pov": "third_person_limited",
                    "tense": "past",
                    "tone": "dramatic",
                    "genre": "thriller"
                }
            }
        )
        project_id = project_response.json()["project_id"]

        # Generate concept
        await client.post(
            "http://localhost:8000/api/v1/generate/concept",
            headers=headers,
            json={
                "project_id": project_id,
                "user_prompt": "A memory thief story"
            }
        )

        # Stream progress
        async with client.stream(
            "GET",
            f"http://localhost:8000/api/v1/generate/stream/{project_id}",
            headers=headers
        ) as response:
            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    print(line[6:])

asyncio.run(generate_novel())
```

## Database Schema

### Users Table

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    is_superuser BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### Projects Table

```sql
CREATE TABLE projects (
    id SERIAL PRIMARY KEY,
    project_id VARCHAR(100) UNIQUE NOT NULL,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(500),
    description TEXT,
    user_prompt TEXT NOT NULL,
    status VARCHAR(50) DEFAULT 'draft',
    progress FLOAT DEFAULT 0.0,
    style_config JSONB,
    rubric_config JSONB,
    total_scenes INTEGER,
    completed_scenes INTEGER DEFAULT 0,
    word_count INTEGER DEFAULT 0,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    started_at TIMESTAMP,
    completed_at TIMESTAMP
);
```

### Artifacts Table

```sql
CREATE TABLE artifacts (
    id SERIAL PRIMARY KEY,
    project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
    key VARCHAR(200) NOT NULL,
    artifact_type VARCHAR(50) NOT NULL,
    content JSONB NOT NULL,
    version INTEGER DEFAULT 1,
    word_count INTEGER,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### Events Table

```sql
CREATE TABLE events (
    id SERIAL PRIMARY KEY,
    project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
    event_type VARCHAR(50) NOT NULL,
    message TEXT NOT NULL,
    progress FLOAT,
    metadata JSONB,
    timestamp TIMESTAMP DEFAULT NOW()
);
```

## Development

### Run Tests

```bash
pytest
```

### Code Quality

```bash
# Format
black src/ tests/

# Lint
ruff check src/ tests/

# Type check
mypy src/
```

### Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Configuration

All configuration is done via environment variables (see `.env.example`).

### Key Settings

- `DATABASE_URL`: PostgreSQL connection string
- `ANTHROPIC_API_KEY`: Your Anthropic API key
- `SECRET_KEY`: JWT signing key (min 32 chars)
- `ALLOWED_ORIGINS`: CORS allowed origins for frontend

## Deployment

### Using Docker (Coming Soon)

```bash
docker-compose up -d
```

### Manual Deployment

1. Set up PostgreSQL database
2. Configure environment variables
3. Run migrations: `alembic upgrade head`
4. Start server: `uvicorn api.main:app --host 0.0.0.0 --port 8000`

## Phase 3 Roadmap

**Phase 3A (Current):** ✓ Core API
- ✓ REST endpoints
- ✓ SSE streaming
- ✓ Authentication
- ✓ Database schema

**Phase 3B (Next):** Background Workers
- [ ] Dramatiq task queue
- [ ] Redis broker
- [ ] Async novel generation
- [ ] Progress tracking

**Phase 3C (Future):** Advanced Features
- [ ] Rate limiting
- [ ] API versioning
- [ ] Webhook notifications
- [ ] Export formats

## Support

- **Issues:** [GitHub Issues](https://github.com/novelforge/novelforge-backend/issues)
- **API Docs:** http://localhost:8000/docs

## License

MIT License - see LICENSE file for details.

---

**Built with FastAPI + NovelForge SDK**
