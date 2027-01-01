from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func, text
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.chatbot_service import process_chat_message
from app.services.ml_forecast import get_ml_history, run_ml_forecast
from app.services.s3_storage import sync_all_to_s3
from app.models.domain import (
    TrafficRecord,
    TrafficHistory,
    UtilitiesRecord,
    PublicSafetyIncident,
    JobRun,
)

router = APIRouter(prefix="/api/v1")


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    t_count = db.query(TrafficRecord).count()
    u_count = db.query(UtilitiesRecord).count()
    s_count = db.query(PublicSafetyIncident).count()
    return {
        "status": "healthy",
        "district": "Tiruppur",
        "state": "Tamil Nadu",
        "counts": {
            "traffic": t_count,
            "utilities": u_count,
            "public_safety": s_count,
            "total": t_count + u_count + s_count,
        },
        "timestamp": datetime.utcnow().isoformat(),
    }


@router.get("/overview")
def get_overview(db: Session = Depends(get_db)):
    traffic = db.query(TrafficRecord).all()
    utilities = db.query(UtilitiesRecord).all()
    safety = db.query(PublicSafetyIncident).all()
    latest_job = db.query(JobRun).order_by(JobRun.last_run_at.desc()).first()

    total_vehicles = sum(r.vehicle_count for r in traffic)
    avg_speed = round(sum(r.avg_speed_kmh for r in traffic) / len(traffic), 1) if traffic else 0.0
    high_congestion = sum(1 for r in traffic if r.congestion_level == "HIGH")

    total_kwh_diff = round(sum(u.consumption_diff_kwh for u in utilities), 2)
    high_usage = sum(1 for u in utilities if u.consumption_level == "HIGH")
    normal_usage = sum(1 for u in utilities if u.consumption_level == "NORMAL")
    low_usage = sum(1 for u in utilities if u.consumption_level == "LOW")

    return {
        "district": "Tiruppur",
        "state": "Tamil Nadu",
        "traffic": {
            "total_locations": len(traffic),
            "total_vehicles": total_vehicles,
            "avg_speed_kmh": avg_speed,
            "high_congestion_count": high_congestion,
        },
        "utilities": {
            "total_locations": len(utilities),
            "total_interval_kwh": total_kwh_diff,
            "high_count": high_usage,
            "normal_count": normal_usage,
            "low_count": low_usage,
        },
        "public_safety": {
            "total_incidents": len(safety),
            "high_severity_count": sum(1 for s in safety if s.severity == "HIGH"),
        },
        "latest_job": {
            "job_name": latest_job.job_name,
            "status": latest_job.status,
            "last_run_at": latest_job.last_run_at.isoformat(),
            "details": latest_job.details,
        }
        if latest_job
        else None,
    }


@router.get("/traffic")
def get_traffic(local_body: Optional[str] = Query(None), db: Session = Depends(get_db)):
    q = db.query(TrafficRecord)
    if local_body and local_body != "ALL":
        q = q.filter(TrafficRecord.local_body == local_body)
    rows = q.order_by(text("rowid ASC")).all()
    return [
        {
            "traffic_id": r.traffic_id,
            "state": r.state,
            "district": r.district,
            "local_body": r.local_body,
            "local_body_type": r.local_body_type,
            "local_area": r.local_area,
            "road_name": r.road_name,
            "latitude": r.latitude,
            "longitude": r.longitude,
            "vehicle_count": r.vehicle_count,
            "avg_speed_kmh": r.avg_speed_kmh,
            "traffic_density": r.traffic_density,
            "congestion_level": r.congestion_level,
            "detection_timestamp": r.detection_timestamp.isoformat(),
            "data_source": r.data_source,
            "data_quality": r.data_quality,
            "data_status": r.data_status,
        }
        for r in rows
    ]


@router.get("/utilities")
def get_utilities(local_body: Optional[str] = Query(None), db: Session = Depends(get_db)):
    q = db.query(UtilitiesRecord)
    if local_body and local_body != "ALL":
        q = q.filter(UtilitiesRecord.local_body == local_body)
    rows = q.order_by(text("rowid ASC")).all()
    return [
        {
            "utility_id": u.utility_id,
            "state": u.state,
            "district": u.district,
            "local_body": u.local_body,
            "local_body_type": u.local_body_type,
            "local_area": u.local_area,
            "monitoring_location": u.monitoring_location,
            "meter_id": u.meter_id,
            "previous_reading_kwh": u.previous_reading_kwh,
            "current_reading_kwh": u.current_reading_kwh,
            "consumption_diff_kwh": u.consumption_diff_kwh,
            "energy_consumption_kw": u.energy_consumption_kw,
            "unit": u.unit,
            "consumption_level": u.consumption_level,
            "meter_status": u.meter_status,
            "reading_timestamp": u.reading_timestamp.isoformat(),
            "data_source": u.data_source,
            "data_quality": u.data_quality,
            "latitude": u.latitude,
            "longitude": u.longitude,
        }
        for u in rows
    ]


