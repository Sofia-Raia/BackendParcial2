
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class PagoBase(BaseModel):
    pedido_id: int = Field(..., description="ID del pedido asociado")
    external_reference: str = Field(..., max_length=100, description="Referencia interna de la transacción")
    idempotency_key: str = Field(..., max_length=100, description="Clave única para evitar procesamiento duplicado")
    transaction_amount: float = Field(..., gte=0, description="Monto total cobrado")

class PagoCreate(PagoBase):
    pass

class PagoWebhookUpdate(BaseModel):
    mp_payment_id: int = Field(..., description="ID transaccional devuelto por Mercado Pago")
    mp_status: str = Field(..., max_length=30, description="Estado (ej: 'approved', 'rejected')")
    mp_status_detail: str | None = Field(default=None, max_length=100, description="Detalle del estado")
    payment_method_id: str | None = Field(default=None, max_length=50, description="Método (ej: 'visa', 'master')")

class PagoResponse(PagoBase):
    id: int
    mp_payment_id: int | None = None
    mp_status: str | None = None
    mp_status_detail: str | None = None
    payment_method_id: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)