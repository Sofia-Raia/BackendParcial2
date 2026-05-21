from pydantic import BaseModel, Field
from typing import Optional, Generic, TypeVar, List
from datetime import datetime

T = TypeVar("T")

class RespuestaEstandar(BaseModel, Generic[T]):
    message: str
    data: T

# ── Schemas base ──────────────────────────────────────────────────────────────

class RefreshTokenBase(BaseModel):
    usuario_id: int = Field(..., gt=0, description="ID del dueño del token")
    expires_at: datetime = Field(..., description="Fecha de expiración real del token")

# ── Create ────────────────────────────────────────────────────────────────────

class RefreshTokenCreate(RefreshTokenBase):
    """Schema para registrar un token recién emitido por el sistema de Auth."""
    token_hash: str = Field(..., max_length=64, description="Hash SHA-256 del token")

# ── Read ──────────────────────────────────────────────────────────────────────

class RefreshTokenRead(RefreshTokenBase):
    """Vista de salida del token para auditoría."""
    id: int
    token_hash: str
    created_at: datetime
    revoked_at: Optional[datetime] = None

    class Config:
        from_attributes = True