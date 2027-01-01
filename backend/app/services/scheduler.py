import random
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from app.database import SessionLocal
from app.models.domain import TrafficRecord, TrafficHistory, UtilitiesRecord, UtilitiesHistory, JobRun

scheduler = BackgroundScheduler()


def update_traffic_live_simulation():
    """
    Backend-controlled 10-second update for the 20 Tiruppur District roads.
    Gradually balances HIGH, TRAFFIC (moderate), and LOW classifications
    while keeping vehicle count, speed, density, and congestion consistent.
    """
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        roads = db.query(TrafficRecord).all()

        # Identify current HIGH roads so we can gradually rebalance if too many are HIGH
        high_roads = [r for r in roads if r.congestion_level == "HIGH"]
        rebalance_ids = set()
        if len(high_roads) >= 6:
            # Reclassify ~30-40% of HIGH roads to TRAFFIC gradually
            sample_k = max(2, len(high_roads) // 3)
            rebalance_ids = {r.traffic_id for r in random.sample(high_roads, sample_k)}

        for r in roads:
            current_level = r.congestion_level

            if r.traffic_id in rebalance_ids:
                # Gradually step down from HIGH -> TRAFFIC
                new_count = random.randint(80, 115)
            elif current_level == "LOW":
                # LOW locations stay LOW or gradually step up to TRAFFIC (never jump straight to HIGH)
                if random.random() < 0.25:
                    new_count = random.randint(75, 95)
                else:
                    new_count = max(20, min(68, r.vehicle_count + random.randint(-6, 6)))
            elif current_level in ("TRAFFIC", "MEDIUM"):
                # TRAFFIC locations can stay TRAFFIC or gradually shift to HIGH or LOW
                roll = random.random()
                if roll < 0.15:
                    new_count = random.randint(125, 150)  # step up to HIGH
                elif roll < 0.30:
                    new_count = random.randint(45, 65)    # step down to LOW
                else:
                    new_count = max(72, min(118, r.vehicle_count + random.randint(-8, 8)))
            else:
                # HIGH locations stay HIGH with natural small variation
                new_count = max(122, min(195, r.vehicle_count + random.randint(-8, 8)))

            new_density = round(min(100.0, (new_count / 200.0) * 100.0), 1)
            new_speed = round(max(12.0, 60.0 - (new_density * 0.45) + random.uniform(-1.2, 1.2)), 1)

            if new_density >= 60.0:
                congestion = "HIGH"
            elif new_density >= 35.0:
                congestion = "TRAFFIC"
                new_speed = 0.0
            else:
                congestion = "LOW"

            r.vehicle_count = new_count
            r.traffic_density = new_density
            r.avg_speed_kmh = new_speed
            r.congestion_level = congestion
            r.detection_timestamp = now

            db.add(
                TrafficHistory(
                    traffic_id=r.traffic_id,
                    local_body=r.local_body,
                    road_name=r.road_name,
                    vehicle_count=new_count,
                    avg_speed_kmh=new_speed,
                    traffic_density=new_density,
                    congestion_level=congestion,
                    recorded_at=now,
                )
            )

        db.add(
            JobRun(
                job_name="traffic_10s_update",
                status="Success",
                last_run_at=now,
                details=f"Updated {len(roads)} Tiruppur traffic road sensors.",
            )
        )
        db.commit()
    except Exception as exc:
        db.rollback()
        db.add(JobRun(job_name="traffic_10s_update", status="Failed", last_run_at=datetime.utcnow(), details=str(exc)))
        db.commit()
    finally:
        db.close()


def update_utilities_live_simulation():
    """
    Backend-controlled 10-second dynamic update for the 20 Tiruppur District smart meters.
    Cumulative kWh never decreases; interval consumption varies naturally per location.
    """
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        meters = db.query(UtilitiesRecord).all()
        for m in meters:
            # Natural location-based variation in interval consumption
            delta = random.uniform(-2.5, 2.5)
            new_diff = round(max(4.0, m.consumption_diff_kwh + delta), 2)

            # Cumulative kWh never decreases
            m.previous_reading_kwh = m.current_reading_kwh
            m.current_reading_kwh = round(m.current_reading_kwh + new_diff, 2)
            m.consumption_diff_kwh = new_diff
            m.energy_consumption_kw = round(new_diff * 4.0, 1)
            m.consumption_level = "HIGH" if new_diff >= 40.0 else ("NORMAL" if new_diff >= 15.0 else "LOW")
            m.reading_timestamp = now

            db.add(
                UtilitiesHistory(
                    utility_id=m.utility_id,
                    meter_id=m.meter_id,
                    local_body=m.local_body,
                    local_area=m.local_area,
                    previous_reading_kwh=m.previous_reading_kwh,
                    current_reading_kwh=m.current_reading_kwh,
                    consumption_diff_kwh=new_diff,
                    consumption_level=m.consumption_level,
                    recorded_at=now,
                )
            )

        db.add(
            JobRun(
                job_name="utilities_10s_update",
                status="Success",
                last_run_at=now,
                details=f"Updated {len(meters)} Tiruppur smart meter readings.",
            )
        )
        db.commit()
    except Exception as exc:
        db.rollback()
        db.add(JobRun(job_name="utilities_10s_update", status="Failed", last_run_at=datetime.utcnow(), details=str(exc)))
        db.commit()
    finally:
        db.close()


def start_scheduler():
    if not scheduler.running:
        scheduler.add_job(update_traffic_live_simulation, "interval", seconds=10, id="traffic_10s", replace_existing=True, max_instances=1)
        scheduler.add_job(update_utilities_live_simulation, "interval", seconds=10, id="utilities_10s", replace_existing=True, max_instances=1)
        scheduler.start()


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