@router.get("/safety")
def get_safety(local_body: Optional[str] = Query(None), db: Session = Depends(get_db)):
    q = db.query(PublicSafetyIncident)
    if local_body and local_body != "ALL":
        q = q.filter(PublicSafetyIncident.local_body == local_body)
    rows = q.order_by(text("rowid ASC")).all()
    return [
        {
            "incident_id": s.incident_id,
            "state": s.state,
            "district": s.district,
            "local_body": s.local_body,
            "local_body_type": s.local_body_type,
            "local_area": s.local_area,
            "incident_location": s.incident_location,
            "road_or_landmark": s.road_or_landmark,
            "latitude": s.latitude,
            "longitude": s.longitude,
            "incident_category": s.incident_category,
            "incident_description": s.incident_description,
            "severity": s.severity,
            "incident_timestamp": s.incident_timestamp.isoformat(),
            "incident_status": s.incident_status,
            "data_source": s.data_source,
            "verification_status": s.verification_status,
            "data_label": s.data_label,
        }
        for s in rows
    ]


@router.get("/predictions")
def get_predictions(db: Session = Depends(get_db)):
    traffic = db.query(TrafficRecord).order_by(TrafficRecord.vehicle_count.desc()).limit(5).all()
    utilities = db.query(UtilitiesRecord).order_by(UtilitiesRecord.consumption_diff_kwh.desc()).limit(5).all()
    return {
        "traffic_predictions": [
            {
                "traffic_id": r.traffic_id,
                "local_body": r.local_body,
                "local_area": r.local_area,
                "road_name": r.road_name,
                "current_vehicles": r.vehicle_count,
                "predicted_next_window_vehicles": int(round(r.vehicle_count * 1.05)),
                "predicted_congestion": r.congestion_level,
                "limitation": "Short-term trend estimate from simulated 10s intervals.",
            }
            for r in traffic
        ],
        "utilities_predictions": [
            {
                "utility_id": u.utility_id,
                "local_body": u.local_body,
                "local_area": u.local_area,
                "monitoring_location": u.monitoring_location,
                "current_interval_kwh": u.consumption_diff_kwh,
                "predicted_next_15min_kwh": round(u.consumption_diff_kwh * 1.03, 2),
                "consumption_level": u.consumption_level,
                "limitation": "Based on current 15-min smart meter interval.",
            }
            for u in utilities
        ],
    }


@router.get("/jobs")
def get_jobs(db: Session = Depends(get_db)):
    runs = db.query(JobRun).order_by(JobRun.last_run_at.desc()).limit(10).all()
    return [
        {
            "job_name": j.job_name,
            "status": j.status,
            "last_run_at": j.last_run_at.isoformat(),
            "details": j.details,
        }
        for j in runs
    ]


class TrafficReportIn(BaseModel):
    traffic_id: str
    local_body: str
    local_body_type: str = "Municipality"
    local_area: str
    road_name: str
    vehicle_count: int
    avg_speed_kmh: float
    traffic_density: float
    congestion_level: str
    detection_timestamp: Optional[str] = None


class UtilitiesReportIn(BaseModel):
    utility_id: str
    local_body: str
    local_body_type: str = "Municipality"
    local_area: str
    monitoring_location: str
    meter_id: str
    previous_reading_kwh: float
    current_reading_kwh: float
    consumption_diff_kwh: float
    unit: str = "kWh"
    consumption_level: str
    reading_timestamp: Optional[str] = None


class SafetyReportIn(BaseModel):
    incident_id: str
    local_body: str
    local_body_type: str = "Municipality"
    local_area: str
    incident_location: str
    incident_category: str
    severity: str
    incident_status: str
    incident_timestamp: Optional[str] = None


