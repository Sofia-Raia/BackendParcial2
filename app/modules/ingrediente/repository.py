# app/modules/ingrediente/repository.py
from sqlmodel import Session, select
from typing import Sequence
from app.core.repository import BaseRepository
from .models import Ingrediente

class IngredienteRepository(BaseRepository[Ingrediente]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Ingrediente)

    def get_all_active(self, offset: int = 0, limit: int = 50) -> Sequence[Ingrediente]:
        """Solo devuelve ingredientes no eliminados lógicamente."""
        statement = select(Ingrediente).where(Ingrediente.deleted_at.is_(None))
        return self.session.exec(statement.offset(offset).limit(limit)).all()