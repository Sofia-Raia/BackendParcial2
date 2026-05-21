# app/modules/producto/repository.py
from sqlmodel import Session, select
from typing import Optional, Sequence
from app.core.repository import BaseRepository
from .models import Producto

class ProductoRepository(BaseRepository[Producto]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Producto)

    def get_all_active(
        self, 
        offset: int = 0, 
        limit: int = 50, 
        nombre: Optional[str] = None,
        categoria_id: Optional[int] = None,
        disponible: Optional[bool] = None
    ) -> Sequence[Producto]:
        """
        Filtros requeridos por el parcial: búsqueda por texto, categoría y disponibilidad.
        """
        statement = select(Producto).where(Producto.deleted_at.is_(None))
        
        if nombre:
            statement = statement.where(Producto.nombre.contains(nombre))
            
        if disponible is not None:
            statement = statement.where(Producto.disponible == disponible)
            
        if categoria_id:
            # Filtro por relación N:M usando JOIN implícito en SQLModel
            statement = statement.where(Producto.categorias.any(id=categoria_id)) # type: ignore
            
        return self.session.exec(statement.offset(offset).limit(limit)).all()