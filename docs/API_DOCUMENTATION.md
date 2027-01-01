# API Documentation — Smart-City Monitoring

Base URL: `/api/v1`

- `GET /health` — Service health & loaded area count
- `GET /areas` — List of demonstration urban areas
- `GET /overview?area_id=ALL` — Combined KPIs, trends, active alerts, latest job status
- `GET /traffic/summary?area_id=ALL` — Traffic aggregates, road analytics, daily trends
- `GET /traffic/records?area_id=ALL&search=` — Filtered CCTV traffic records
- `GET /utilities/summary?area_id=ALL` — Smart meter totals, area usage, daily trends
- `GET /utilities/records?area_id=ALL&search=` — Filtered 15-min smart meter readings
- `GET /utilities/anomalies?area_id=ALL` — Z-score consumption spikes
- `GET /safety/summary?area_id=ALL` — Anonymized incident & gunshot counts
- `GET /safety/records?area_id=ALL&search=` — Filtered emergency call logs
- `GET /intelligence/correlation?area_id=AREA-01` — Cross-domain Pearson correlation & evidence
- `GET /ai/predictions?area_id=AREA-01` — Traffic & Utilities ML forecasts
- `GET /alerts` & `POST /alerts/{id}/resolve` — Alert management
- `GET /jobs/status` & `POST /jobs/run` — Background scheduler status & manual trigger
- `POST /data/upload` — CSV/JSON ingestion (`domain`, `file`)
- `GET /reports/generate?area_id=AREA-01` — Full JSON intelligence report
