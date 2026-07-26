from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, and_
from sqlalchemy.exc import IntegrityError  # 🔥 ইম্পোর্ট করলাম
from sqlalchemy.orm import selectinload
from datetime import datetime, timedelta
from app.models import Zone, Reading, Incident, Acknowledgment, ZoneStatus
from typing import List, Optional

# ===================== ZONE & READING =====================
async def get_all_zones(db: AsyncSession) -> List[Zone]:
    result = await db.execute(select(Zone))
    return result.scalars().all()

async def get_latest_reading(db: AsyncSession, zone_id: int) -> Optional[Reading]:
    result = await db.execute(
        select(Reading)
        .where(Reading.zone_id == zone_id)
        .order_by(desc(Reading.created_at))
        .limit(1)
    )
    return result.scalar_one_or_none()

async def get_all_zones_with_latest_status(db: AsyncSession) -> List[dict]:
    zones = await get_all_zones(db)
    output = []
    for zone in zones:
        latest = await get_latest_reading(db, zone.id)
        state = ZoneStatus.OFFLINE
        risk_score = 0.0
        fire = 0
        gas = 0.0
        water = 0.0
        pir = 0
        
        if latest:
            time_diff = (datetime.utcnow() - zone.last_heartbeat).total_seconds()
            if time_diff > 15:
                state = ZoneStatus.OFFLINE
            else:
                state = latest.state
                risk_score = latest.risk_score
                # 🔥 Sensor Values যোগ করলাম
                fire = latest.fire_raw or 0
                gas = latest.gas_raw or 0.0
                water = latest.water_raw or 0.0
                pir = latest.pir_raw or 0
        else:
            state = ZoneStatus.OFFLINE
            
        output.append({
            "id": zone.id,
            "name": zone.name,
            "state": state.value,
            "risk_score": risk_score,
            "last_heartbeat": zone.last_heartbeat,
            # 🔥 নিচের ৪টি ফিল্ড যোগ করলাম (Schema-র সাথে মেলানো)
            "fire": fire,
            "gas": gas,
            "water": water,
            "pir": pir
        })
    return output

# ===================== INCIDENT =====================
async def create_incident(db: AsyncSession, zone_id: int, hazard_type: str, triggered_by: str = "sensor") -> Incident:
    incident = Incident(zone_id=zone_id, hazard_type=hazard_type, triggered_by=triggered_by)
    db.add(incident)
    await db.commit()
    await db.refresh(incident)
    return incident

async def get_open_incident(db: AsyncSession, zone_id: int) -> Optional[Incident]:
    result = await db.execute(
        select(Incident).where(Incident.zone_id == zone_id, Incident.status == "OPEN")
    )
    return result.scalar_one_or_none()

async def resolve_incident(db: AsyncSession, incident_id: int):
    incident = await db.get(Incident, incident_id)
    if incident and incident.status != "RESOLVED":
        incident.status = "RESOLVED"
        incident.resolved_at = datetime.utcnow()
        await db.commit()
        return True
    return False

async def get_incidents_filtered(db: AsyncSession, start_date: datetime, end_date: datetime) -> List[Incident]:
    result = await db.execute(
        select(Incident)
        .where(Incident.started_at.between(start_date, end_date))
        .order_by(desc(Incident.started_at))
        .options(selectinload(Incident.zone))
    )
    return result.scalars().all()

# ===================== ACKNOWLEDGMENT (Race-Condition Free) =====================
async def acknowledge_incident(db: AsyncSession, incident_id: int, user_id: int) -> bool:
    """
    দুজন স্টাফ একসাথে চাপলেও, UNIQUE CONSTRAINT এর কারণে
    ডেটাবেস লেভেলে শুধু একজন সফল হবে।
    """
    try:
        ack = Acknowledgment(incident_id=incident_id, user_id=user_id)
        db.add(ack)
        
        # ইনসিডেন্টের স্ট্যাটাস আপডেট
        incident = await db.get(Incident, incident_id)
        if incident:
            incident.status = "ACKNOWLEDGED"
        
        await db.commit()
        return True  # সফলভাবে অ্যাকনলেজ হয়েছে
        
    except IntegrityError:
        # 🔥 ডুপ্লিকেট কী Error (ইতিমধ্যে কেউ অ্যাকনলেজ করে ফেলেছে)
        await db.rollback()
        return False  # অ্যাকনলেজ হয়নি, আগেই হয়ে গেছে