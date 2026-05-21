from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# ── SCHEMAS PARA HISTORIAL (AUDIT TRAIL) ──────────────────────────────────────
class HistorialEstadoPedidoRead(BaseModel):
    id: int
    estado_desde_codigo: Optional[str] = None
    estado_hacia_codigo: str
    usuario_id: int
    justificacion: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True