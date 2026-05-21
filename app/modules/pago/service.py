# app/modules/pago/service.py
from fastapi import HTTPException, status
from datetime import datetime
from app.modules.pago.models import Pago
from app.modules.pago.schemas import PagoCreate, PagoWebhookUpdate
from app.modules.pago.unit_of_work import PagoUnitOfWork

class PagoService:
    def __init__(self, uow: PagoUnitOfWork):
        self.uow = uow

    def obtener_pago_por_pedido(self, pedido_id: int) -> Pago:
        pago = self.uow.repository.get_by_pedido_id(pedido_id)
        if not pago:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No se encontró ningún registro de pago para el pedido {pedido_id}."
            )
        return pago

    def registrar_intencion_pago(self, schema: PagoCreate) -> Pago:
        with self.uow:
            # 1. Validar que el pedido no posea un pago previo asignado (Relación 1:1)
            if self.uow.repository.get_by_pedido_id(schema.pedido_id):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"El pedido {schema.pedido_id} ya cuenta con una transacción de pago iniciada."
                )
            
            # 2. Validar restricciones de unicidad técnicas
            if self.uow.repository.get_by_idempotency_key(schema.idempotency_key):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="La clave de idempotencia ya fue procesada previamente."
                )

            if self.uow.repository.get_by_external_reference(schema.external_reference):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="La referencia externa de transaccion ya existe."
                )

            nuevo_pago = Pago(**schema.model_dump())
            self.uow.repository.create(nuevo_pago)
            self.uow.commit()
            self.uow.session.refresh(nuevo_pago)
            return nuevo_pago

    def procesar_notificacion_webhook(self, external_reference: str, schema: PagoWebhookUpdate) -> Pago:
        with self.uow:
            pago = self.uow.repository.get_by_external_reference(external_reference)
            if not pago:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Transacción con referencia externa '{external_reference}' no encontrada."
                )
            
            # Actualizar datos con la respuesta oficial de Mercado Pago
            pago.mp_payment_id = schema.mp_payment_id
            pago.mp_status = schema.mp_status.lower()
            pago.mp_status_detail = schema.mp_status_detail.lower() if schema.mp_status_detail else None
            pago.payment_method_id = schema.payment_method_id.lower() if schema.payment_method_id else None
            pago.updated_at = datetime.utcnow()
            
            self.uow.commit()
            self.uow.session.refresh(pago)
            
            # NOTA: En etapas posteriores de integración, desde aquí se podría disparar un servicio 
            # cruzado para cambiar automáticamente el estado del Pedido a 'CONFIRMADO' si el status es 'approved'.
            
            return pago