from datetime import datetime
from sqlalchemy.orm import Session
from app.models.domain import Alert, TrafficCCTV, EmergencyCall
from app.services.ai_engine import detect_utilities_anomalies


def generate_system_alerts(db: Session) -> int:
    created = 0

    # 1. Utilities anomalies
    anomalies = detect_utilities_anomalies(db, area_id="ALL", z_threshold=2.3)
    for a in anomalies[:5]:
        title = f"Abnormal Power Surge in {a['area_id']}"
        exists = db.query(Alert).filter(Alert.title == title, Alert.status == "Active").first()
        if not exists:
            db.add(
                Alert(
                    domain="Utilities",
                    area_id=a["area_id"],
                    severity="Warning",
                    title=title,
                    description=f"Meter {a['meter_id']} recorded {a['consumption_kwh']} kWh (Z-score: {a['z_score']} vs baseline {a['baseline_mean_kwh']} kWh).",
                    timestamp=datetime.utcnow(),
                    status="Active",
                )
            )
            created += 1

    # 2. High Traffic Congestion
    high_traffic = db.query(TrafficCCTV).filter(TrafficCCTV.congestion_level == "High").order_by(TrafficCCTV.timestamp.desc()).limit(3).all()
    for t in high_traffic:
        title = f"High Congestion on {t.road_name} ({t.area_id})"
        exists = db.query(Alert).filter(Alert.title == title, Alert.status == "Active").first()
        if not exists:
            db.add(
                Alert(
                    domain="Traffic",
                    area_id=t.area_id,
                    severity="Warning",
                    title=title,
                    description=f"Camera {t.camera_id} detected {t.vehicle_count} vehicles (Density: {t.traffic_density}%).",
                    timestamp=datetime.utcnow(),
                    status="Active",
                )
            )
            created += 1

    # 3. Active Emergency Calls
    active_calls = db.query(EmergencyCall).filter(EmergencyCall.incident_status == "Active").order_by(EmergencyCall.timestamp.desc()).limit(3).all()
    for c in active_calls:
        title = f"Active {c.emergency_category} Incident ({c.incident_id})"
        exists = db.query(Alert).filter(Alert.title == title, Alert.status == "Active").first()
        if not exists:
            db.add(
                Alert(
                    domain="Public Safety",
                    area_id=c.area_id,
                    severity="Critical",
                    title=title,
                    description=f"{c.incident_type} reported in {c.area_id}. Status: {c.incident_status}.",
                    timestamp=datetime.utcnow(),
                    status="Active",
                )
            )
            created += 1

    db.commit()
    return created
