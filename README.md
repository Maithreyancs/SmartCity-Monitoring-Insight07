# Smart City Monitoring

**Project Type:** Cloud-Based Smart City Monitoring Application  
**Project Developer:** MAITHREYAN M.

**Live Deployment URLs:**

| Access Type                                     | URL                                                             |
| ----------------------------------------------- | --------------------------------------------------------------- |
| AWS Deployment Project Link – Open in Laptop    | http://ec2-32-236-225-155.ap-southeast-2.compute.amazonaws.com/ |
| Primary Live Deployment URL                     | http://smartcity-monitoring.duckdns.org                         |
| AWS Public IP – Direct Access (Mobile & Laptop) | http://32.236.225.155                                           |

---

## 1. Project Introduction & Overview

**Smart City Monitoring** is a full-stack, cloud-based urban intelligence platform designed to monitor and manage city infrastructure and services. It unifies **Traffic Intelligence**, **Utilities Monitoring**, and **Public Safety** into a single web platform, backed by **AI/ML forecasting**, an **AI Chatbot (RAG + Agentic Reporting)**, and **S3-primary cloud storage with SQLite fallback**.

### Problem Statement

Urban municipalities often track traffic congestion, smart-meter electricity consumption, and public safety incidents in disconnected silos, making cross-domain visibility, historical trend analysis, and rapid reporting difficult.

### Objectives

- Centralize Traffic, Utilities, and Public Safety records into one unified web dashboard.
- Provide interactive data visualization, filtering, and new-record submission across all three domains.
- Forecast short-term Traffic and Utilities trends (`1`, `2`, `3`, `7` days) using historical data and Ridge Regression.
- Enable natural-language querying and incident/dataset reporting via an AI Chatbot.
- Deploy the full-stack application on **AWS EC2 (Ubuntu)** behind **Nginx** with **DuckDNS**, **AWS IAM**, and **AWS CloudWatch**.

---

## 2. Features & Application Modules

The Smart City Monitoring platform consists of six major modules.

| Module | What It Actually Does (Verified from Source Code) | Data Source |

| **1. Dashboard** | Displays city-wide summary metrics, active alerts, and interactive Recharts visualizations across Traffic, Utilities, and Public Safety. | Seeded datasets (`datasets/*.json`) + live SQLite/S3 records |

| **2. Traffic Intelligence** | Lists traffic monitoring records (`TRF-001` to `TRF-010`) with vehicle count, average speed (km/h), traffic density (%), and congestion level (LOW, MEDIUM, HIGH). Includes a form to submit new traffic reports. | `datasets/traffic_records.json` + `/api/v1/traffic` |

| **3. Utilities Monitoring** | Tracks smart-meter electricity readings (`UTL-001` to `UTL-010`), including previous/current kWh, consumption difference, and level (LOW, NORMAL, HIGH). Includes a form to submit new utility reports. | `datasets/utilities_records.json` + `/api/v1/utilities` |

| **4. Public Safety** | Tracks public safety incidents (`INC-001` to `INC-005`) with local body, area, incident location, category, and severity (LOW, MEDIUM, HIGH). Includes a form to submit new safety reports. | `datasets/public_safety_incidents.json` + `/api/v1/safety` |

| **5. AI Predictions** | Runs scikit-learn Ridge Regression on historical Traffic and Utilities time-series (`Traffic History`, `Utilities History`) to forecast 1, 2, 3, or 7 days ahead. | `backend/app/services/ml_forecast.py` + `/api/v1/predict` |

| **6. AI Chatbot** | Connects to Groq's OpenAI-compatible API (`openai/gpt-oss-20b` via `http`) with RAG retrieval over stored Traffic, Utilities, and Safety records. Supports English, Tamil, and Tanglish queries, voice input, HTML table view, and dataset submission. | `backend/app/services/chatbot_service.py` + `/api/v1/chatbot` |

