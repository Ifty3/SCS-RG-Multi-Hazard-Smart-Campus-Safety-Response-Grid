from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timedelta

from app.database import get_db, engine
from app.models import Base, ZoneStatus, Incident, User, Zone, Acknowledgment, Reading
from app.schemas import IngestPayload, ZoneStatusResponse, IncidentResponse, AdminOverridePayload, UserCreate, ZoneCreate
from app.risk_engine import calculate_risk_score, get_state_from_score, apply_debounce
from app.websocket_manager import manager
from app.crud import *
from app.dependencies import verify_zone, get_current_user, require_admin

app = FastAPI(title="SCS-RG Backend", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Database tables checked/created successfully.")
    
    async with AsyncSession(engine) as db:
        zones = await get_all_zones(db)
        for zone in zones:
            latest = await get_latest_reading(db, zone.id)
            if latest and latest.state == ZoneStatus.CRITICAL:
                open_inc = await get_open_incident(db, zone.id)
                if not open_inc:
                    await create_incident(db, zone.id, "recovered_multi", "sensor")
                await manager.broadcast({"event": "STARTUP_RECOVERY", "zone": zone.name, "state": "CRITICAL"})
    print("✅ State recovery complete.")

async def trigger_actuator(zone_name: str, action: str):
    print(f"🔔 Actuator Triggered for {zone_name}: {action}")

# ========== INGEST ==========
@app.post("/api/v1/ingest", status_code=200)
async def ingest_data(
    payload: IngestPayload,
    background_tasks: BackgroundTasks,
    zone: Zone = Depends(verify_zone),
    db: AsyncSession = Depends(get_db)
):
    zone.last_heartbeat = datetime.utcnow()
    is_fire_real = apply_debounce(zone.id, payload.fire, threshold=5)
    risk_score = calculate_risk_score(
        fire=1 if is_fire_real else 0,
        gas=payload.gas,
        water=payload.water,
        pir=payload.pir
    )
    new_state = get_state_from_score(risk_score)
    
    new_reading = Reading(
        zone_id=zone.id,
        fire_raw=payload.fire,
        gas_raw=payload.gas,
        water_raw=payload.water,
        pir_raw=payload.pir,
        risk_score=risk_score,
        state=new_state
    )
    db.add(new_reading)
    await db.commit()
    await db.refresh(new_reading)
    
    if new_state == ZoneStatus.CRITICAL:
        open_inc = await get_open_incident(db, zone.id)
        if not open_inc:
            incident = await create_incident(db, zone.id, "multi_hazard", "sensor")
            background_tasks.add_task(trigger_actuator, zone.name, "ON")
            await manager.broadcast({
                "event": "NEW_INCIDENT",
                "zone": zone.name,
                "incident_id": incident.id,
                "state": "CRITICAL",
                "risk": risk_score
            })
    elif new_state == ZoneStatus.SAFE:
        open_inc = await get_open_incident(db, zone.id)
        if open_inc:
            await resolve_incident(db, open_inc.id)
            background_tasks.add_task(trigger_actuator, zone.name, "OFF")
            await manager.broadcast({"event": "INCIDENT_RESOLVED", "zone": zone.name})
    
    await manager.broadcast({
        "event": "STATE_UPDATE",
        "zone_id": zone.id,
        "zone_name": zone.name,
        "state": new_state.value,
        "risk_score": risk_score
    })
    
    return {"status": "ok", "zone": zone.name, "state": new_state.value, "risk": risk_score}

# ========== STATUS ==========
@app.get("/api/v1/zones/status", response_model=list[ZoneStatusResponse])
async def get_zone_status(db: AsyncSession = Depends(get_db)):
    return await get_all_zones_with_latest_status(db)

# ========== INCIDENTS HISTORY ==========
@app.get("/api/v1/incidents")
async def get_incident_history(
    start_date: str = None,
    end_date: str = None,
    db: AsyncSession = Depends(get_db)
):
    if not start_date or not end_date:
        end = datetime.utcnow()
        start = end - timedelta(days=7)
    else:
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
    
    incidents = await get_incidents_filtered(db, start, end)
    output = []
    for inc in incidents:
        ack = await db.execute(select(Acknowledgment).where(Acknowledgment.incident_id == inc.id))
        ack_obj = ack.scalar_one_or_none()
        output.append({
            "id": inc.id,
            "zone": inc.zone.name if inc.zone else "Unknown",
            "hazard": inc.hazard_type,
            "status": inc.status,
            "triggered_by": inc.triggered_by,
            "started": inc.started_at,
            "resolved": inc.resolved_at,
            "acknowledged_by": ack_obj.user_id if ack_obj else None
        })
    return output

# ========== ACKNOWLEDGE ==========
@app.post("/api/v1/incidents/{incident_id}/acknowledge")
async def acknowledge_incident_endpoint(
    incident_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    success = await acknowledge_incident(db, incident_id, current_user.id)
    if not success:
        raise HTTPException(status_code=409, detail="Already acknowledged")
    await manager.broadcast({"event": "ACKNOWLEDGED", "incident_id": incident_id})
    return {"status": "acknowledged", "user": current_user.username}

# ========== ADMIN OVERRIDE ==========
@app.post("/api/v1/admin/override")
async def admin_override(
    payload: AdminOverridePayload,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    zone = await db.get(Zone, payload.zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")
    
    new_state = ZoneStatus(payload.state)
    reading = Reading(
        zone_id=zone.id,
        fire_raw=-1,
        gas_raw=-1.0,
        water_raw=-1.0,
        pir_raw=-1,
        risk_score=100.0 if new_state == ZoneStatus.CRITICAL else 0.0,
        state=new_state
    )
    db.add(reading)
    
    if new_state == ZoneStatus.CRITICAL:
        open_inc = await get_open_incident(db, zone.id)
        if not open_inc:
            await create_incident(db, zone.id, "admin_override", "admin_override")
    else:
        open_inc = await get_open_incident(db, zone.id)
        if open_inc:
            await resolve_incident(db, open_inc.id)
    
    await db.commit()
    await manager.broadcast({
        "event": "ADMIN_OVERRIDE",
        "zone": zone.name,
        "state": new_state.value,
        "admin": admin.username
    })
    return {"status": "override applied", "zone": zone.name, "state": new_state.value}

# =====================================================
# 🛡️ ADMIN: MANAGE USERS (RBAC)
# =====================================================
@app.get("/api/admin/users")
async def list_users(
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(User))
    users = result.scalars().all()
    return [
        {"id": u.id, "username": u.username, "role": u.role.value}
        for u in users
    ]

@app.post("/api/admin/users")
async def create_user(
    payload: UserCreate,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    existing = await db.execute(select(User).where(User.username == payload.username))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Username already exists")
    new_user = User(
        username=payload.username,
        password_hash=payload.password_hash,
        role=UserRole(payload.role)
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return {"id": new_user.id, "username": new_user.username, "role": new_user.role.value}

@app.delete("/api/admin/users/{user_id}")
async def delete_user(
    user_id: int,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    await db.delete(user)
    await db.commit()
    return {"status": "deleted"}

# =====================================================
# 🛡️ ADMIN: MANAGE ZONES
# =====================================================
@app.post("/api/admin/zones")
async def create_zone(
    payload: ZoneCreate,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    existing = await db.execute(select(Zone).where(Zone.name == payload.name))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Zone name already exists")
    new_zone = Zone(
        name=payload.name,
        location=payload.location,
        api_key_hash=payload.api_key_hash
    )
    db.add(new_zone)
    await db.commit()
    await db.refresh(new_zone)
    return {"id": new_zone.id, "name": new_zone.name, "api_key": payload.api_key_hash}

@app.delete("/api/admin/zones/{zone_id}")
async def delete_zone(
    zone_id: int,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    zone = await db.get(Zone, zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")
    await db.delete(zone)
    await db.commit()
    return {"status": "deleted"}

# ========== WEBSOCKET ==========
@app.websocket("/ws/dashboard")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)