from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class IngestPayload(BaseModel):
    zone_id: str
    fire: int = Field(ge=0, le=1)
    gas: float = Field(ge=0.0, le=1000.0)
    water: float = Field(ge=0.0, le=50.0)
    pir: int = Field(ge=0, le=1)

class ZoneStatusResponse(BaseModel):
    id: int
    name: str
    state: str
    risk_score: float
    last_heartbeat: Optional[datetime]
    fire: Optional[int] = 0
    gas: Optional[float] = 0.0
    water: Optional[float] = 0.0
    pir: Optional[int] = 0

class IncidentResponse(BaseModel):
    id: int
    zone: str
    hazard: str
    status: str
    started_at: datetime
    resolved_at: Optional[datetime]
    acknowledged_by: Optional[int]

class AdminOverridePayload(BaseModel):
    zone_id: int
    state: str  # "CRITICAL" or "SAFE"

# Admin Manage Users & Zones
class UserCreate(BaseModel):
    username: str
    password_hash: str
    role: str = "STAFF"

class UserUpdate(BaseModel):
    role: str

class ZoneCreate(BaseModel):
    name: str
    location: str
    api_key_hash: str