import numpy as np
from datetime import datetime, timedelta
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sqlalchemy.orm import Session
from app.models.domain import TrafficRecord, TrafficHistory, UtilitiesRecord, UtilitiesHistory


def get_ml_history(
    db: Session,
    department: str,
    local_body: str,
    local_area: str,
    road_name: str | None = None,
):
    if department == "Traffic Intelligence":
        rec = (
            db.query(TrafficRecord)
            .filter(
                TrafficRecord.local_body == local_body,
                TrafficRecord.local_area == local_area,
            )
        )
        if road_name:
            rec = rec.filter(TrafficRecord.road_name == road_name)
        target = rec.first()
        if not target:
            return {"records": [], "count": 0, "latest": None}

        hist = (
            db.query(TrafficHistory)
            .filter(TrafficHistory.traffic_id == target.traffic_id)
            .order_by(TrafficHistory.recorded_at.asc())
            .all()
        )
        records = [
            {
                "vehicle_count": h.vehicle_count,
                "avg_speed_kmh": h.avg_speed_kmh,
                "traffic_density": h.traffic_density,
                "congestion_level": h.congestion_level,
                "timestamp": h.recorded_at.isoformat(),
            }
            for h in hist
        ]
        return {
            "records": records[-20:],
            "count": len(records),
            "latest": records[-1] if records else None,
            "date_range": f"{records[0]['timestamp'][:10]} to {records[-1]['timestamp'][:10]}" if records else "N/A",
        }

    # Utilities Intelligence
    hist_rows = (
        db.query(UtilitiesHistory)
        .filter(
            UtilitiesHistory.local_body == local_body,
            UtilitiesHistory.local_area == local_area,
        )
        .order_by(UtilitiesHistory.recorded_at.asc())
        .all()
    )
    if hist_rows:
        records = [
            {
                "meter_id": h.meter_id,
                "previous_reading_kwh": h.previous_reading_kwh,
                "current_reading_kwh": h.current_reading_kwh,
                "consumption_diff_kwh": h.consumption_diff_kwh,
                "consumption_level": h.consumption_level,
                "timestamp": h.recorded_at.isoformat(),
            }
            for h in hist_rows
        ]
        return {
            "records": records[-20:],
            "count": len(records),
            "latest": records[-1],
            "date_range": f"{records[0]['timestamp'][:10]} to {records[-1]['timestamp'][:10]}",
        }

    rows = (
        db.query(UtilitiesRecord)
        .filter(
            UtilitiesRecord.local_body == local_body,
            UtilitiesRecord.local_area == local_area,
        )
        .all()
    )
    records = [
        {
            "meter_id": u.meter_id,
            "previous_reading_kwh": u.previous_reading_kwh,
            "current_reading_kwh": u.current_reading_kwh,
            "consumption_diff_kwh": u.consumption_diff_kwh,
            "consumption_level": u.consumption_level,
            "timestamp": u.reading_timestamp.isoformat(),
        }
        for u in rows
    ]
    return {
        "records": records,
        "count": len(records),
        "latest": records[-1] if records else None,
        "date_range": f"{records[0]['timestamp'][:10]}" if records else "N/A",
    }


