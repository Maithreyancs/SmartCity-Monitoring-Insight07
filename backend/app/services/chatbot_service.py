import json
import httpx
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.config import settings
from app.models.domain import TrafficRecord, UtilitiesRecord, PublicSafetyIncident

_http_client = httpx.Client(timeout=18.0)


def _serialize_traffic(rows):
    return [
        {
            "traffic_id": r.traffic_id,
            "local_body": r.local_body,
            "local_body_type": r.local_body_type,
            "local_area": r.local_area,
            "road_name": r.road_name,
            "vehicle_count": r.vehicle_count,
            "avg_speed_kmh": r.avg_speed_kmh,
            "traffic_density": r.traffic_density,
            "congestion_level": r.congestion_level,
        }
        for r in rows
    ]


def _serialize_utilities(rows):
    return [
        {
            "utility_id": u.utility_id,
            "local_body": u.local_body,
            "local_area": u.local_area,
            "monitoring_location": u.monitoring_location,
            "meter_id": u.meter_id,
            "previous_reading_kwh": u.previous_reading_kwh,
            "current_reading_kwh": u.current_reading_kwh,
            "consumption_diff_kwh": u.consumption_diff_kwh,
            "consumption_level": u.consumption_level,
        }
        for u in rows
    ]


def _serialize_safety(rows):
    return [
        {
            "incident_id": s.incident_id,
            "local_body": s.local_body,
            "local_area": s.local_area,
            "incident_location": s.incident_location,
            "incident_category": s.incident_category,
            "severity": s.severity,
            "incident_status": s.incident_status,
        }
        for s in rows
    ]


def retrieve_rag_context(db: Session, query_filter: dict | None = None):
    q_filter = query_filter or {}
    domain = (q_filter.get("domain") or "all").lower()
    local_body = q_filter.get("local_body")
    level = q_filter.get("level")

    tq = db.query(TrafficRecord).order_by(text("rowid ASC"))
    uq = db.query(UtilitiesRecord).order_by(text("rowid ASC"))
    sq = db.query(PublicSafetyIncident).order_by(text("rowid ASC"))

    if local_body:
        tq = tq.filter(TrafficRecord.local_body.ilike(f"%{local_body}%"))
        uq = uq.filter(UtilitiesRecord.local_body.ilike(f"%{local_body}%"))
        sq = sq.filter(PublicSafetyIncident.local_body.ilike(f"%{local_body}%"))

    if level:
        tq = tq.filter(TrafficRecord.congestion_level.ilike(f"%{level}%"))
        uq = uq.filter(UtilitiesRecord.consumption_level.ilike(f"%{level}%"))
        sq = sq.filter(PublicSafetyIncident.severity.ilike(f"%{level}%"))

    t_rows = _serialize_traffic(tq.all()) if domain in ("all", "traffic") else []
    u_rows = _serialize_utilities(uq.all()) if domain in ("all", "utilities") else []
    s_rows = _serialize_safety(sq.all()) if domain in ("all", "safety") else []

    return {
        "traffic": t_rows,
        "utilities": u_rows,
        "safety": s_rows,
    }


def _needs_rag(message: str) -> bool:
    greetings = {"hi", "hello", "hey", "vanakkam", "good morning", "good evening", "good afternoon", "thanks", "thank you", "ok", "okay"}
    cleaned = message.strip().lower().rstrip("!.?")
    if cleaned in greetings:
        return False
    return True


