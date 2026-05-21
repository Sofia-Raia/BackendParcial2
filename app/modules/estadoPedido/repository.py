
# app/modules/estadoPedido/repository.py
from sqlmodel import Session, select
from typing import List
from app.core.repository import BaseRepository
from .models import EstadoPedido

class EstadoPedidoRepository(BaseRepository[EstadoPedido]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, EstadoPedido)

    def get_sorted_by_orden(self) -> List[EstadoPedido]:
        """Retorna todos los estados ordenados según su secuencia lógica."""
        statement = select(EstadoPedido).order_by(EstadoPedido.orden)
        return self.session.exec(statement).all()