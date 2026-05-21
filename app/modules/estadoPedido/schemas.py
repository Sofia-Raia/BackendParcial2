# app/modules/estadoPedido/schemas.py
from pydantic import BaseModel, Field
from typing import Optional

class EstadoPedidoBase(BaseModel):
    codigo: str = Field(..., max_length=20, description="Código semántico, ej: PENDIENTE, CONFIRMADO, EN_PREPARACION, ENTREGADO, CANCELADO")
    descripcion: str = Field(..., max_length=80)
    orden: int = Field(..., description="Orden lógico de secuencia")
    es_terminal: bool = Field(default=False, description="Indica si es un estado final de flujo")

class EstadoPedidoCreate(EstadoPedidoBase):
    pass

class EstadoPedidoUpdate(BaseModel):
    descripcion: Optional[str] = Field(None, max_length=80)
    orden: Optional[int] = None
    es_terminal: Optional[bool] = None

class EstadoPedidoRead(EstadoPedidoBase):
    class Config:
        from_attributes = True