def process_chat_message(db: Session, message: str, history: list[dict] | None = None):
    if not settings.AI_API_KEY:
        return {
            "reply": "AI_API_KEY is not configured in backend/.env.",
            "intent": "error",
            "department": None,
            "show_html_view": False,
            "retrieved_domain": None,
            "retrieved_records": [],
            "report_preview": None,
        }

    rag_section = ""
    if _needs_rag(message):
        all_data = retrieve_rag_context(db)
        rag_section = (
            f"\nLive database records (use ONLY these when answering data questions; never invent records):\n"
            f"- Traffic ({len(all_data['traffic'])}): {json.dumps(all_data['traffic'][:12])}\n"
            f"- Utilities ({len(all_data['utilities'])}): {json.dumps(all_data['utilities'][:12])}\n"
            f"- Public Safety ({len(all_data['safety'])}): {json.dumps(all_data['safety'][:10])}\n"
        )

    system_prompt = f"""You are the Smart-City-Monitoring AI Assistant.
Language rule: Respond in English by default. Strictly match the user's input language (Tamil -> Tamil, Tanglish -> Tanglish, English -> English). Never mix languages.
{rag_section}
Respond ONLY with a valid JSON object (no markdown) matching this structure:
{{
  "reply": "<your direct, helpful answer to the user>",
  "intent": "query" | "report" | "dataset_upload" | "clarify" | "hide_data" | "chat",
  "department": "Traffic" | "Utilities" | "Public Safety" | null,
  "show_html_view": true | false,
  "query_filter": {{
    "domain": "traffic" | "utilities" | "safety" | "all",
    "local_body": null or string,
    "level": null or string
  }},
  "report_preview": null or {{
    "department": "Traffic" | "Utilities" | "Public Safety",
    "data": {{ ... }}
  }},
  "dataset_preview": null or {{
    "department": "Traffic" | "Utilities" | "Public Safety",
    "records": [ {{ ... }} ]
  }}
}}

Intent rules:
- For greetings (e.g. "hi", "hello"), set intent="chat", show_html_view=false, reply="Hello! How can I help you?".
- For general/technical questions, answer directly with intent="chat", show_html_view=false.
- For data requests (e.g. "Show all Traffic Data", "Show High Traffic", "Show Uthukuli records"), set intent="query", show_html_view=true, and set query_filter accurately.
- For "Hide data", set intent="hide_data", show_html_view=false.
- For multi-record dataset submissions (JSON, CSV, or structured list of records to add to Traffic, Utilities, or Public Safety), set intent="dataset_upload", populate dataset_preview with the parsed records array using the department's exact keys, and ask the user to confirm adding them.
- For single issue reports (e.g. "Uthukuli-la road accident nadanthirukku", "heavy traffic near Udumalpet", "Palladam electricity problem"), classify department, extract fields, set intent="report", and populate report_preview:
  - Public Safety data keys: {{"incident_id": "INC-USR-1", "local_body": "...", "local_body_type": "Municipality", "local_area": "...", "incident_location": "...", "incident_category": "...", "severity": "MEDIUM", "incident_status": "Reported"}}
  - Traffic data keys: {{"traffic_id": "TRF-USR-1", "local_body": "...", "local_body_type": "Municipality", "local_area": "...", "road_name": "...", "vehicle_count": 0, "avg_speed_kmh": 0, "traffic_density": 0, "congestion_level": "HIGH"}}
  - Utilities data keys: {{"utility_id": "UTL-USR-1", "local_body": "...", "local_area": "...", "monitoring_location": "...", "meter_id": "MTR-USR-1", "previous_reading_kwh": 0, "current_reading_kwh": 0, "consumption_diff_kwh": 0, "consumption_level": "HIGH"}}"""

    messages = [{"role": "system", "content": system_prompt}]
    for h in (history or [])[-6:]:
        messages.append({"role": h.get("role", "user"), "content": h.get("content", "")})
    messages.append({"role": "user", "content": message})

    try:
        resp = _http_client.post(
            f"{settings.AI_BASE_URL}/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.AI_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": settings.AI_MODEL,
                "messages": messages,
                "temperature": 0.2,
                "max_tokens": 800,
                "response_format": {"type": "json_object"},
            },
        )
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"].strip()
        if content.startswith("```"):
            content = content.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
        parsed = json.loads(content)
    except Exception as exc:
        return {
            "reply": f"AI service error: {str(exc)}",
            "intent": "error",
            "department": None,
            "show_html_view": False,
            "retrieved_domain": None,
            "retrieved_records": [],
            "report_preview": None,
        }

    retrieved_records = []
    retrieved_domain = None
    if parsed.get("show_html_view"):
        qf = parsed.get("query_filter") or {}
        dom = (qf.get("domain") or "traffic").lower()
        rag = retrieve_rag_context(db, qf)
        if dom == "traffic":
            retrieved_records = rag["traffic"]
            retrieved_domain = "Traffic Intelligence"
        elif dom == "utilities":
            retrieved_records = rag["utilities"]
            retrieved_domain = "Utilities Intelligence"
        elif dom == "safety":
            retrieved_records = rag["safety"]
            retrieved_domain = "Public Safety"
        else:
            retrieved_records = rag["traffic"] + rag["utilities"] + rag["safety"]
            retrieved_domain = "All Departments"

    return {
        "reply": parsed.get("reply", ""),
        "intent": parsed.get("intent", "chat"),
        "department": parsed.get("department"),
        "show_html_view": bool(parsed.get("show_html_view", False)),
        "retrieved_domain": retrieved_domain,
        "retrieved_records": retrieved_records,
        "report_preview": parsed.get("report_preview"),
        "dataset_preview": parsed.get("dataset_preview"),
    }
