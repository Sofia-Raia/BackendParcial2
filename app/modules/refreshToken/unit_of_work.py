from sqlmodel import Session
from app.core.unit_of_work import UnitOfWork
from .repository import RefreshTokenRepository
from app.modules.usuario.repository import UsuarioRepository

class RefreshTokenUnitOfWork(UnitOfWork):
    def __init__(self, session: Session) -> None:
        super().__init__(session)
        self.tokens = RefreshTokenRepository(session)
        self.usuarios = UsuarioRepository(session)