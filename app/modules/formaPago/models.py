from typing import List, Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

# Usamos TYPE_CHECKING para que el linter reconozca "Pedido" sin causar importación circular
if TYPE_CHECKING:
    from app.modules.pedido.models import Pedido


class FormaPago(SQLModel, table=True):
    __tablename__ = "forma_pago"
    
    # 1. CLAVE PRIMARIA SEMÁNTICA (VARCHAR(20) según el diagrama)
    codigo: str = Field(primary_key=True, max_length=20) # Ej: 'MERCADOPAGO', 'EFECTIVO'
    
    # 2. ATRIBUTOS ESPECÍFICOS
    descripcion: str = Field(max_length=80, nullable=False) # NN
    habilitado: bool = Field(default=True, nullable=False)   # NN, DEFAULT true
    
    # 3. RELACIÓN 1 A MUCHOS (Hacia Pedido)
    # Como una forma de pago puede estar en muchos pedidos, mapeamos una List["Pedido"]
    pedidos: List["Pedido"] = Relationship(back_populates="forma_pago")