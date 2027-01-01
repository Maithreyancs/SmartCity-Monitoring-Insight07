# Cloud Deployment Guide — Smart-City Monitoring

## Recommended Architecture
- **Frontend:** Vercel or Netlify (Free tier for Vite/React static builds)
- **Backend + Scheduler + Database:** Render (Web Service + Managed PostgreSQL) or Railway

## Environment Variables
### Backend
- `DATABASE_URL`: PostgreSQL connection string (e.g., `postgresql://user:pass@host:5432/dbname`)
- `ALLOWED_ORIGINS`: Comma-separated frontend URLs (e.g., `https://your-app.vercel.app`)
- `SECRET_KEY`: Strong random secret
- `SCHEDULER_ENABLED`: `true`

### Frontend
- `VITE_API_BASE_URL`: `https://your-backend.onrender.com/api/v1`

## Start & Build Commands
- **Backend Build:** `pip install -r backend/requirements.txt`
- **Backend Start:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Frontend Build:** `npm install && npm run build` (output: `dist/`)

> **Note:** Render's free Web Service spins down after 15 minutes of inactivity, which pauses the in-process APScheduler. Use a paid always-on instance (e.g. Render Starter \$7/mo) or Railway for uninterrupted 15-minute background jobs.
