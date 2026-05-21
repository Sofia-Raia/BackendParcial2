from fastapi import Depends, HTTPException, status, Request
from app.core.security import decode_access_token
from app.core.database import get_session
from sqlmodel import Session
from app.modules.usuario.unit_of_work import UsuarioUnitOfWork
from app.modules.usuario.models import Usuario

# Proveedor local del UOW específico de usuarios para las dependencias
def get_usuario_uow(session: Session = Depends(get_session)) -> UsuarioUnitOfWork:
    return UsuarioUnitOfWork(session)

# ─────────────────────────────────────────────────────────────────────────────
# EXTRAER TOKEN DESDE COOKIES
# ─────────────────────────────────────────────────────────────────────────────
def get_token_from_cookie(request: Request) -> str:
    """
    Extrae el JWT directamente de la cookie 'access_token' httpOnly. [cite: 34, 60]
    """
    token = request.cookies.get("access_token") 
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No autenticado. Inicie sesión para obtener una cookie de acceso." 
        )
    return token

# ─────────────────────────────────────────────────────────────────────────────
# AUTENTICACIÓN: OBTENER USUARIO ACTUAL
# ─────────────────────────────────────────────────────────────────────────────
def get_current_user(
    token: str = Depends(get_token_from_cookie),
    uow: UsuarioUnitOfWork = Depends(get_usuario_uow)
) -> Usuario:
    """
    Valida el token e impacta contra MySQL buscando las relaciones de sus roles.
    """
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales inválidas o sesión expirada" 
        )
    
    # El partial exige email como identificador (guardado en 'sub') 
    email: str = payload.get("sub")
    if not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token malformado: falta el identificador de usuario"
        )
    
    with uow:
        usuario = uow.usuarios.get_by_email(email)
        if not usuario:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="El usuario asociado a este token ya no existe"
            )
        
        # Validamos el Soft Delete exigido por el parcial 
        if usuario.deleted_at is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cuenta de usuario inhabilitada o eliminada."
            )
            
        # Forzamos la lectura de los roles dentro del contexto para evitar problemas de lazy loading
        _ = usuario.roles
        
    return usuario

# ─────────────────────────────────────────────────────────────────────────────
# AUTORIZACIÓN: CONTROL DE ACCESO POR ROLES (RBAC) 
# ─────────────────────────────────────────────────────────────────────────────
class RoleChecker:
    """
    Maneja la verificación de roles permitidos mapeando los códigos semánticos ('ADMIN', etc.) 
    Uso: Depends(RoleChecker(["ADMIN", "STOCK"])) 
    """
    def __init__(self, allowed_roles: list[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: Usuario = Depends(get_current_user)):
        # Extraemos los códigos de los roles que posee el usuario en su relación N:M
        user_role_codes = [rol.codigo for rol in current_user.roles]
        
        # Verificamos si hay intersección entre los roles del usuario y los permitidos
        has_permission = any(role in self.allowed_roles for role in user_role_codes)
        
        if not has_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permisos insuficientes. Requiere uno de estos roles: {self.allowed_roles}" 
            )
        return current_user