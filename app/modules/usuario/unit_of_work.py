from sqlmodel import Session
from app.core.unit_of_work import UnitOfWork
from .repository import UsuarioRepository
from app.modules.rol.repository import RolRepository

class UsuarioUnitOfWork(UnitOfWork):
    def __init__(self, session: Session) -> None:
        super().__init__(session)
        self.usuarios = UsuarioRepository(session)
        self.roles = RolRepository(session) # Nos permite validar los roles al crear el usuario