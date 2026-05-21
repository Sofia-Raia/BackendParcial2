# app/modules/formaPago/schemas.py
from pydantic import BaseModel, Field
from typing import Optional

class FormaPagoBase(BaseModel):
    codigo: str = Field(..., max_length=20, description="Código único, ej: EFECTIVO, MERCADOPAGO")
    descripcion: str = Field(..., max_length=80)
    habilitado: bool = True

class FormaPagoCreate(FormaPagoBase):
    pass

class FormaPagoUpdate(BaseModel):
    descripcion: Optional[str] = Field(None, max_length=80)
    habilitado: Optional[bool] = None

class FormaPagoRead(FormaPagoBase):
    class Config:
        from_attributes = True

