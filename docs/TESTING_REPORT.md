# Testing Report — Smart-City Monitoring

## Backend & Integration Tests (`pytest`)
Executed via `python -m pytest -v` in `backend/`:
- **Test File:** `backend/tests/test_api.py::test_full_api_suite`
- **Result:** `PASSED` (1 passed in 15.30s)
- **Verified Endpoints & Logic:**
  - `/api/v1/health`: Healthy, 5 demonstration areas loaded
  - `/api/v1/overview`: Traffic, Utilities, Safety aggregates + `is_synthetic=True` flag
  - `/api/v1/traffic/records`, `/api/v1/utilities/anomalies`, `/api/v1/safety/records`
  - `/api/v1/intelligence/correlation`: 3-pair Pearson correlation & p-value calculation
  - `/api/v1/ai/predictions`: Ridge Regression forecasts for Traffic (6h) and Utilities (8 intervals)
  - `/api/v1/alerts`, `/api/v1/jobs/status`, `/api/v1/reports/generate`

## Frontend TypeScript Check
Executed via `npx tsc --noEmit` (part of `npm run build`):
- **Result:** `0` TypeScript errors.
- **Note:** `vite build` native `rollup.win32-x64-msvc.node` binary was blocked by local Windows Smart App Control policy on this machine; `npm run dev` / cloud Linux builds are unaffected.
