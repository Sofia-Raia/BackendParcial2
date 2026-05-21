# app/modules/pedido/repository.py
from sqlmodel import Session, select
from typing import Sequence, Optional
from app.core.repository import BaseRepository
from .models import Pedido
from app.modules.detallePedido.models import DetallePedido
from app.modules.historialEstadoPedido.models import HistorialEstadoPedido

class PedidoRepository(BaseRepository[Pedido]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Pedido)

    def get_all_by_usuario(self, usuario_id: int, offset: int = 0, limit: int = 50) -> Sequence[Pedido]:
        statement = (
            select(Pedido)
            .where(Pedido.usuario_id == usuario_id)
            .order_by(Pedido.created_at.desc()) # type: ignore
            .offset(offset)
            .limit(limit)
        )
        return self.session.exec(statement).all()

    def get_all_pedidos(self, offset: int = 0, limit: int = 50) -> Sequence[Pedido]:
        statement = select(Pedido).order_by(Pedido.created_at.desc()).offset(offset).limit(limit) # type: ignore
        return self.session.exec(statement).all()

class DetallePedidoRepository(BaseRepository[DetallePedido]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, DetallePedido)

class HistorialEstadoPedidoRepository(BaseRepository[HistorialEstadoPedido]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, HistorialEstadoPedido)