> **Note on Data:** Initial records are seeded from `datasets/*.json` at backend startup (`seed_all_datasets`). Background jobs (APScheduler, every 10 seconds) append simulated/updated readings to `TrafficHistory` and `UtilitiesHistory` for time-series charts and ML forecasting.

---

## 3. Technology Stack

| Layer              | Technology                              | Version / Details                                         |
| ------------------ | --------------------------------------- | --------------------------------------------------------- |
| **Frontend**       | React.js, TypeScript, Vite, HTML5, CSS3 | React `18.3.1`, TypeScript `5.7.2`, Vite `6.0.5`          |
| **UI & Charts**    | Tailwind CSS, Recharts, Lucide React    | Tailwind `3.4.17`, Recharts `2.15.0`, Lucide `0.468.0`    |
| **Backend**        | Python, FastAPI, Uvicorn                | Python `3.12`, FastAPI `0.115.6`, Uvicorn `0.34.0`        |
| **Database**       | SQLite (via SQLAlchemy)                 | SQLAlchemy `2.0.36`, `backend/smart_city.db`              |
| **ML & Data**      | scikit-learn, pandas, numpy, scipy      | `scikit-learn 1.6.1`, `pandas 2.2.3`                      |
| **Web Server**     | Nginx                                   | Serves React build (`/var/www/smartcity`) & reverse proxy |
| **Cloud Platform** | AWS (EC2, IAM, CloudWatch)              | Ubuntu EC2 instance                                       |
| **Domain / DNS**   | DuckDNS                                 | `smartcity-monitoring.duckdns.org`                        |
| **Cloud Storage**  | Amazon S3 via Floci S3 workflow (`boto3`)  | `boto3 1.44.11` with SQLite fallback                      |

---

## 4. System Architecture

        
================================================================================

                         +----------------------+
                         |     USER / BROWSER   |
                         +----------+-----------+
                                    |
                                    v
              +------------------------------------------+
              |             DUCKDNS SUBDOMAIN            |
              |    smartcity-monitoring.duckdns.org      |
              +-------------------+----------------------+
                                  |
                                  v
