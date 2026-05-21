from pydantic import BaseModel, Field

# ── SCHEMAS PARA DETALLES (SNAPSHOT PATTERN) ──────────────────────────────────
class DetallePedidoCreate(BaseModel):
    producto_id: int = Field(..., gt=0)
    cantidad: int = Field(..., gt=0)

class DetallePedidoRead(BaseModel):
    id: int
    producto_id: int
    cantidad: int
    precio_unitario: float
    subtotal_item: float

    class Config:
        from_attributes = True