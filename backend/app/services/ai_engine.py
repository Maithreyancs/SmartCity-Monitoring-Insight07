import numpy as np
import pandas as pd
from datetime import timedelta
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sqlalchemy.orm import Session
from app.models.domain import TrafficCCTV, SmartMeter, EmergencyCall


def predict_traffic(db: Session, area_id: str = "AREA-01", horizon_hours: int = 6):
    q = db.query(TrafficCCTV)
    if area_id != "ALL":
        q = q.filter(TrafficCCTV.area_id == area_id)
    rows = q.order_by(TrafficCCTV.timestamp.asc()).all()

    if len(rows) < 12:
        return {
            "domain": "Traffic",
            "area_id": area_id,
            "status": "Insufficient Data",
            "message": "At least 12 historical records are required for traffic prediction.",
            "predictions": [],
        }

    df = pd.DataFrame([
        {
            "ts": r.timestamp,
            "vehicle_count": r.vehicle_count,
            "hour": r.timestamp.hour,
            "dow": r.timestamp.weekday(),
            "idx": i,
        }
        for i, r in enumerate(rows)
    ])

    # Cyclic hour encoding + trend index
    df["sin_h"] = np.sin(2 * np.pi * df["hour"] / 24.0)
    df["cos_h"] = np.cos(2 * np.pi * df["hour"] / 24.0)
    df["is_weekend"] = (df["dow"] >= 5).astype(int)

    features = ["sin_h", "cos_h", "is_weekend", "idx"]
    X = df[features].values
    y = df["vehicle_count"].values

    split = max(1, int(len(df) * 0.8))
    model = Ridge(alpha=1.0)
    model.fit(X[:split], y[:split])
    preds_test = model.predict(X[split:])
    mae = round(float(mean_absolute_error(y[split:], preds_test)), 2) if len(y[split:]) > 0 else None
    r2 = round(float(r2_score(y[split:], preds_test)), 3) if len(y[split:]) > 1 else None

    last_ts = df["ts"].iloc[-1]
    last_idx = df["idx"].iloc[-1]
    future = []
    for h in range(1, horizon_hours + 1):
        fts = last_ts + timedelta(hours=h)
        fx = np.array([[
            np.sin(2 * np.pi * fts.hour / 24.0),
            np.cos(2 * np.pi * fts.hour / 24.0),
            1 if fts.weekday() >= 5 else 0,
            last_idx + h,
        ]])
        pred_count = max(0, int(round(float(model.predict(fx)[0]))))
        congestion = "Low" if pred_count < 150 else ("Medium" if pred_count < 350 else "High")
        future.append({
            "timestamp": fts.isoformat(),
            "predicted_vehicle_count": pred_count,
            "predicted_congestion": congestion,
        })

    return {
        "domain": "Traffic",
        "area_id": area_id,
        "status": "Success",
        "model": "Ridge Regression (Cyclic Hour + Weekend + Trend)",
        "metrics": {"mae_vehicles": mae, "r2_score": r2, "training_samples": split},
        "historical_avg_vehicles": round(float(np.mean(y)), 1),
        "supporting_factors": ["Time-of-day rush hour cycle", "Weekday vs Weekend pattern", "Recent volume trend"],
        "predictions": future,
    }


def predict_utilities_demand(db: Session, area_id: str = "AREA-01", horizon_intervals: int = 8):
    q = db.query(SmartMeter)
    if area_id != "ALL":
        q = q.filter(SmartMeter.area_id == area_id)
    rows = q.order_by(SmartMeter.timestamp.asc()).tail(500) if hasattr(q, "tail") else q.order_by(SmartMeter.timestamp.desc()).limit(500).all()[::-1]

    if len(rows) < 16:
        return {
            "domain": "Utilities",
            "area_id": area_id,
            "status": "Insufficient Data",
            "message": "At least 16 smart meter readings are required for demand prediction.",
            "predictions": [],
        }

    df = pd.DataFrame([
        {
            "ts": r.timestamp,
            "kwh": r.electricity_consumption_kwh,
            "hour": r.timestamp.hour + r.timestamp.minute / 60.0,
            "dow": r.timestamp.weekday(),
        }
        for r in rows
    ])
    df["sin_h"] = np.sin(2 * np.pi * df["hour"] / 24.0)
    df["cos_h"] = np.cos(2 * np.pi * df["hour"] / 24.0)
    df["is_weekend"] = (df["dow"] >= 5).astype(int)

    X = df[["sin_h", "cos_h", "is_weekend"]].values
    y = df["kwh"].values

    split = max(1, int(len(df) * 0.8))
    model = Ridge(alpha=1.0)
    model.fit(X[:split], y[:split])
    preds_test = model.predict(X[split:])
    mae = round(float(mean_absolute_error(y[split:], preds_test)), 2) if len(y[split:]) > 0 else None

    last_ts = df["ts"].iloc[-1]
    future = []
    for step in range(1, horizon_intervals + 1):
        fts = last_ts + timedelta(minutes=15 * step)
        h_frac = fts.hour + fts.minute / 60.0
        fx = np.array([[
            np.sin(2 * np.pi * h_frac / 24.0),
            np.cos(2 * np.pi * h_frac / 24.0),
            1 if fts.weekday() >= 5 else 0,
        ]])
        pred_kwh = max(0.0, round(float(model.predict(fx)[0]), 2))
        future.append({
            "timestamp": fts.isoformat(),
            "predicted_kwh": pred_kwh,
        })

    return {
        "domain": "Utilities",
        "area_id": area_id,
        "status": "Success",
        "model": "Ridge Regression (15-min Diurnal Cycle)",
        "metrics": {"mae_kwh": mae, "training_samples": split},
        "historical_avg_kwh": round(float(np.mean(y)), 2),
        "supporting_factors": ["15-minute diurnal load curve", "Weekday/Weekend commercial demand"],
        "predictions": future,
    }


def detect_utilities_anomalies(db: Session, area_id: str = "ALL", z_threshold: float = 2.2):
    q = db.query(SmartMeter)
    if area_id != "ALL":
        q = q.filter(SmartMeter.area_id == area_id)
    rows = q.order_by(SmartMeter.timestamp.desc()).limit(1000).all()
    if len(rows) < 20:
        return []

    values = np.array([r.electricity_consumption_kwh for r in rows])
    mean = float(np.mean(values))
    std = float(np.std(values))
    if std == 0:
        return []

    anomalies = []
    for r in rows:
        z = (r.electricity_consumption_kwh - mean) / std
        if z >= z_threshold:
            anomalies.append({
                "meter_id": r.meter_id,
                "area_id": r.area_id,
                "consumption_kwh": r.electricity_consumption_kwh,
                "baseline_mean_kwh": round(mean, 2),
                "z_score": round(float(z), 2),
                "timestamp": r.timestamp.isoformat(),
            })
    return anomalies[:25]
