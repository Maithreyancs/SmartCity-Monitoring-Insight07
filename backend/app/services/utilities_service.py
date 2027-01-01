from datetime import datetime
from typing import Optional
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models.domain import SmartMeter


def get_utilities_summary(
    db: Session,
    area_id: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
):
    q = db.query(SmartMeter)
    if area_id and area_id != "ALL":
        q = q.filter(SmartMeter.area_id == area_id)
    if start_date:
        q = q.filter(SmartMeter.timestamp >= start_date)
    if end_date:
        q = q.filter(SmartMeter.timestamp <= end_date)

    total_kwh = q.with_entities(func.coalesce(func.sum(SmartMeter.electricity_consumption_kwh), 0.0)).scalar() or 0.0
    avg_kwh = q.with_entities(func.coalesce(func.avg(SmartMeter.electricity_consumption_kwh), 0.0)).scalar() or 0.0
    latest = q.order_by(SmartMeter.timestamp.desc()).first()
    current_kwh = latest.electricity_consumption_kwh if latest else 0.0

    # Area-wise usage
    area_rows = (
        q.with_entities(
            SmartMeter.area_id,
            func.sum(SmartMeter.electricity_consumption_kwh).label("total_kwh"),
            func.avg(SmartMeter.electricity_consumption_kwh).label("avg_kwh"),
        )
        .group_by(SmartMeter.area_id)
        .order_by(func.sum(SmartMeter.electricity_consumption_kwh).desc())
        .all()
    )

    # Daily trend
    trend_rows = (
        q.with_entities(
            func.date(SmartMeter.timestamp).label("date"),
            func.sum(SmartMeter.electricity_consumption_kwh).label("total_kwh"),
            func.avg(SmartMeter.electricity_consumption_kwh).label("avg_kwh"),
        )
        .group_by(func.date(SmartMeter.timestamp))
        .order_by(func.date(SmartMeter.timestamp))
        .all()
    )

    has_synthetic = q.filter(SmartMeter.is_synthetic == True).first() is not None

    return {
        "total_consumption_kwh": round(float(total_kwh), 2),
        "average_interval_kwh": round(float(avg_kwh), 2),
        "current_consumption_kwh": round(float(current_kwh), 2),
        "total_readings": q.count(),
        "is_synthetic": has_synthetic,
        "area_usage": [
            {
                "area_id": r.area_id,
                "total_kwh": round(float(r.total_kwh), 2),
                "avg_kwh": round(float(r.avg_kwh), 2),
            }
            for r in area_rows
        ],
        "trends": [
            {
                "date": str(t.date),
                "total_kwh": round(float(t.total_kwh), 2),
                "avg_kwh": round(float(t.avg_kwh), 2),
            }
            for t in trend_rows
        ],
    }


def get_utilities_records(
    db: Session,
    area_id: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 100,
):
    q = db.query(SmartMeter)
    if area_id and area_id != "ALL":
        q = q.filter(SmartMeter.area_id == area_id)
    if search:
        q = q.filter(
            (SmartMeter.meter_id.ilike(f"%{search}%"))
            | (SmartMeter.area_id.ilike(f"%{search}%"))
        )
    rows = q.order_by(SmartMeter.timestamp.desc()).limit(limit).all()
    return [
        {
            "id": r.id,
            "meter_id": r.meter_id,
            "area_id": r.area_id,
            "electricity_consumption_kwh": r.electricity_consumption_kwh,
            "previous_reading_kwh": r.previous_reading_kwh,
            "consumption_diff": r.consumption_diff,
            "timestamp": r.timestamp.isoformat(),
            "is_synthetic": r.is_synthetic,
        }
        for r in rows
    ]
