import json
import pandas as pd
from scipy.stats import pearsonr
from sqlalchemy.orm import Session
from app.models.domain import TrafficCCTV, SmartMeter, EmergencyCall


def analyze_cross_domain_correlation(db: Session, area_id: str = "AREA-01"):
    """
    Correlate Traffic, Utilities, and Public Safety by Area ID and hourly timestamp.
    Never invents causation. Reports 'Insufficient Data' or 'No Significant Correlation Detected'
    when statistical support is absent.
    """
    tq = db.query(TrafficCCTV)
    uq = db.query(SmartMeter)
    sq = db.query(EmergencyCall)

    if area_id != "ALL":
        tq = tq.filter(TrafficCCTV.area_id == area_id)
        uq = uq.filter(SmartMeter.area_id == area_id)
        sq = sq.filter(EmergencyCall.area_id == area_id)

    t_rows = tq.all()
    u_rows = uq.all()
    s_rows = sq.all()

    if len(t_rows) < 5 or len(u_rows) < 5:
        return {
            "area_id": area_id,
            "finding_status": "Insufficient Data",
            "summary": "Insufficient time-aligned records across domains to compute correlation.",
            "correlations": [],
        }

    t_df = pd.DataFrame([
        {"hour_ts": r.timestamp.replace(minute=0, second=0, microsecond=0), "vehicles": r.vehicle_count}
        for r in t_rows
    ]).groupby("hour_ts", as_index=False)["vehicles"].mean()

    u_df = pd.DataFrame([
        {"hour_ts": r.timestamp.replace(minute=0, second=0, microsecond=0), "kwh": r.electricity_consumption_kwh}
        for r in u_rows
    ]).groupby("hour_ts", as_index=False)["kwh"].mean()

    if len(s_rows) > 0:
        s_df = pd.DataFrame([
            {"hour_ts": r.timestamp.replace(minute=0, second=0, microsecond=0), "incidents": 1}
            for r in s_rows
        ]).groupby("hour_ts", as_index=False)["incidents"].sum()
    else:
        s_df = pd.DataFrame(columns=["hour_ts", "incidents"])

    merged = pd.merge(t_df, u_df, on="hour_ts", how="inner")
    merged = pd.merge(merged, s_df, on="hour_ts", how="left").fillna({"incidents": 0})

    if len(merged) < 10:
        return {
            "area_id": area_id,
            "finding_status": "Insufficient Data",
            "summary": "Fewer than 10 time-matched hourly windows found.",
            "correlations": [],
        }

    results = []
    pairs = [
        ("Traffic + Utilities", "vehicles", "kwh"),
        ("Traffic + Public Safety", "vehicles", "incidents"),
        ("Utilities + Public Safety", "kwh", "incidents"),
    ]

    any_significant = False
    for label, col_a, col_b in pairs:
        if merged[col_a].std() == 0 or merged[col_b].std() == 0:
            results.append({
                "pair": label,
                "correlation_r": None,
                "p_value": None,
                "status": "Insufficient Variance",
                "matched_windows": len(merged),
            })
            continue

        r_val, p_val = pearsonr(merged[col_a], merged[col_b])
        sig = (p_val < 0.05) and (abs(r_val) >= 0.25)
        if sig:
            any_significant = True
        results.append({
            "pair": label,
            "correlation_r": round(float(r_val), 3),
            "p_value": round(float(p_val), 5),
            "status": "Significant Correlation Detected" if sig else "No Significant Correlation Detected",
            "matched_windows": len(merged),
        })

    # Find top combined anomaly windows
    v_thresh = merged["vehicles"].quantile(0.90)
    k_thresh = merged["kwh"].quantile(0.90)
    combined_events = merged[
        (merged["vehicles"] >= v_thresh) & (merged["kwh"] >= k_thresh) & (merged["incidents"] >= 1)
    ].sort_values("hour_ts", ascending=False).head(5)

    evidence = [
        {
            "timestamp": row["hour_ts"].isoformat(),
            "avg_vehicles": round(float(row["vehicles"]), 1),
            "avg_kwh": round(float(row["kwh"]), 2),
            "incidents": int(row["incidents"]),
        }
        for _, row in combined_events.iterrows()
    ]

    return {
        "area_id": area_id,
        "finding_status": "Significant Correlation Detected" if any_significant else "No Significant Correlation Detected",
        "note": "Correlation indicates statistical co-occurrence only and does not prove causation.",
        "correlations": results,
        "combined_event_evidence": evidence,
    }
