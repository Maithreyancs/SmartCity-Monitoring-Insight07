from datetime import datetime
from typing import Optional
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models.domain import EmergencyCall, GunshotDetection


def get_safety_summary(
    db: Session,
    area_id: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
):
    cq = db.query(EmergencyCall)
    gq = db.query(GunshotDetection)

    if area_id and area_id != "ALL":
        cq = cq.filter(EmergencyCall.area_id == area_id)
        gq = gq.filter(GunshotDetection.area_id == area_id)
    if start_date:
        cq = cq.filter(EmergencyCall.timestamp >= start_date)
        gq = gq.filter(GunshotDetection.detection_timestamp >= start_date)
    if end_date:
        cq = cq.filter(EmergencyCall.timestamp <= end_date)
        gq = gq.filter(GunshotDetection.detection_timestamp <= end_date)

    total_calls = cq.count()
    total_gunshots = gq.count()
    active_calls = cq.filter(EmergencyCall.incident_status.in_(["Active", "Dispatched"])).count()

    cat_rows = (
        cq.with_entities(
            EmergencyCall.emergency_category,
            func.count(EmergencyCall.id).label("count"),
        )
        .group_by(EmergencyCall.emergency_category)
        .all()
    )

    area_rows = (
        cq.with_entities(
            EmergencyCall.area_id,
            func.count(EmergencyCall.id).label("count"),
        )
        .group_by(EmergencyCall.area_id)
        .order_by(func.count(EmergencyCall.id).desc())
        .all()
    )

    trend_rows = (
        cq.with_entities(
            func.date(EmergencyCall.timestamp).label("date"),
            func.count(EmergencyCall.id).label("count"),
        )
        .group_by(func.date(EmergencyCall.timestamp))
        .order_by(func.date(EmergencyCall.timestamp))
        .all()
    )

    has_synthetic = cq.filter(EmergencyCall.is_synthetic == True).first() is not None

    return {
        "total_incidents": total_calls + total_gunshots,
        "emergency_calls": total_calls,
        "gunshot_detections": total_gunshots,
        "active_incidents": active_calls,
        "is_synthetic": has_synthetic,
        "by_category": [{"category": r.emergency_category, "count": int(r.count)} for r in cat_rows],
        "by_area": [{"area_id": r.area_id, "count": int(r.count)} for r in area_rows],
        "trends": [{"date": str(t.date), "count": int(t.count)} for t in trend_rows],
    }


def get_safety_records(
    db: Session,
    area_id: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 100,
):
    cq = db.query(EmergencyCall)
    if area_id and area_id != "ALL":
        cq = cq.filter(EmergencyCall.area_id == area_id)
    if search:
        cq = cq.filter(
            (EmergencyCall.incident_id.ilike(f"%{search}%"))
            | (EmergencyCall.incident_type.ilike(f"%{search}%"))
            | (EmergencyCall.emergency_category.ilike(f"%{search}%"))
        )
    calls = cq.order_by(EmergencyCall.timestamp.desc()).limit(limit).all()
    return [
        {
            "incident_id": r.incident_id,
            "area_id": r.area_id,
            "incident_type": r.incident_type,
            "emergency_category": r.emergency_category,
            "timestamp": r.timestamp.isoformat(),
            "incident_status": r.incident_status,
            "source_system": "911 Call Log (Anonymized)",
            "is_synthetic": r.is_synthetic,
        }
        for r in calls
    ]
