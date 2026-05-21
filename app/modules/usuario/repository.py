from sqlmodel import Session, select
from typing import Optional
from app.core.repository import BaseRepository
from .models import Usuario

class UsuarioRepository(BaseRepository[Usuario]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Usuario)

    def get_by_email(self, email: str) -> Optional[Usuario]:
        """Busca un usuario por su email exacto."""
        statement = (
            select(Usuario)
            .where(Usuario.email == email)
            .where(Usuario.deleted_at.is_(None))  # type: ignore[union-attr]
        )
        return self.session.exec(statement).first()