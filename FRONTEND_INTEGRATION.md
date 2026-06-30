# Frontend ↔ Backend Integration

## Ports

| Service  | URL                         |
|----------|-----------------------------|
| Backend  | http://localhost:8000       |
| Frontend | http://localhost:5173       |
| API docs | http://localhost:8000/docs  |

## Start both servers

**Terminal 1 — Backend**

```bash
cd /home/stark/Projects/diagnostic-swarm
source venv/bin/activate
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Terminal 2 — Frontend**

```bash
cd /home/stark/Projects/diagnostic-swarm/frontend
npm install
npm run dev
```

Login: `admin@123` / `123456`

## Verified API endpoints (discovered from backend)

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/health` | Health check |
| POST | `/auth/login` | JWT login |
| GET | `/auth/me` | Current user |
| GET/POST/PUT/DELETE | `/machines` | Machine CRUD |
| POST | `/diagnose/start` | Start async diagnosis job |
| GET | `/diagnose/{id}/status` | Poll agent progress (**polling fallback — no SSE yet**) |
| GET | `/diagnose/{id}` | Fetch diagnosis result |
| POST | `/diagnose` | Sync diagnosis (legacy) |
| POST | `/upload-manual` | PDF manual upload |
| POST | `/upload-image?machine_id=` | Image upload + analysis stub |
| POST | `/upload-video` | Video upload |
| GET | `/alerts`, `/activities`, `/companies`, `/users` | Platform data |

## Environment

Copy `frontend/.env`:

```
VITE_API_BASE_URL=http://localhost:8000
```

## Architecture

- `src/services/http.js` — axios instance + auth interceptors
- `src/services/*Service.js` — one file per resource
- `src/services/api.js` — barrel re-exports (pages import from here)
- `storage.js` — **deprecated**; no longer used by `api.js`

## Notes

- **Diagnosis streaming** uses polling `GET /diagnose/{id}/status` every 1.5s. True SSE was not present in the backend; supervisor now emits real agent progress callbacks during execution.
- **Dashboard analytics trends** still use `mockData.js` until backend analytics routes exist.
- **Reports list** returns empty until a list endpoint is added; PDF generation uses `POST /api/report/generate`.
