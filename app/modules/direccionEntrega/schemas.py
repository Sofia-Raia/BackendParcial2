# app/modules/direccionEntrega/schemas.py

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class DireccionEntregaBase(BaseModel):
    alias: Optional[str] = Field(None, max_length=50, description="Ej: Casa, Trabajo")
    linea1: str = Field(..., description="Calle, número, etc.")
    linea2: Optional[str] = Field(None, description="Piso, departamento, datos extra")
    ciudad: str = Field(..., max_length=100)
    provincia: str = Field(..., max_length=100)
    codigo_postal: str = Field(..., max_length=10)
    latitud: Optional[float] = None
    longitud: Optional[float] = None

class DireccionEntregaCreate(DireccionEntregaBase):
    pass

class DireccionEntregaUpdate(BaseModel):
    alias: Optional[str] = Field(None, max_length=50)
    linea1: Optional[str] = None
    linea2: Optional[str] = None
    ciudad: Optional[str] = Field(None, max_length=100)
    provincia: Optional[str] = Field(None, max_length=100)
    codigo_postal: Optional[str] = Field(None, max_length=10)
    latitud: Optional[float] = None
    longitud: Optional[float] = None

class DireccionEntregaRead(DireccionEntregaBase):
    id: int
    usuario_id: int
    es_principal: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True