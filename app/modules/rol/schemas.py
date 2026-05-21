from pydantic import BaseModel, Field
from typing import Optional, Generic, TypeVar, List
from datetime import datetime

T = TypeVar("T")

class RespuestaEstandar(BaseModel, Generic[T]):
    message: str
    data: T

# ── Schemas base ──────────────────────────────────────────────────────────────

class RolBase(BaseModel):
    nombre: str = Field(..., max_length=50, description="Nombre único del rol (ej: ADMIN, CAJERO)")
    descripcion: Optional[str] = Field(default=None, max_length=255)
    activo: bool = Field(default=True, description="Indica si el rol está operativo")

# ── Create / Update ───────────────────────────────────────────────────────────

class RolCreate(RolBase):
    """Schema para crear un nuevo rol."""
    pass

class RolUpdate(BaseModel):
    """Schema para actualizar un rol. Todos los campos son opcionales."""
    nombre: Optional[str] = Field(None, max_length=50)
    descripcion: Optional[str] = Field(None, max_length=255)
    activo: Optional[bool] = None

# ── Read ──────────────────────────────────────────────────────────────────────

class RolRead(RolBase):
    """Vista de salida del rol para la API."""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True