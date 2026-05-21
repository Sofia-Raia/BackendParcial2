from datetime import datetime
from typing import List, Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

# Importamos las entidades del Dominio 3 que ya tenemos resueltas
from app.modules.formaPago.models import FormaPago

# Evitamos referencias circulares y errores del editor con los otros módulos
if TYPE_CHECKING:
    from app.modules.usuario.models import Usuario
    from app.modules.direccionEntrega.models import DireccionEntrega
    from app.modules.estadoPedido.models import EstadoPedido
    from app.modules.detallePedido.models import DetallePedido
    from app.modules.pago.models import Pago
    from app.modules.historialEstadoPedido.models import HistorialEstadoPedido


class Pedido(SQLModel, table=True):
    __tablename__ = "pedido"
    
    # =========================================================================
    # 1. CLAVE PRIMARIA
    # =========================================================================
    id: Optional[int] = Field(default=None, primary_key=True)
    
    # =========================================================================
    # 2. CLAVES FORÁNEAS (RELACIONES FÍSICAS EN LA BASE DE DATOS)
    # =========================================================================
    
    # FK hacia la tabla Usuario. Indica qué cliente realizó la compra (Relación N:1).
    usuario_id: int = Field(foreign_key="usuario.id", nullable=False)
    
    # FK hacia la tabla DireccionEntrega. Es Optional (nullable=True) porque si el 
    # cliente elige "Take Away" (Retiro en el local), el pedido no lleva dirección (Relación N:1).
    direccion_id: Optional[int] = Field(default=None, foreign_key="direccion_entrega.id", nullable=True)
    
    # FK hacia la tabla EstadoPedido. Almacena el código de texto del estado actual del pedido (Relación N:1).
    estado_codigo: str = Field(foreign_key="estado_pedido.codigo", nullable=False, max_length=20)
    
    # FK hacia la tabla FormaPago. Almacena el código del método de pago elegido (Relación N:1).
    forma_pago_codigo: str = Field(foreign_key="forma_pago.codigo", nullable=False, max_length=20)
    
    # =========================================================================
    # 3. SNAPSHOT MONETARIO (Precios congelados al momento de la compra)
    # =========================================================================
    subtotal: float = Field(nullable=False, ge=0)
    descuento: float = Field(default=0.00, nullable=False, ge=0)
    costo_envio: float = Field(default=50.00, nullable=False, ge=0)
    total: float = Field(nullable=False, ge=0)
    
    # =========================================================================
    # 4. ATRIBUTOS GENERALES
    # =========================================================================
    notas: Optional[str] = Field(default=None) # Notas/Aclaraciones del cliente para el envío o la cocina
    
    # =========================================================================
    # 5. AUDITORÍA Y CONTROL
    # =========================================================================
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    deleted_at: Optional[datetime] = Field(default=None)
    
    # =========================================================================
    # 6. VÍNCULOS VIRTUALES (RELATIONSHIPS DE SQLMODEL / ORM)
    # =========================================================================
    
    # Relación inversa Many-to-One con FormaPago. Sincroniza con la propiedad 'pedidos' de FormaPago.
    forma_pago: FormaPago = Relationship(back_populates="pedidos")
    
    # Relación Many-to-One con Usuario. Nos permite acceder directamente a los datos del cliente que compró.
    usuario: "Usuario" = Relationship(back_populates="pedidos")
    
    # Relación Many-to-One con DireccionEntrega. Nos permite ver el destino físico del delivery si existiera.
    direccion: Optional["DireccionEntrega"] = Relationship()
    
    # Relación Many-to-One con EstadoPedido. Mapea el objeto completo del estado actual (ej: "EN_PREPARACION").
    estado_actual: "EstadoPedido" = Relationship(back_populates="pedidos")
    
    # Relación One-to-Many con DetallePedido. Contiene la lista de todos los productos y cantidades comprados en este pedido.
    detalles: List["DetallePedido"] = Relationship(back_populates="pedido")
    
    # Relación One-to-Many con HistorialEstadoPedido. Mapea la línea de tiempo completa con los cambios de estado del pedido.
    historial_estados: List["HistorialEstadoPedido"] = Relationship(back_populates="pedido")
    
    # Relación 1:1 virtual hacia la entidad Pago. Permite verificar de forma directa si el pedido ya fue abonado.
    pago: Optional["Pago"] = Relationship(back_populates="pedido")