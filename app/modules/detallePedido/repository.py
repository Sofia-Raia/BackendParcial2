from sqlmodel import Session
from app.core.repository import BaseRepository
from .models import DetallePedido

class DetallePedidoRepository(BaseRepository[DetallePedido]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, DetallePedido)
        
    # No se requieren métodos extra por ahora, el CRUD básico (add, get) es suficiente
    # ya que la cabecera del Pedido trae los detalles asociados automáticamente via lazy='selectin'.