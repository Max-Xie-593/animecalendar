# AnimeCalendar v2.0

**AnimeCalendar** is a modern, responsive web application that reimagines how you interact with anime schedules. By integrating with the MyAnimeList API v2, it transforms standard seasonal charts and your personal watch lists into beautiful, easy-to-read weekly schedules and interactive calendars.

---

## Features

- **Seasonal Browser**: View the airing schedule for any season (Winter, Spring, Summer, Fall) and year.
- **Personalized Schedules**: Log in with your MyAnimeList account (OAuth2 PKCE) to generate tailored schedules for your **"Watching"** and **"Plan to Watch"** lists.
- **Three Modern Views**:
  - **Weekly Calendar**: Interactive 7-day grid with hour markers, side-by-side collision handling, and a live glowing time marker.
  - **Weekly Schedule**: Clean chronological vertical feed grouped by day.
  - **Horizontal Timeline**: Side-scrolling panoramic 7-day timeline.
- **Automatic & Custom Timezone Conversion**: Automatically converts Japan Standard Time (JST) airtimes to your local browser timezone, with an instant dropdown switcher.
- **High-Resolution Wallpaper Export**: Download your customized schedule as a high-quality PNG image using `html-to-image`.
- **Modern Dark-Mode Aesthetic**: Glassmorphic frosted-glass panels, smooth seasonal background transitions, and 4-tier color-coded rating badges (Emerald Green $\ge$ 8.0, Amber Yellow $\ge$ 6.0, Rose Red < 6.0, Sky Blue for upcoming/unrated).

---

## Tech Stack

- **Frontend**: Vite, React 18, TypeScript, Tailwind CSS, Lucide Icons, `html-to-image`
- **Backend**: FastAPI (Python 3.10+), Uvicorn, HTTPX (async client), Pydantic v2
- **External API**: MyAnimeList API v2
- **Deployment**: Unified Vercel Serverless Monorepo

---

## Project Structure

```text
AnimeCalendar/
├── backend/                      # FastAPI Python microservice
│   ├── main.py                   # FastAPI app entry point & routes
│   ├── models/schemas.py         # Pydantic schemas (AnimeShow, ScheduleResponse, etc.)
│   ├── services/
│   │   ├── mal_service.py        # Asynchronous MAL API client & timezone converter
│   │   └── layout_service.py     # Collision math & calendar clustering algorithm
│   ├── tests/                    # Pytest test suite (all passing)
│   └── requirements.txt          # Python dependencies
│
├── frontend/                     # Vite + React + TypeScript + Tailwind CSS
│   ├── src/
│   │   ├── components/
│   │   │   ├── calendar/         # WeeklyCalendar, WeeklySchedule, HorizontalTimeline
│   │   │   ├── cards/            # AnimeCard (rating badges, cover art, synopsis modal)
│   │   │   ├── layout/           # Header, SeasonalBackground
│   │   │   ├── ui/               # Reusable Button, Badge, Modal
│   │   │   └── common/           # ExportImageModal
│   │   ├── services/api.ts       # Frontend API client calling FastAPI endpoints
│   │   ├── types/anime.ts        # TypeScript data definitions
│   │   ├── App.tsx               # Main application container
│   │   └── main.tsx              # React DOM entry
│   ├── public/images/            # Seasonal wallpapers (winter, spring, summer, fall)
│   └── package.json
│
├── api/index.py                  # Vercel serverless entrypoint
├── vercel.json                   # Unified deployment configuration
└── README.md
```

---

## Getting Started Locally

### 1. Backend Setup

1. Open a terminal in the `backend/` directory:

   *Using Pipenv:*
   ```bash
   cd backend
   pipenv sync --dev
   pipenv run uvicorn main:app --reload --port 8000
   ```

   *Or using standard pip:*
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn main:app --reload --port 8000
   ```
   API and interactive Swagger docs will be live at `http://127.0.0.1:8000/docs`.

### 2. Frontend Setup

1. Open a new terminal in the `frontend/` directory:
   ```bash
   cd frontend
   npm install
   ```

2. Run the Vite development server:
   ```bash
   npm run dev
   ```
   Open `http://localhost:5173/` in your browser. All API requests to `/api/*` are automatically proxied to the FastAPI server at `:8000`.

---

## Running Tests

Run backend unit tests with pytest:
```bash
python -m pytest backend/tests -v
```

Run frontend typecheck and production build:
```bash
cd frontend && npm run build
```
