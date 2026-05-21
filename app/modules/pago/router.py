
from fastapi import APIRouter, Depends, status
from sqlmodel import Session
from app.core.database import get_session
from app.modules.pago.schemas import PagoCreate, PagoResponse, PagoWebhookUpdate
from app.modules.pago.unit_of_work import PagoUnitOfWork
from app.modules.pago.service import PagoService

router = APIRouter(prefix="/pagos", tags=["Pagos"])

def get_pago_service(db: Session = Depends(get_session)) -> PagoService:
    return PagoService(PagoUnitOfWork(db))

@router.get("/pedido/{pedido_id}", response_model=PagoResponse)
def obtener_pago_de_pedido(pedido_id: int, service: PagoService = Depends(get_pago_service)):
    return service.obtener_pago_por_pedido(pedido_id)

@router.post("/", response_model=PagoResponse, status_code=status.HTTP_201_CREATED)
def iniciar_pago(payload: PagoCreate, service: PagoService = Depends(get_pago_service)):
    return service.registrar_intencion_pago(payload)

@router.post("/webhook/{external_reference}", response_model=PagoResponse)
def recibir_notificacion_mercado_pago(
    external_reference: str, 
    payload: PagoWebhookUpdate, 
    service: PagoService = Depends(get_pago_service)
):
    return service.procesar_notificacion_webhook(external_reference, payload)