+---------------------+  +---------------------------+  +----------------------+
|      AWS IAM        |  |     UBUNTU EC2 INSTANCE   |  |    AWS CLOUDWATCH    |
|                     |  |                           |  |                      |
| SmartCity-EC2-S3-   |<>|       CLOUD SERVER        |<>| SmartCity-Monitoring |
| Role                |  |                           |  | -Dash                |
|                     |  |                           |  |                      |
| SmartCity-viewer    |  +-------------+-------------+  | CPU Utilization      |
+---------------------+                |                +----------------------+
                                       |
                                       v
                         +---------------------------+
                         |       NGINX WEB SERVER    |
                         +-------------+-------------+
                                       |
                       +---------------+---------------+
                       |                               |
                       v                               v
             +--------------------+          +----------------------+
             |    STATIC FILES    |          |    REVERSE PROXY     |
             |                    |          |                      |
             | /var/www/smartcity |          |      /api/v1/*       |
             +---------+----------+          +----------+-----------+
                       |                                |
                       v                                v
             +--------------------+          +----------------------+
             | REACT + TYPESCRIPT |          |    FASTAPI BACKEND   |
             |                    |          |                      |
             |     FRONTEND       |          |      PORT 8000       |
             +---------+----------+          +----------+-----------+
                       |                                |
                       v                                v
             +--------------------+          +----------------------+
             |     AMAZON S3      |<-------->|       FLOCI S3       |
             |                    |          |                      |
             |    CLOUD STORAGE   |          |    BOTO3 CLIENT      |
             +--------------------+          +----------+-----------+
                       |                                |
                       |       S3 STORAGE +             |
                       +------- SQL FALLBACK -----------+
                                                        |
                                                        v
                                             +----------------------+
                                             |   SQLITE DATABASE    |
                                             |                      |
                                             |     smart_city.db    |
                                             +----------------------+


================================================================================
                    END OF SYSTEM ARCHITECTURE
================================================================================


---

## 5. AWS Cloud Implementation

### Amazon EC2 – Implemented

- **Ubuntu EC2 instance** launched and running the application.
- **Frontend:** Production React build (`frontend/dist/`) deployed under `/var/www/smartcity` and served by **Nginx**.
- **Backend:** Python **FastAPI** application configured to run on **port `8000`**.
- **Reverse Proxy:** **Nginx** routes `/api/v1/*` API requests from the frontend to the FastAPI backend on port `8000`.

### AWS IAM – Implemented

- **IAM Role:** `SmartCity-EC2-S3-Role` (attached for EC2 access management).
- **IAM User:** `SmartCity-viewer` with the AWS-managed **`ReadOnlyAccess`** policy attached for read-only console/resource inspection.

### AWS CloudWatch – Configured

- **Dashboard:** `SmartCity-Monitoring-Dashboard`
- **Metric:** EC2 `CPU Utilization` selected for basic infrastructure monitoring.

---

## 6. Domain & DNS Configuration (DuckDNS)

- **Subdomain:** `smartcity-monitoring.duckdns.org`
- **Public URL:** `http://smartcity-monitoring.duckdns.org`
- **Configuration:** The DuckDNS subdomain is mapped to the Ubuntu EC2 instance's public IPv4 address so users can access the deployed application via a memorable hostname over HTTP.
- _(HTTPS/SSL, Route 53, and custom paid domains are not configured in this deployment.)_

---

## 7. Floci S3 and Amazon S3 Integration

- **Role in Project:** The backend (`backend/app/services/s3_storage.py`) uses `boto3` to store and retrieve Traffic, Utilities, and Public Safety datasets in S3-compatible object storage through the existing **Floci S3** workflow, while keeping **SQLite (`smart_city.db`)** as an automatic fallback when S3 is unavailable.
- **Separation from EC2:** Floci S3 S3 integration is part of the application's data-storage layer and operates independently of the EC2/Nginx hosting setup.

---

## 8. Actual Project Folder Structure

```text
SmartCity-Monitoring/
├── .gitignore
├── README.md
├── backend/
│   ├── .env.example
│   ├── .env.ec2.example
│   ├── requirements.txt
│   ├── smart_city.db
│   ├── app/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── domain.py
│   │   ├── routers/
│   │   │   └── api.py
│   │   └── services/
│   │       ├── ai_engine.py
│   │       ├── alert_service.py
│   │       ├── chatbot_service.py
│   │       ├── ingestion.py
│   │       ├── intelligence.py
│   │       ├── ml_forecast.py
│   │       ├── s3_storage.py
│   │       ├── safety_service.py
│   │       ├── scheduler.py
│   │       ├── traffic_service.py
│   │       └── utilities_service.py
│   └── tests/
│       └── test_api.py
├── datasets/
│   ├── public_safety_incidents.json
│   ├── traffic_records.json
│   └── utilities_records.json
├── docs/
│   ├── API_DOCUMENTATION.md
│   ├── DEPLOYMENT_GUIDE.md
│   └── TESTING_REPORT.md
└── frontend/
    ├── .env.example
    ├── .env.ec2.example
    ├── index.html
    ├── package.json
    ├── package-lock.json
    ├── postcss.config.js
    ├── tailwind.config.js
    ├── tsconfig.json
    ├── vite.config.ts
    └── src/
        ├── App.tsx
        ├── index.css
        ├── main.tsx
        ├── vite-env.d.ts
        └── services/
            └── api.ts
```

---

## 9. Local Installation & Execution

### Prerequisites

- **Python 3.12+** and `pip`
- **Node.js (LTS)** and `npm`

### 1. Backend Setup

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python -m uvicorn app.main:app --reload --port 8000
```

API docs: `http://127.0.0.1:8000/docs`

### 2. Frontend Setup

```powershell
cd frontend
npm install
copy .env.example .env
npm run dev
```

Dashboard: `http://localhost:5173`

### 3. Production Build (Frontend)

```powershell
cd frontend
npm run build
```

### 4. Run Tests

```powershell
cd backend
python -m pytest -v
```

---

## 10. AWS EC2 Deployment Procedure (Ubuntu)

1. **Launch & Connect:** Launch an Ubuntu EC2 instance with inbound ports `22` (SSH) and `80` (HTTP) open, then connect via SSH.
2. **Install Dependencies:** Install Python 3, `pip`, Node.js, `npm`, and `nginx`.
3. **Deploy Backend (Port 8000):**
   ```bash
   cd ~/SmartCity-Monitoring/backend
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
4. **Build & Deploy Frontend:**
   ```bash
   cd ~/SmartCity-Monitoring/frontend
   npm install
   npm run build
   sudo mkdir -p /var/www/smartcity
   sudo cp -r dist/* /var/www/smartcity/
   ```
5. **Configure Nginx Reverse Proxy:** Serve `/var/www/smartcity` on port `80` and proxy `/api/` requests to `http://127.0.0.1:8000`.
6. **Configure DuckDNS:** Point `smartcity-monitoring.duckdns.org` to the EC2 public IPv4 address.
7. **Access Application:** Open `http://smartcity-monitoring.duckdns.org` in a browser.

---

## 11. Database & API Documentation

- **SQLite Tables (`backend/app/models/domain.py`):** `TrafficRecord`, `TrafficHistory`, `UtilitiesRecord`, `UtilitiesHistory`, `PublicSafetyIncident`, `Alert`, `JobRun`.
- **Key Endpoints (`backend/app/routers/api.py`):**
  - `GET /api/v1/health` — Service health & record counts
  - `GET /api/v1/overview` — city-wide summary
  - `GET/POST /api/v1/traffic` — Traffic records
  - `GET/POST /api/v1/utilities` — Utilities smart-meter records
  - `GET/POST /api/v1/safety` — Public safety incidents
  - `GET /api/v1/ml/history` & `POST /api/v1/ml/predict` — Historical series & Ridge Regression forecasts
  - `POST /api/v1/chatbot` & `POST /api/v1/chatbot/dataset` — AI Chatbot & dataset submission

---

## 12. Security Considerations

- Environment variables (`.env`) store `AI_API_KEY`, `SECRET_KEY`, and storage settings; `.env` is excluded from Git and deployment archives.
- CORS origins are restricted via `ALLOWED_ORIGINS` in `backend/app/config.py`.
- IAM follows least-privilege separation (`SmartCity-viewer` uses `ReadOnlyAccess`; `SmartCity-EC2-S3-Role` is used for EC2).

---

## 13. Learning Outcomes

- Deploying a full-stack React + FastAPI application on **AWS EC2 (Ubuntu)**.
- Configuring **Nginx** for static frontend hosting (`/var/www/smartcity`) and reverse proxying to FastAPI (`port 8000`).
- Managing **AWS IAM** roles and read-only users (`SmartCity-EC2-S3-Role`, `SmartCity-viewer`).
- Monitoring EC2 `CPUUtilization` with **AWS CloudWatch** (`SmartCity-Monitoring-Dashboard`).
- Mapping a public domain using **DuckDNS** (`smartcity-monitoring.duckdns.org`).
- Integrating **Floci S3 + Amazon S3** (`boto3`) with **SQLite** fallback.

---

## 14. Future Enhancements

- Enable HTTPS/SSL using Let's Encrypt (Certbot) on Nginx.
- Migrate to a custom VPC, Route 53, and AWS SNS for automated alerting.
- Run FastAPI and Nginx under `systemd` with automated health checks.

---

## 15. Author

**MAITHREYAN M** — Smart City Monitoring


