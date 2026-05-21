from datetime import datetime, timezone
from typing import List, Optional

from .unit_of_work import RefreshTokenUnitOfWork
from .schemas import RefreshTokenCreate
from .models import RefreshToken


def crear(uow: RefreshTokenUnitOfWork, token_in: RefreshTokenCreate) -> RefreshToken:
    """Registra un nuevo token en la base de datos."""
    with uow:
        # Validar que el usuario exista
        if not uow.usuarios.get_by_id(token_in.usuario_id):
            raise ValueError(f"El usuario con ID {token_in.usuario_id} no existe.")
            
        # Validar que no exista ya ese mismo hash (colisión muy rara pero posible)
        if uow.tokens.get_by_hash(token_in.token_hash):
            raise ValueError("El hash de este token ya se encuentra registrado.")

        db_token = RefreshToken(**token_in.model_dump())
        return uow.tokens.add(db_token)


def obtener_activos_por_usuario(uow: RefreshTokenUnitOfWork, usuario_id: int) -> List[RefreshToken]:
    """Lista las sesiones válidas de un cliente."""
    with uow:
        if not uow.usuarios.get_by_id(usuario_id):
            raise ValueError("Usuario no encontrado.")
        return uow.tokens.get_active_by_usuario(usuario_id)


def revocar(uow: RefreshTokenUnitOfWork, id: int) -> Optional[RefreshToken]:
    """Invalida un token marcando su fecha de revocación (Logout)."""
    with uow:
        db_token = uow.tokens.get_by_id(id)
        if not db_token:
            return None
            
        # Si ya estaba revocado, lo devolvemos tal cual
        if db_token.revoked_at is not None:
            return db_token

        db_token.revoked_at = datetime.now(timezone.utc)
        return uow.tokens.add(db_token)


def eliminar(uow: RefreshTokenUnitOfWork, id: int) -> bool:
    """Eliminación física del registro (útil para limpieza de base de datos)."""
    with uow:
        db_token = uow.tokens.get_by_id(id)
        if not db_token:
            return False
        uow.tokens.delete(db_token)
        return True