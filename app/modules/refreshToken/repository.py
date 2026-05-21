from sqlmodel import Session, select
from typing import List, Optional
from datetime import datetime, timezone
from app.core.repository import BaseRepository
from .models import RefreshToken

class RefreshTokenRepository(BaseRepository[RefreshToken]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, RefreshToken)

    def get_by_hash(self, token_hash: str) -> Optional[RefreshToken]:
        """Busca un token específico por su hash de seguridad."""
        statement = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        return self.session.exec(statement).first()

    def get_active_by_usuario(self, usuario_id: int) -> List[RefreshToken]:
        """Devuelve todos los tokens de un usuario que no estén revocados ni expirados."""
        ahora = datetime.now(timezone.utc)
        statement = (
            select(RefreshToken)
            .where(RefreshToken.usuario_id == usuario_id)
            .where(RefreshToken.revoked_at.is_(None)) # type: ignore[union-attr]
            .where(RefreshToken.expires_at > ahora)
        )
        return self.session.exec(statement).all()