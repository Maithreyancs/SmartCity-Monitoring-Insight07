import json
import os
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.domain import TrafficRecord, TrafficHistory, UtilitiesRecord, PublicSafetyIncident


def seed_all_datasets(db: Session, datasets_dir: str) -> dict:
    now = datetime.utcnow()
    counts = {}

    if db.query(TrafficRecord).count() == 0:
        with open(os.path.join(datasets_dir, "traffic_records.json"), "r", encoding="utf-8") as f:
            rows = json.load(f)
        for r in rows:
            db.add(TrafficRecord(**r, detection_timestamp=now))
            db.add(
                TrafficHistory(
                    traffic_id=r["traffic_id"],
                    local_body=r["local_body"],
                    road_name=r["road_name"],
                    vehicle_count=r["vehicle_count"],
                    avg_speed_kmh=r["avg_speed_kmh"],
                    traffic_density=r["traffic_density"],
                    congestion_level=r["congestion_level"],
                    recorded_at=now,
                )
            )
        db.commit()
        counts["traffic"] = len(rows)

    if db.query(UtilitiesRecord).count() == 0:
        with open(os.path.join(datasets_dir, "utilities_records.json"), "r", encoding="utf-8") as f:
            rows = json.load(f)
        for r in rows:
            db.add(UtilitiesRecord(**r, reading_timestamp=now))
        db.commit()
        counts["utilities"] = len(rows)

    if db.query(PublicSafetyIncident).count() == 0:
        with open(os.path.join(datasets_dir, "public_safety_incidents.json"), "r", encoding="utf-8") as f:
            rows = json.load(f)
        for r in rows:
            db.add(PublicSafetyIncident(**r, incident_timestamp=now))
        db.commit()
        counts["public_safety"] = len(rows)

    return counts
