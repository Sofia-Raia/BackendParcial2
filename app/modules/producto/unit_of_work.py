# app/modules/producto/unit_of_work.py
from sqlmodel import Session
from app.core.unit_of_work import UnitOfWork
from .repository import ProductoRepository
from app.modules.categoria.repository import CategoriaRepository
# Asumimos que IngredienteRepository existe o existirá pronto
from app.modules.ingrediente.repository import IngredienteRepository

class ProductoUnitOfWork(UnitOfWork):
    def __init__(self, session: Session) -> None:
        super().__init__(session)
        self.productos = ProductoRepository(session)
        self.categorias = CategoriaRepository(session)
        self.ingredientes = IngredienteRepository(session)