def run_ml_forecast(
    db: Session,
    department: str,
    local_body: str,
    local_area: str,
    road_name: str | None,
    horizon_days: int,
):
    hist_info = get_ml_history(db, department, local_body, local_area, road_name)
    records = hist_info["records"]

    if department == "Traffic Intelligence":
        if len(records) < 3:
            return {
                "status": "Insufficient Data",
                "message": f"Only {len(records)} historical records found. At least 3 historical records are required for ML forecasting.",
                "historical": records,
                "forecast": [],
            }

        y_veh = np.array([r["vehicle_count"] for r in records], dtype=float)
        y_spd = np.array([r["avg_speed_kmh"] for r in records], dtype=float)
        y_den = np.array([r["traffic_density"] for r in records], dtype=float)
        X = np.arange(len(records)).reshape(-1, 1)

        m_veh = Ridge(alpha=1.0).fit(X, y_veh)
        m_spd = Ridge(alpha=1.0).fit(X, y_spd)
        m_den = Ridge(alpha=1.0).fit(X, y_den)

        mae_veh = round(float(mean_absolute_error(y_veh, m_veh.predict(X))), 2)

        last_ts = datetime.fromisoformat(records[-1]["timestamp"])
        forecast = []
        for d in range(1, horizon_days + 1):
            fx = np.array([[len(records) - 1 + d]])
            pv = max(10, int(round(float(m_veh.predict(fx)[0]))))
            ps = round(max(0.0, float(m_spd.predict(fx)[0])), 1)
            pd_val = round(min(100.0, max(5.0, float(m_den.predict(fx)[0]))), 1)
            cong = "HIGH" if pd_val >= 60.0 else ("TRAFFIC" if pd_val >= 35.0 else "LOW")
            forecast.append({
                "label": f"Day +{d}",
                "timestamp": (last_ts + timedelta(days=d)).strftime("%Y-%m-%d"),
                "vehicle_count": pv,
                "avg_speed_kmh": 0.0 if cong == "TRAFFIC" else ps,
                "traffic_density": pd_val,
                "congestion_level": cong,
            })

        hist_chart = [
            {"label": f"H-{len(records)-i}", "actual": r["vehicle_count"], "predicted": None}
            for i, r in enumerate(records[-8:])
        ]
        pred_chart = [
            {"label": f["label"], "actual": None, "predicted": f["vehicle_count"]}
            for f in forecast
        ]

        return {
            "status": "Success",
            "department": department,
            "local_body": local_body,
            "local_area": local_area,
            "road_name": road_name,
            "horizon_days": horizon_days,
            "records_used": hist_info["count"],
            "model": "Ridge Regression (Time-Index Trend)",
            "metrics": {"mae_vehicles": mae_veh},
            "historical_condition": records[-1]["congestion_level"],
            "predicted_condition": forecast[-1]["congestion_level"],
            "summary": forecast[-1],
            "forecast": forecast,
            "chart_data": hist_chart + pred_chart,
            "note": "Estimate generated by Ridge Regression from historical database records; not a guaranteed sensor reading.",
        }

    # Utilities Intelligence
    if not records:
        return {
            "status": "Insufficient Data",
            "message": "No historical Utilities records found for the selected location.",
            "historical": [],
            "forecast": [],
        }

    latest = records[-1]
    prev_kw = float(latest["previous_reading_kwh"])
    curr_kw = float(latest["current_reading_kwh"])
    diff_kw = float(latest["consumption_diff_kwh"])

    if len(records) >= 3:
        y = np.array([r["current_reading_kwh"] for r in records], dtype=float)
        X = np.arange(len(records)).reshape(-1, 1)
    else:
        X = np.array([[0], [1]], dtype=float)
        y = np.array([prev_kw, curr_kw], dtype=float)
    model = Ridge(alpha=0.1).fit(X, y)

    forecast = []
    last_ts = datetime.fromisoformat(latest["timestamp"])
    base_idx = len(y) - 1
    for d in range(1, horizon_days + 1):
        pred_curr = round(max(0.0, float(model.predict(np.array([[base_idx + d * 0.25]]))[0])), 1)
        pred_diff = round(pred_curr - curr_kw, 1)
        lvl = "HIGH" if pred_curr >= 90000 else ("MEDIUM" if pred_curr >= 30000 else "LOW")
        forecast.append({
            "label": f"Day +{d}",
            "timestamp": (last_ts + timedelta(days=d)).strftime("%Y-%m-%d"),
            "predicted_current_kw": pred_curr,
            "predicted_diff_kw": pred_diff,
            "consumption_level": lvl,
        })

    chart_data = [
        {"label": "Previous", "actual": prev_kw, "predicted": None},
        {"label": "Current", "actual": curr_kw, "predicted": None},
    ] + [
        {"label": f["label"], "actual": None, "predicted": f["predicted_current_kw"]}
        for f in forecast
    ]

    return {
        "status": "Success",
        "department": department,
        "local_body": local_body,
        "local_area": local_area,
        "horizon_days": horizon_days,
        "records_used": hist_info["count"],
        "model": "Ridge Regression (Meter Trend)",
        "metrics": {"baseline_diff_kw": diff_kw},
        "historical_condition": latest["consumption_level"],
        "predicted_condition": forecast[-1]["consumption_level"],
        "summary": forecast[-1],
        "forecast": forecast,
        "chart_data": chart_data,
        "note": "Estimate based on available Previous/Current meter readings; limited historical depth.",
    }
