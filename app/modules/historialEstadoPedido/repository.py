from sqlmodel import Session
from app.core.repository import BaseRepository
from .models import HistorialEstadoPedido

class HistorialEstadoPedidoRepository(BaseRepository[HistorialEstadoPedido]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, HistorialEstadoPedido)
        
    # El Audit Trail es Append-Only (solo INSERTs).
    # Las consultas se hacen generalmente desde la cabecera del Pedido.