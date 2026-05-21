from fastapi import APIRouter, Depends, Response, status
from app.core.deps import get_usuario_uow, get_current_user
from app.modules.usuario.unit_of_work import UsuarioUnitOfWork
from app.modules.usuario.service import UsuarioService
from app.modules.usuario.schemas import UsuarioRegister, UsuarioLogin, UsuarioResponse
from app.modules.usuario.models import Usuario

router = APIRouter(prefix="/auth", tags=["Autenticación y Sesiones"]) # Mapeado bajo /api/v1/auth/ 

@router.post("/register", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
def registrar_usuario(dto: UsuarioRegister, uow: UsuarioUnitOfWork = Depends(get_usuario_uow)):
    """
    Permite registrar un nuevo usuario con asignación automática de rol CLIENT. 
    """
    service = UsuarioService(uow)
    return service.registrar_cliente(dto)

@router.post("/login")
def login(dto: UsuarioLogin, response: Response, uow: UsuarioUnitOfWork = Depends(get_usuario_uow)):
    """
    Loguea al usuario inyectando un token JWT en una cookie HttpOnly de 30 minutos.
    """
    service = UsuarioService(uow)
    token = service.login_usuario(dto)
    
    # Seteamos la cookie siguiendo estrictamente los requerimientos de seguridad 
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,       # Bloquea lectura desde JS en el frontend 
        max_age=1800,        # Duración de 30 minutos en segundos 
        expires=1800,
        samesite="lax",      # Protección básica contra CSRF
        secure=False         # Cambiar a True en entornos HTTPS de producción
    )
    
    return {
        "message": "Sesión iniciada correctamente",
        "access_token": token,
        "token_type": "bearer"
    }

@router.post("/logout")
def logout(response: Response):
    """
    Elimina la cookie HttpOnly borrando la sesión del navegador.
    """
    response.delete_cookie(key="access_token", httponly=True, samesite="lax")
    return {"message": "Sesión cerrada correctamente"}

@router.get("/me", response_model=UsuarioResponse)
def obtener_perfil_autenticado(current_user: Usuario = Depends(get_current_user)):
    """
    Devuelve la información del usuario actualmente autenticado a través de su cookie. 
    """
    return current_user