@router.post("/traffic")
def create_traffic_report(payload: TrafficReportIn, db: Session = Depends(get_db)):
    if db.query(TrafficRecord).filter(TrafficRecord.traffic_id == payload.traffic_id).first():
        raise HTTPException(status_code=400, detail=f"Traffic ID '{payload.traffic_id}' already exists.")
    ts = datetime.fromisoformat(payload.detection_timestamp) if payload.detection_timestamp else datetime.utcnow()
    rec = TrafficRecord(
        traffic_id=payload.traffic_id,
        state="Tamil Nadu",
        district="Tiruppur",
        local_body=payload.local_body,
        local_body_type=payload.local_body_type,
        local_area=payload.local_area,
        road_name=payload.road_name,
        latitude=11.1085,
        longitude=77.3411,
        vehicle_count=payload.vehicle_count,
        avg_speed_kmh=payload.avg_speed_kmh,
        traffic_density=payload.traffic_density,
        congestion_level=payload.congestion_level,
        detection_timestamp=ts,
        data_source="USER SUBMITTED REPORT",
        data_quality="Manual Observation",
        data_status="ACTIVE",
    )
    db.add(rec)
    db.commit()
    return {"status": "Created", "traffic_id": rec.traffic_id}


@router.post("/utilities")
def create_utilities_report(payload: UtilitiesReportIn, db: Session = Depends(get_db)):
    if db.query(UtilitiesRecord).filter(UtilitiesRecord.utility_id == payload.utility_id).first():
        raise HTTPException(status_code=400, detail=f"Utility ID '{payload.utility_id}' already exists.")
    if db.query(UtilitiesRecord).filter(UtilitiesRecord.meter_id == payload.meter_id).first():
        raise HTTPException(status_code=400, detail=f"Meter ID '{payload.meter_id}' already exists.")
    ts = datetime.fromisoformat(payload.reading_timestamp) if payload.reading_timestamp else datetime.utcnow()
    rec = UtilitiesRecord(
        utility_id=payload.utility_id,
        state="Tamil Nadu",
        district="Tiruppur",
        local_body=payload.local_body,
        local_body_type=payload.local_body_type,
        local_area=payload.local_area,
        monitoring_location=payload.monitoring_location,
        meter_id=payload.meter_id,
        previous_reading_kwh=payload.previous_reading_kwh,
        current_reading_kwh=payload.current_reading_kwh,
        consumption_diff_kwh=payload.consumption_diff_kwh,
        energy_consumption_kw=round(payload.consumption_diff_kwh * 4.0, 1),
        unit=payload.unit,
        consumption_level=payload.consumption_level,
        meter_status="ONLINE",
        reading_timestamp=ts,
        data_source="USER SUBMITTED REPORT",
        data_quality="Manual Observation",
        latitude=11.1085,
        longitude=77.3411,
    )
    db.add(rec)
    db.commit()
    return {"status": "Created", "utility_id": rec.utility_id}


@router.post("/safety")
def create_safety_report(payload: SafetyReportIn, db: Session = Depends(get_db)):
    if db.query(PublicSafetyIncident).filter(PublicSafetyIncident.incident_id == payload.incident_id).first():
        raise HTTPException(status_code=400, detail=f"Incident ID '{payload.incident_id}' already exists.")
    ts = datetime.fromisoformat(payload.incident_timestamp) if payload.incident_timestamp else datetime.utcnow()
    rec = PublicSafetyIncident(
        incident_id=payload.incident_id,
        state="Tamil Nadu",
        district="Tiruppur",
        local_body=payload.local_body,
        local_body_type=payload.local_body_type,
        local_area=payload.local_area,
        incident_location=payload.incident_location,
        road_or_landmark=payload.incident_location,
        latitude=11.1085,
        longitude=77.3411,
        incident_category=payload.incident_category,
        incident_description=f"User-submitted {payload.incident_category} report at {payload.incident_location}.",
        severity=payload.severity,
        incident_timestamp=ts,
        incident_status=payload.incident_status,
        data_source="USER SUBMITTED REPORT",
        verification_status="Unverified User Report",
        data_label="USER SUBMITTED REPORT",
    )
    db.add(rec)
    db.commit()
    return {"status": "Created", "incident_id": rec.incident_id}


class ChatbotRequest(BaseModel):
    message: str
    history: list[dict] = []


@router.post("/chatbot")
def chatbot_endpoint(payload: ChatbotRequest, db: Session = Depends(get_db)):
    return process_chat_message(db, payload.message, payload.history)


class ChatbotDatasetIn(BaseModel):
    department: str
    records: list[dict]


