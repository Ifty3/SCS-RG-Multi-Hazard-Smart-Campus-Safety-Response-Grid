from fastapi import Depends, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models import User, UserRole, Zone

async def get_current_user(
    db: AsyncSession = Depends(get_db),
    x_user_id: int = Header(None, alias="X-User-Id"),
    x_user_role: str = Header(None, alias="X-User-Role")
) -> User:
    if not x_user_id or not x_user_role:
        raise HTTPException(status_code=401, detail="Missing user credentials")
    
    result = await db.execute(select(User).where(User.id == x_user_id))
    user = result.scalar_one_or_none()
    
    if not user or user.role.value != x_user_role:
        raise HTTPException(status_code=403, detail="Invalid user role")
    return user

async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

async def verify_zone(
    db: AsyncSession = Depends(get_db),
    x_api_key: str = Header(None, alias="X-API-Key")
) -> Zone:
    if not x_api_key:
        raise HTTPException(status_code=401, detail="Missing API Key")
    
    result = await db.execute(select(Zone).where(Zone.api_key_hash == x_api_key))
    zone = result.scalar_one_or_none()
    if not zone:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return zone