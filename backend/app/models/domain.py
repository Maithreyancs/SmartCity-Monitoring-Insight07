from datetime import datetime
from sqlalchemy import Column, DateTime, Float, Integer, String, Text
from app.database import Base


class TrafficRecord(Base):
    __tablename__ = "traffic_records"

    traffic_id = Column(String(20), primary_key=True, index=True)
    state = Column(String(50), nullable=False)
    district = Column(String(50), nullable=False, index=True)
    local_body = Column(String(80), nullable=False, index=True)
    local_body_type = Column(String(40), nullable=False)
    local_area = Column(String(120), nullable=False)
    road_name = Column(String(150), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    vehicle_count = Column(Integer, nullable=False)
    avg_speed_kmh = Column(Float, nullable=False)
    traffic_density = Column(Float, nullable=False)
    congestion_level = Column(String(20), nullable=False)
    detection_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    data_source = Column(String(80), nullable=False)
    data_quality = Column(String(60), nullable=False)
    data_status = Column(String(30), nullable=False)


class TrafficHistory(Base):
    __tablename__ = "traffic_history"

    id = Column(Integer, primary_key=True, index=True)
    traffic_id = Column(String(20), nullable=False, index=True)
    local_body = Column(String(80), nullable=False)
    road_name = Column(String(150), nullable=False)
    vehicle_count = Column(Integer, nullable=False)
    avg_speed_kmh = Column(Float, nullable=False)
    traffic_density = Column(Float, nullable=False)
    congestion_level = Column(String(20), nullable=False)
    recorded_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)


class UtilitiesRecord(Base):
    __tablename__ = "utilities_records"

    utility_id = Column(String(20), primary_key=True, index=True)
    state = Column(String(50), nullable=False)
    district = Column(String(50), nullable=False, index=True)
    local_body = Column(String(80), nullable=False, index=True)
    local_body_type = Column(String(40), nullable=False)
    local_area = Column(String(120), nullable=False)
    monitoring_location = Column(String(150), nullable=False)
    meter_id = Column(String(40), nullable=False, unique=True, index=True)
    previous_reading_kwh = Column(Float, nullable=False)
    current_reading_kwh = Column(Float, nullable=False)
    consumption_diff_kwh = Column(Float, nullable=False)
    energy_consumption_kw = Column(Float, nullable=False)
    unit = Column(String(10), default="kWh", nullable=False)
    consumption_level = Column(String(20), nullable=False)
    meter_status = Column(String(30), nullable=False)
    reading_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    data_source = Column(String(80), nullable=False)
    data_quality = Column(String(60), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)


class UtilitiesHistory(Base):
    __tablename__ = "utilities_history"

    id = Column(Integer, primary_key=True, index=True)
    utility_id = Column(String(20), nullable=False, index=True)
    meter_id = Column(String(40), nullable=False, index=True)
    local_body = Column(String(80), nullable=False)
    local_area = Column(String(120), nullable=False)
    previous_reading_kwh = Column(Float, nullable=False)
    current_reading_kwh = Column(Float, nullable=False)
    consumption_diff_kwh = Column(Float, nullable=False)
    consumption_level = Column(String(20), nullable=False)
    recorded_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)


class PublicSafetyIncident(Base):
    __tablename__ = "public_safety_incidents"

    incident_id = Column(String(20), primary_key=True, index=True)
    state = Column(String(50), nullable=False)
    district = Column(String(50), nullable=False, index=True)
    local_body = Column(String(80), nullable=False, index=True)
    local_body_type = Column(String(40), nullable=False)
    local_area = Column(String(120), nullable=False)
    incident_location = Column(String(150), nullable=False)
    road_or_landmark = Column(String(150), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    incident_category = Column(String(60), nullable=False)
    incident_description = Column(Text, nullable=False)
    severity = Column(String(20), nullable=False)
    incident_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    incident_status = Column(String(30), nullable=False)
    data_source = Column(String(80), nullable=False)
    verification_status = Column(String(40), nullable=False)
    data_label = Column(String(60), nullable=False)


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    domain = Column(String(40), nullable=False, index=True)
    local_body = Column(String(80), nullable=False)
    location_detail = Column(String(150), nullable=False)
    severity = Column(String(20), nullable=False)
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    status = Column(String(20), default="Active", nullable=False)


class JobRun(Base):
    __tablename__ = "job_runs"

    id = Column(Integer, primary_key=True, index=True)
    job_name = Column(String(80), nullable=False, index=True)
    status = Column(String(30), nullable=False)
    last_run_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    details = Column(Text, nullable=True)