@router.post("/chatbot/dataset")
def chatbot_dataset_insert(payload: ChatbotDatasetIn, db: Session = Depends(get_db)):
    inserted = 0
    skipped = 0
    now = datetime.utcnow()

    for r in payload.records:
        if payload.department == "Traffic":
            tid = str(r.get("traffic_id") or "").strip()
            if not tid or db.query(TrafficRecord).filter(TrafficRecord.traffic_id == tid).first():
                skipped += 1
                continue
            db.add(
                TrafficRecord(
                    traffic_id=tid,
                    state="Tamil Nadu",
                    district="Tiruppur",
                    local_body=str(r.get("local_body", "")),
                    local_body_type=str(r.get("local_body_type", "Municipality")),
                    local_area=str(r.get("local_area", "")),
                    road_name=str(r.get("road_name", "")),
                    latitude=float(r.get("latitude", 11.1085)),
                    longitude=float(r.get("longitude", 77.3411)),
                    vehicle_count=int(r.get("vehicle_count", 0)),
                    avg_speed_kmh=float(r.get("avg_speed_kmh", 0.0)),
                    traffic_density=float(r.get("traffic_density", 0.0)),
                    congestion_level=str(r.get("congestion_level", "LOW")),
                    detection_timestamp=now,
                    data_source="USER SUBMITTED DATASET",
                    data_quality="Manual Dataset",
                    data_status="ACTIVE",
                )
            )
            inserted += 1
        elif payload.department == "Utilities":
            uid = str(r.get("utility_id") or "").strip()
            mid = str(r.get("meter_id") or "").strip()
            if not uid or not mid or db.query(UtilitiesRecord).filter((UtilitiesRecord.utility_id == uid) | (UtilitiesRecord.meter_id == mid)).first():
                skipped += 1
                continue
            prev_kw = float(r.get("previous_reading_kwh", 0.0))
            curr_kw = float(r.get("current_reading_kwh", 0.0))
            diff_kw = float(r.get("consumption_diff_kwh", round(curr_kw - prev_kw, 2)))
            db.add(
                UtilitiesRecord(
                    utility_id=uid,
                    state="Tamil Nadu",
                    district="Tiruppur",
                    local_body=str(r.get("local_body", "")),
                    local_body_type=str(r.get("local_body_type", "Municipality")),
                    local_area=str(r.get("local_area", "")),
                    monitoring_location=str(r.get("monitoring_location", "")),
                    meter_id=mid,
                    previous_reading_kwh=prev_kw,
                    current_reading_kwh=curr_kw,
                    consumption_diff_kwh=diff_kw,
                    energy_consumption_kw=round(diff_kw * 4.0, 1),
                    unit="kWh",
                    consumption_level=str(r.get("consumption_level", "NORMAL")),
                    meter_status="ONLINE",
                    reading_timestamp=now,
                    data_source="USER SUBMITTED DATASET",
                    data_quality="Manual Dataset",
                    latitude=float(r.get("latitude", 11.1085)),
                    longitude=float(r.get("longitude", 77.3411)),
                )
            )
            inserted += 1
        elif payload.department == "Public Safety":
            iid = str(r.get("incident_id") or "").strip()
            if not iid or db.query(PublicSafetyIncident).filter(PublicSafetyIncident.incident_id == iid).first():
                skipped += 1
                continue
            db.add(
                PublicSafetyIncident(
                    incident_id=iid,
                    state="Tamil Nadu",
                    district="Tiruppur",
                    local_body=str(r.get("local_body", "")),
                    local_body_type=str(r.get("local_body_type", "Municipality")),
                    local_area=str(r.get("local_area", "")),
                    incident_location=str(r.get("incident_location", "")),
                    road_or_landmark=str(r.get("road_or_landmark", r.get("incident_location", ""))),
                    latitude=float(r.get("latitude", 11.1085)),
                    longitude=float(r.get("longitude", 77.3411)),
                    incident_category=str(r.get("incident_category", "")),
                    incident_description=str(r.get("incident_description", "User-submitted dataset incident.")),
                    severity=str(r.get("severity", "MEDIUM")),
                    incident_timestamp=now,
                    incident_status=str(r.get("incident_status", "Reported")),
                    data_source="USER SUBMITTED DATASET",
                    verification_status="Unverified User Dataset",
                    data_label="USER SUBMITTED DATASET",
                )
            )
            inserted += 1
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported department: {payload.department}")

    db.commit()
    s3_res = sync_all_to_s3(db)
    return {"status": "Success", "department": payload.department, "inserted_count": inserted, "skipped_duplicates": skipped, "s3_sync": s3_res}


class MLForecastRequest(BaseModel):
    department: str
    local_body: str
    local_area: str
    road_name: Optional[str] = None
    horizon_days: int = 1


@router.get("/ml/history")
def ml_history_endpoint(
    department: str = Query(...),
    local_body: str = Query(...),
    local_area: str = Query(...),
    road_name: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    return get_ml_history(db, department, local_body, local_area, road_name)


@router.post("/ml/predict")
def ml_predict_endpoint(payload: MLForecastRequest, db: Session = Depends(get_db)):
    return run_ml_forecast(
        db,
        payload.department,
        payload.local_body,
        payload.local_area,
        payload.road_name,
        payload.horizon_days,
    )
