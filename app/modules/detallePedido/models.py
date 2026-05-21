from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

# Evitamos acoplamientos circulares en el editor para las entidades relacionadas
if TYPE_CHECKING:
    from app.modules.pedido.models import Pedido
    # Asumimos que Producto vive en tu módulo de catálogo correspondiente
    from app.modules.producto.models import Producto 


class DetallePedido(SQLModel, table=True):
    __tablename__ = "detalle_pedido"
    
    # =========================================================================
    # 1. CLAVE PRIMARIA
    # =========================================================================
    id: Optional[int] = Field(default=None, primary_key=True)
    
    # =========================================================================
    # 2. CLAVES FORÁNEAS (RELACIONES FÍSICAS EN LA BASE DE DATOS)
    # =========================================================================
    
    # FK hacia el pedido cabecera. Si se llega a eliminar el pedido, sus detalles caen en cascada.
    pedido_id: int = Field(foreign_key="pedido.id", nullable=False)
    
    # FK hacia el producto que compró el cliente.
    producto_id: int = Field(foreign_key="producto.id", nullable=False)
    
    # =========================================================================
    # 3. ATRIBUTOS ESPECÍFICOS (SNAPSHOTS Y CANTIDADES)
    # =========================================================================
    
    # Cantidad de unidades de este ítem (Debe ser mayor a 0)
    cantidad: int = Field(nullable=False, ge=0) 
    
    # Snapshot: precio unitario congelado del producto en el momento exacto de la compra (DECIMAL(10,2) en MySQL)
    precio_unitario: float = Field(nullable=False, ge=0)
    
    # subtotal_item guarda el resultado de (cantidad * precio_unitario) para auditoría e indexación directa
    subtotal_item: float = Field(nullable=False, ge=0)
    
    # =========================================================================
    # 4. VÍNCULOS VIRTUALES (RELATIONSHIPS DE SQLMODEL / ORM)
    # =========================================================================
    
    # Relación inversa Many-to-One hacia la cabecera del Pedido. Sincroniza con 'detalles' en Pedido.
    pedido: "Pedido" = Relationship(back_populates="detalles")
    
    # Relación Many-to-One unidireccional hacia Producto para poder consultar su nombre, foto, etc.
    producto: "Producto" = Relationship()