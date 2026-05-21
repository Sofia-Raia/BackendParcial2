
from sqlmodel import Session, select
from app.modules.pago.models import Pago

class PagoRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, pago_id: int) -> Pago | None:
        return self.session.get(Pago, pago_id)

    def get_by_pedido_id(self, pedido_id: int) -> Pago | None:
        statement = select(Pago).where(Pago.pedido_id == pedido_id)
        return self.session.exec(statement).first()

    def get_by_external_reference(self, external_reference: str) -> Pago | None:
        statement = select(Pago).where(Pago.external_reference == external_reference)
        return self.session.exec(statement).first()

    def get_by_idempotency_key(self, idempotency_key: str) -> Pago | None:
        statement = select(Pago).where(Pago.idempotency_key == idempotency_key)
        return self.session.exec(statement).first()

    def create(self, pago: Pago) -> Pago:
        self.session.add(pago)
        return pago