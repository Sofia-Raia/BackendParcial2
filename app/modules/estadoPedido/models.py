from typing import List, Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

# Usamos TYPE_CHECKING para que el linter reconozca "Pedido" e "HistorialEstadoPedido" sin bucles
if TYPE_CHECKING:
    from app.modules.pedido.models import Pedido
    from app.modules.historialEstadoPedido.models import HistorialEstadoPedido


class EstadoPedido(SQLModel, table=True):
    __tablename__ = "estado_pedido"
    
    # =========================================================================
    # 1. CLAVE PRIMARIA SEMÁNTICA
    # =========================================================================
    # Almacena códigos únicos legibles (ej: 'PENDIENTE', 'CONFIRMADO'). Max 20 chars.
    codigo: str = Field(primary_key=True, max_length=20)
    
    # =========================================================================
    # 2. ATRIBUTOS ESPECÍFICOS DEL DIAGRAMA
    # =========================================================================
    descripcion: str = Field(max_length=80, nullable=False) # Nombre legible (ej: "En Preparación")
    orden: int = Field(nullable=False) # Para controlar la secuencia lógica (1, 2, 3...)
    es_terminal: bool = Field(nullable=False) # Determina si es un estado final (ej: ENTREGADO o CANCELADO)
    
    # =========================================================================
    # 3. VÍNCULOS VIRTUALES (RELATIONSHIPS DE SQLMODEL / ORM)
    # =========================================================================
    
    # Relación 1:N hacia Pedido. Mapea todos los pedidos que se encuentran actualmente en este estado.
    # Sincroniza con la propiedad 'estado_actual' de la entidad Pedido.
    pedidos: List["Pedido"] = Relationship(back_populates="estado_actual")
    
    # Relaciones 1:N virtuales hacia HistorialEstadoPedido (Trazabilidad).
    # Un mismo estado puede aparecer muchas veces en los historiales como punto de origen o de destino.
    historial_desde: List["HistorialEstadoPedido"] = Relationship(
        back_populates="estado_desde",
        sa_relationship_kwargs={"foreign_keys": "HistorialEstadoPedido.estado_desde_codigo"}
    )
    
    historial_hacia: List["HistorialEstadoPedido"] = Relationship(
        back_populates="estado_hacia",
        sa_relationship_kwargs={"foreign_keys": "HistorialEstadoPedido.estado_hacia_codigo"}
    )
# =============================================================================
# EXPLICACIÓN DE LAS DOS RELACIONES ENTRE ESTADOPEDIDO Y HISTORIALESTADOPEDIDO:
# Representa la trazabilidad del pedido:
# 1. ESTADO_DESDE: Registra el estado anterior (origen) de la orden.
# 2. ESTADO_HACIA: Registra el nuevo estado (destino) al que transiciona.
# Esto permite auditar los movimientos exactos del flujo de la máquina de estados 
# (FSM) y calcular tiempos de demora (ej: cuánto tardó de CONFIRMADO a EN_PREPARACION).
# =============================================================================