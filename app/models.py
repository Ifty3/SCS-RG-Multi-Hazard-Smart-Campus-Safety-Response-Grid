from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Enum, Index
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime
import enum

Base = declarative_base()

class ZoneStatus(str, enum.Enum):
    SAFE = "SAFE"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"
    OFFLINE = "OFFLINE"

class UserRole(str, enum.Enum):
    STAFF = "STAFF"
    ADMIN = "ADMIN"

class Zone(Base):
    __tablename__ = "zones"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    location = Column(String(100))
    api_key_hash = Column(String(255), nullable=False)
    last_heartbeat = Column(DateTime, default=datetime.utcnow)
    is_manual_override = Column(Integer, default=0)

    readings = relationship("Reading", back_populates="zone", cascade="all, delete-orphan")
    incidents = relationship("Incident", back_populates="zone")

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.STAFF)

    acknowledgments = relationship("Acknowledgment", back_populates="user")

class Reading(Base):
    __tablename__ = "readings"
    id = Column(Integer, primary_key=True, index=True)
    zone_id = Column(Integer, ForeignKey("zones.id", ondelete="CASCADE"), nullable=False)
    fire_raw = Column(Integer)
    gas_raw = Column(Float)
    water_raw = Column(Float)
    pir_raw = Column(Integer)
    risk_score = Column(Float)
    state = Column(Enum(ZoneStatus), default=ZoneStatus.SAFE)
    created_at = Column(DateTime, default=datetime.utcnow)

    zone = relationship("Zone", back_populates="readings")

    __table_args__ = (
        Index("idx_reading_zone_created", "zone_id", "created_at"),
    )

class Incident(Base):
    __tablename__ = "incidents"
    id = Column(Integer, primary_key=True, index=True)
    zone_id = Column(Integer, ForeignKey("zones.id", ondelete="RESTRICT"), nullable=False)
    hazard_type = Column(String(20))
    triggered_by = Column(String(20), default="sensor")
    status = Column(String(15), default="OPEN")  # OPEN, ACKNOWLEDGED, RESOLVED
    started_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    zone = relationship("Zone", back_populates="incidents")
    acknowledgments = relationship("Acknowledgment", back_populates="incident")

    __table_args__ = (
        Index("idx_incident_status_created", "status", "started_at"),
    )

class Acknowledgment(Base):
    __tablename__ = "acknowledgments"
    id = Column(Integer, primary_key=True, index=True)
    # 🔥 এখানে unique=True যোগ করা হয়েছে (Test Case 7-b এর জন্য)
    incident_id = Column(Integer, ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False, unique=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    acknowledged_at = Column(DateTime, default=datetime.utcnow)

    incident = relationship("Incident", back_populates="acknowledgments")
    user = relationship("User", back_populates="acknowledgments")