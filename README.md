# CodeLens

Transform any GitHub repository into an interactive, AI-generated learning experience.

## ⚡ Quick Start (5 minutes)

### Prerequisites
- Python 3.11+
- Node.js 18+
- Git

### 1. Backend Setup

```bash
# Run the setup script
chmod +x start.sh
./start.sh

# In the same terminal, start the backend
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

The backend will:
- Auto-create SQLite database (`codelens.db`)
- Auto-create all tables on first run
- Serve API at `http://localhost:8000`
- Show interactive docs at `http://localhost:8000/docs`

### 2. Frontend Setup (new terminal)

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000` in your browser.

### 3. Configure AI (Optional but Recommended)

Edit `backend/.env` and add your OpenAI API key:

```
OPENAI_API_KEY=sk-your-key-here
```

Without this, the app works but AI-generated content falls back to templates.

---

## 🏗️ Architecture

### Backend (Python/FastAPI)
| Layer | Purpose |
|-------|---------|
| `app/core/` | Config, database, security, exceptions |
| `app/models/` | SQLAlchemy ORM models |
| `app/schemas/` | Pydantic request/response validation |
| `app/repositories/` | Data access layer |
| `app/services/` | Business logic |
| `app/api/v1/` | FastAPI HTTP routes |
| `app/repo_engine/` | Language detection, AST parsing, dependency graphs |
| `app/ai/` | LLM provider abstraction + prompt builder |
| `app/tasks/` | Background analysis jobs |

### Frontend (Next.js 14)
| Path | Purpose |
|------|---------|
| `app/page.tsx` | Landing page |
| `app/login/` | Authentication |
| `app/dashboard/` | Main app shell |
| `app/dashboard/repos/` | Repository upload/management |
| `app/dashboard/learn/` | Learning path & lessons |
| `lib/api.ts` | API client with JWT interceptor |
| `store/authStore.ts` | Zustand auth state |

---

## 🔑 API Endpoints

### Authentication
- `POST /api/v1/auth/register` — Create account
- `POST /api/v1/auth/login` — Get JWT token
- `GET /api/v1/auth/me` — Current user

### Repositories
- `POST /api/v1/repositories/github` — Clone from GitHub
- `POST /api/v1/repositories/upload` — Upload ZIP
- `GET /api/v1/repositories` — List your repos
- `DELETE /api/v1/repositories/{id}` — Delete repo

### Learning
- `POST /api/v1/learning/roadmap/{repo_id}` — Generate curriculum
- `GET /api/v1/learning/lessons/{repo_id}` — List lessons
- `GET /api/v1/learning/lessons/detail/{id}` — Get lesson
- `GET /api/v1/learning/quiz/{lesson_id}` — Get quiz
- `POST /api/v1/learning/quiz/{id}/submit` — Submit answers
- `GET /api/v1/learning/challenge/{id}` — Get challenge
- `POST /api/v1/learning/challenge/{id}/submit` — Submit code
- `POST /api/v1/learning/hint` — Get hint
- `GET /api/v1/learning/progress/{repo_id}` — Track progress

---

## 🐘 Switch to PostgreSQL (Production)

The quick-start uses SQLite. For production:

1. Install PostgreSQL
2. Update `backend/.env`:
   ```
   DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/codelens
   ```
3. Run migrations:
   ```bash
   cd backend
   alembic upgrade head
   ```

---

## 📁 Project Structure

```
codelens/
├── backend/
│   ├── app/
│   │   ├── core/          # Config, DB, security
│   │   ├── models/        # ORM models
│   │   ├── schemas/       # Pydantic models
│   │   ├── repositories/  # Data access
│   │   ├── services/      # Business logic
│   │   ├── api/v1/        # HTTP routes
│   │   ├── repo_engine/   # Repository intelligence
│   │   ├── ai/            # LLM integration
│   │   ├── tasks/         # Background jobs
│   │   └── main.py        # FastAPI app
│   ├── alembic/           # Database migrations
│   └── .env               # Environment config
├── frontend/
│   ├── app/               # Next.js app router
│   ├── components/        # React components
│   ├── lib/               # API client, utils
│   ├── store/             # Zustand stores
│   └── types/             # TypeScript types
├── pyproject.toml         # Python dependencies
└── start.sh               # Quick-start script
```

---

## 🧪 Testing Without OpenAI

The app works without an OpenAI key:
- Repository analysis (language detection, AST parsing, graphs) runs locally
- AI-generated content falls back to basic templates
- You can still upload repos, see analysis results, and navigate the UI

To see full AI-generated lessons/quizzes/challenges, add your `OPENAI_API_KEY`.

---

Built with FastAPI, Next.js, SQLAlchemy 2.0, Tree-sitter, and OpenAI.
