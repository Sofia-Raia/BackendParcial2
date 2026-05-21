from datetime import datetime
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

# Evitamos referencias circulares en el editor
if TYPE_CHECKING:
    from app.modules.pedido.models import Pedido
    from app.modules.estadoPedido.models import EstadoPedido
    from app.modules.usuario.models import Usuario


class HistorialEstadoPedido(SQLModel, table=True):
    __tablename__ = "historial_estado_pedido"
    
    # =========================================================================
    # 1. CLAVE PRIMARIA
    # =========================================================================
    id: Optional[int] = Field(default=None, primary_key=True)
    
    # =========================================================================
    # 2. CLAVES FORÁNEAS (RELACIONES FÍSICAS EN LA BASE DE DATOS)
    # =========================================================================
    
    # FK hacia el pedido que está cambiando de estado (Obligatorio, borrado en cascada)
    pedido_id: int = Field(foreign_key="pedido.id", nullable=False)
    
    # FK del estado Origen. Es Optional (NULL) porque el primer historial no viene de ningún lado.
    estado_desde_codigo: Optional[str] = Field(default=None, foreign_key="estado_pedido.codigo", max_length=20)
    
    # FK del estado Destino. Es obligatorio (nullable=False) porque siempre transiciona hacia un estado nuevo.
    estado_hacia_codigo: str = Field(foreign_key="estado_pedido.codigo", nullable=False, max_length=20)
    
    # FK hacia Usuario. Indica qué empleado o administrador ejecutó o validó este cambio de estado.
    usuario_id: int = Field(foreign_key="usuario.id", nullable=False)
    
    # =========================================================================
    # 3. ATRIBUTOS ESPECÍFICOS DEL DIAGRAMA
    # =========================================================================
    motivo: Optional[str] = Field(default=None) # TEXT en MySQL (Obligatorio si el estado_hacia es CANCELADO)
    
    # =========================================================================
    # 4. AUDITORÍA (Mapea el TIMESTAMPTZ como append-only)
    # =========================================================================
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # =========================================================================
    # 5. VÍNCULOS VIRTUALES (RELATIONSHIPS DE SQLMODEL / ORM)
    # =========================================================================
    
    # Relación inversa Many-to-One hacia Pedido
    pedido: "Pedido" = Relationship(back_populates="historial_estados")
    
    # Relación Many-to-One hacia el Estado de Origen
    estado_desde: Optional["EstadoPedido"] = Relationship(
        back_populates="historial_desde",
        sa_relationship_kwargs={"foreign_keys": "HistorialEstadoPedido.estado_desde_codigo"}
    )
    
    # Relación Many-to-One hacia el Estado de Destino
    estado_hacia: "EstadoPedido" = Relationship(
        back_populates="historial_hacia",
        sa_relationship_kwargs={"foreign_keys": "HistorialEstadoPedido.estado_hacia_codigo"}
    )
    
    # Relación Many-to-One hacia Usuario (El operador que modificó el estado)
    usuario: "Usuario" = Relationship(back_populates="estados_modificados")