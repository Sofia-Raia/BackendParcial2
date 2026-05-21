from datetime import datetime
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

# Evitamos referencias circulares con el módulo de pedido en el editor
if TYPE_CHECKING:
    from app.modules.pedido.models import Pedido


class Pago(SQLModel, table=True):
    __tablename__ = "pago"
    
    # =========================================================================
    # 1. CLAVE PRIMARIA
    # =========================================================================
    id: Optional[int] = Field(default=None, primary_key=True)
    
    # =========================================================================
    # 2. CLAVES FORÁNEAS (RELACIONES FÍSICAS EN LA BASE DE DATOS)
    # =========================================================================
    
    # FK única hacia Pedido. Al ser UNIQUE garantiza físicamente la relación 1:1 
    # (Un pedido tiene un solo pago asignado). Es obligatorio (nullable=False).
    pedido_id: int = Field(foreign_key="pedido.id", unique=True, nullable=False)
    
    # =========================================================================
    # 3. ATRIBUTOS ESPECÍFICOS DE LA INTEGRACIÓN (MERCADO PAGO)
    # =========================================================================
    
    # ID transaccional que devuelve Mercado Pago (ej: mp_payment_id). Es único pero opcional al principio.
    mp_payment_id: Optional[int] = Field(default=None, unique=True, nullable=True)
    
    # Estado del pago devuelto por la API (ej: 'approved', 'pending', 'rejected')
    mp_status: Optional[str] = Field(default=None, max_length=30)
    
    # Detalle del estado (ej: 'accredited', 'cc_rejected_bad_filled_card')
    mp_status_detail: Optional[str] = Field(default=None, max_length=100)
    
    # Referencia externa que enviamos a la pasarela para identificar la orden en nuestro sistema
    external_reference: str = Field(max_length=100, unique=True, nullable=False)
    
    # Clave de idempotencia para asegurar que una petición no se procese dos veces por error de red
    idempotency_key: str = Field(max_length=100, unique=True, nullable=False)
    
    # Monto final cobrado (Mapea a DECIMAL(10,2) en MySQL)
    transaction_amount: float = Field(nullable=False, ge=0)
    
    # ID del método utilizado (ej: 'visa', 'master', 'account_money')
    payment_method_id: Optional[str] = Field(default=None, max_length=50)
    
    # =========================================================================
    # 4. AUDITORÍA
    # =========================================================================
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # =========================================================================
    # 5. VÍNCULOS VIRTUALES (RELATIONSHIPS DE SQLMODEL / ORM)
    # =========================================================================
    
    # Relación inversa 1:1 hacia Pedido. Sincroniza de forma exacta con la propiedad 'pago' en Pedido.
    pedido: "Pedido" = Relationship(back_populates="pago")