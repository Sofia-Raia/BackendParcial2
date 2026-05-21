from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

# Importaciones de los esquemas desde sus respectivos submódulos relacionales
from app.modules.detallePedido.schemas import DetallePedidoCreate, DetallePedidoRead
from app.modules.historialEstadoPedido.schemas import HistorialEstadoPedidoRead

# ── SCHEMA PARA CREACIÓN DE PEDIDOS (CARRITO) ──────────────────────────────────
class PedidoCreate(BaseModel):
    direccion_id: Optional[int] = Field(None, description="Registrar el ID de dirección activa. Pasar None si se selecciona la opción de Take Away")
    forma_pago_codigo: str = Field(..., max_length=20, description="Código de la forma de pago elegida, ej: EFECTIVO")
    notas: Optional[str] = Field(None, description="Aclaraciones especiales del cliente para la preparación o la entrega")
    detalles: List[DetallePedidoCreate] = Field(..., min_length=1, description="Lista obligatoria de ítems cargados en el carrito")

# ── SCHEMA PARA LECTURA COMPLETA DE PEDIDOS ────────────────────────────────────
class PedidoRead(BaseModel):
    id: int
    usuario_id: int
    direccion_id: Optional[int]
    estado_codigo: str
    forma_pago_codigo: str
    subtotal: float
    descuento: float
    costo_envio: float
    total: float
    notas: Optional[str]
    created_at: datetime
    
    # Inclusión de las listas de datos relacionados para la UI del Frontend
    detalles: List[DetallePedidoRead] = []
    historial_estados: List[HistorialEstadoPedidoRead] = []

    class Config:
        from_attributes = True

# ── SCHEMA PARA CAMBIOS EN LA MÁQUINA DE ESTADOS (FSM) ──────────────────────────
class EstadoPedidoUpdate(BaseModel):
    nuevo_estado: str = Field(..., max_length=20, description="Siguiente código de estado válido en el flujo de la FSM")
    justificacion: Optional[str] = Field(None, description="Motivo obligatorio o aclaración sobre el cambio de estado actual")