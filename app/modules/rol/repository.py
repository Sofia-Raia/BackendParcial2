from sqlmodel import Session, select
from typing import Optional
from app.core.repository import BaseRepository
from .models import Rol

class RolRepository(BaseRepository[Rol]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Rol)

    def get_by_nombre(self, nombre: str) -> Optional[Rol]:
        """Busca un rol por su nombre exacto (ignorando los eliminados lógicamente)."""
        statement = (
            select(Rol)
            .where(Rol.nombre == nombre)
            .where(Rol.deleted_at.is_(None))  # type: ignore[union-attr]
        )
        return self.session.exec(statement).first()