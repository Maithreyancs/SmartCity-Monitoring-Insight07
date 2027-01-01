import json
import boto3
from botocore.exceptions import BotoCoreError, ClientError
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.config import settings
from app.models.domain import TrafficRecord, UtilitiesRecord, PublicSafetyIncident


def get_s3_client():
    kwargs = {"region_name": settings.S3_REGION or settings.AWS_REGION}
    if settings.S3_ENDPOINT_URL:
        kwargs["endpoint_url"] = settings.S3_ENDPOINT_URL
    if settings.S3_ACCESS_KEY_ID and settings.S3_SECRET_ACCESS_KEY:
        kwargs["aws_access_key_id"] = settings.S3_ACCESS_KEY_ID
        kwargs["aws_secret_access_key"] = settings.S3_SECRET_ACCESS_KEY
    return boto3.client("s3", **kwargs)


def ensure_bucket(s3):
    buckets = [b["Name"] for b in s3.list_buckets().get("Buckets", [])]
    if settings.S3_BUCKET_NAME not in buckets:
        s3.create_bucket(Bucket=settings.S3_BUCKET_NAME)


def sync_all_to_s3(db: Session) -> dict:
    """
    Sync all Traffic, Utilities, and Public Safety records from SQL to Floci S3.
    Returns sync status; if Floci S3 is unavailable, SQL fallback continues seamlessly.
    """
    try:
        s3 = get_s3_client()
        ensure_bucket(s3)

        t_rows = [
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
                "detection_timestamp": r.detection_timestamp.isoformat(),
            }
            for r in db.query(TrafficRecord).order_by(text("rowid ASC")).all()
        ]
        u_rows = [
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
                "reading_timestamp": u.reading_timestamp.isoformat(),
            }
            for u in db.query(UtilitiesRecord).order_by(text("rowid ASC")).all()
        ]
        s_rows = [
            {
                "incident_id": s.incident_id,
                "local_body": s.local_body,
                "local_area": s.local_area,
                "incident_location": s.incident_location,
                "incident_category": s.incident_category,
                "severity": s.severity,
                "incident_status": s.incident_status,
                "incident_timestamp": s.incident_timestamp.isoformat(),
            }
            for s in db.query(PublicSafetyIncident).order_by(text("rowid ASC")).all()
        ]

        s3.put_object(Bucket=settings.S3_BUCKET_NAME, Key="Traffic/traffic_records.json", Body=json.dumps(t_rows, indent=2).encode("utf-8"))
        s3.put_object(Bucket=settings.S3_BUCKET_NAME, Key="Utilities/utilities_records.json", Body=json.dumps(u_rows, indent=2).encode("utf-8"))
        s3.put_object(Bucket=settings.S3_BUCKET_NAME, Key="PublicSafety/public_safety_incidents.json", Body=json.dumps(s_rows, indent=2).encode("utf-8"))

        return {
            "s3_status": "connected",
            "bucket": settings.S3_BUCKET_NAME,
            "synced_counts": {"traffic": len(t_rows), "utilities": len(u_rows), "public_safety": len(s_rows)},
        }
    except (BotoCoreError, ClientError, Exception) as exc:
        return {"s3_status": "fallback_sql", "error": str(exc)}
