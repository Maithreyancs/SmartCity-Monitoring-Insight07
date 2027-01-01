from datetime import datetime
from typing import Optional
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models.domain import TrafficCCTV, GPSProbe, Area


def get_traffic_summary(
    db: Session,
    area_id: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
):
    q = db.query(TrafficCCTV)
    gq = db.query(GPSProbe)

    if area_id and area_id != "ALL":
        q = q.filter(TrafficCCTV.area_id == area_id)
        gq = gq.filter(GPSProbe.area_id == area_id)
    if start_date:
        q = q.filter(TrafficCCTV.timestamp >= start_date)
        gq = gq.filter(GPSProbe.timestamp >= start_date)
    if end_date:
        q = q.filter(TrafficCCTV.timestamp <= end_date)
        gq = gq.filter(GPSProbe.timestamp <= end_date)

    total_vehicles = q.with_entities(func.coalesce(func.sum(TrafficCCTV.vehicle_count), 0)).scalar() or 0
    avg_density = q.with_entities(func.coalesce(func.avg(TrafficCCTV.traffic_density), 0.0)).scalar() or 0.0
    avg_speed = gq.with_entities(func.coalesce(func.avg(GPSProbe.average_speed), 0.0)).scalar() or 0.0
    high_congestion_count = q.filter(TrafficCCTV.congestion_level == "High").count()
    total_records = q.count()

    congestion_status = "Low"
    if avg_density >= 55:
        congestion_status = "High"
    elif avg_density >= 30:
        congestion_status = "Medium"

    # Road-wise breakdown
    road_rows = (
        q.with_entities(
            TrafficCCTV.road_name,
            TrafficCCTV.area_id,
            func.sum(TrafficCCTV.vehicle_count).label("total_vehicles"),
            func.avg(TrafficCCTV.traffic_density).label("avg_density"),
        )
        .group_by(TrafficCCTV.road_name, TrafficCCTV.area_id)
        .order_by(func.sum(TrafficCCTV.vehicle_count).desc())
        .limit(10)
        .all()
    )

    # Trend by date
    trend_rows = (
        q.with_entities(
            func.date(TrafficCCTV.timestamp).label("date"),
            func.sum(TrafficCCTV.vehicle_count).label("vehicles"),
            func.avg(TrafficCCTV.traffic_density).label("density"),
        )
        .group_by(func.date(TrafficCCTV.timestamp))
        .order_by(func.date(TrafficCCTV.timestamp))
        .all()
    )

    has_synthetic = q.filter(TrafficCCTV.is_synthetic == True).first() is not None

    return {
        "total_vehicles": int(total_vehicles),
        "average_speed": round(float(avg_speed), 2),
        "average_density": round(float(avg_density), 2),
        "congestion_level": congestion_status,
        "high_congestion_events": high_congestion_count,
        "total_records": total_records,
        "is_synthetic": has_synthetic,
        "road_analytics": [
            {
                "road_name": r.road_name,
                "area_id": r.area_id,
                "total_vehicles": int(r.total_vehicles),
                "avg_density": round(float(r.avg_density), 2),
            }
            for r in road_rows
        ],
        "trends": [
            {
                "date": str(t.date),
                "vehicles": int(t.vehicles),
                "density": round(float(t.density), 2),
            }
            for t in trend_rows
        ],
    }


def get_traffic_records(
    db: Session,
    area_id: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 100,
):
    q = db.query(TrafficCCTV)
    if area_id and area_id != "ALL":
        q = q.filter(TrafficCCTV.area_id == area_id)
    if search:
        q = q.filter(
            (TrafficCCTV.road_name.ilike(f"%{search}%"))
            | (TrafficCCTV.camera_id.ilike(f"%{search}%"))
            | (TrafficCCTV.congestion_level.ilike(f"%{search}%"))
        )
    rows = q.order_by(TrafficCCTV.timestamp.desc()).limit(limit).all()
    return [
        {
            "id": r.id,
            "camera_id": r.camera_id,
            "area_id": r.area_id,
            "road_name": r.road_name,
            "vehicle_count": r.vehicle_count,
            "vehicle_type": r.vehicle_type,
            "traffic_density": r.traffic_density,
            "congestion_level": r.congestion_level,
            "timestamp": r.timestamp.isoformat(),
            "is_synthetic": r.is_synthetic,
        }
        for r in rows
    ]
