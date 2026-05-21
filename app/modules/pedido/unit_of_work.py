# app/modules/pedido/unit_of_work.py
from sqlmodel import Session
from app.core.unit_of_work import UnitOfWork
from .repository import PedidoRepository, DetallePedidoRepository, HistorialEstadoPedidoRepository
from app.modules.producto.repository import ProductoRepository
from app.modules.estadoPedido.repository import EstadoPedidoRepository

class PedidoUnitOfWork(UnitOfWork):
    def __init__(self, session: Session) -> None:
        super().__init__(session)
        # Centralizamos los repositorios involucrados en la transacción de venta
        self.pedidos = PedidoRepository(session)
        self.detalles = DetallePedidoRepository(session)
        self.historial = HistorialEstadoPedidoRepository(session)
        self.productos = ProductoRepository(session)
        self.estados = EstadoPedidoRepository(session)