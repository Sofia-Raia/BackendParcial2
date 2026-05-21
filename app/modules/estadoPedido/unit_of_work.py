# app/modules/estadoPedido/unit_of_work.py
from sqlmodel import Session
from app.core.unit_of_work import UnitOfWork
from .repository import EstadoPedidoRepository

class EstadoPedidoUnitOfWork(UnitOfWork):
    def __init__(self, session: Session) -> None:
        super().__init__(session)
        self.estados = EstadoPedidoRepository(session)