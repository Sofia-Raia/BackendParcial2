from fastapi import APIRouter, HTTPException, Path, status, Depends
from sqlmodel import Session
from typing import List

from . import schemas, service
from .unit_of_work import RefreshTokenUnitOfWork
from app.core.database import get_session

router = APIRouter(prefix="/tokens", tags=["Autenticación y Tokens"])

def get_token_uow(session: Session = Depends(get_session)) -> RefreshTokenUnitOfWork:
    return RefreshTokenUnitOfWork(session)

# ── CREATE ────────────────────────────────────────────────────────────────────

@router.post(
    "/",
    response_model=schemas.RespuestaEstandar[schemas.RefreshTokenRead],
    status_code=status.HTTP_201_CREATED,
    summary="Registrar un nuevo Refresh Token",
)
def registrar_token(
    token: schemas.RefreshTokenCreate,
    uow: RefreshTokenUnitOfWork = Depends(get_token_uow),
):
    try:
        nuevo = service.crear(uow, token)
        return {"message": "Token registrado exitosamente", "data": nuevo}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

# ── READ: Activos por usuario ─────────────────────────────────────────────────

@router.get(
    "/usuario/{usuario_id}/activos",
    response_model=schemas.RespuestaEstandar[List[schemas.RefreshTokenRead]],
    summary="Listar tokens válidos de un usuario",
)
def listar_tokens_activos(
    usuario_id: int = Path(..., gt=0),
    uow: RefreshTokenUnitOfWork = Depends(get_token_uow),
):
    try:
        tokens = service.obtener_activos_por_usuario(uow, usuario_id)
        return {"message": "Tokens activos del usuario", "data": tokens}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

# ── ACTION: Revocar (Logout) ──────────────────────────────────────────────────

@router.patch(
    "/{id}/revocar",
    response_model=schemas.RespuestaEstandar[schemas.RefreshTokenRead],
    summary="Revocar un token (Equivalente a cerrar sesión)",
)
def revocar_token(
    id: int = Path(..., gt=0),
    uow: RefreshTokenUnitOfWork = Depends(get_token_uow),
):
    revocado = service.revocar(uow, id)
    if not revocado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Token no encontrado")
    return {"message": "Token revocado correctamente", "data": revocado}

# ── DELETE: Limpieza ──────────────────────────────────────────────────────────

@router.delete(
    "/{id}",
    response_model=schemas.RespuestaEstandar[None],
    summary="Eliminar físicamente un token de la base de datos",
)
def borrar_token(
    id: int = Path(..., gt=0),
    uow: RefreshTokenUnitOfWork = Depends(get_token_uow),
):
    eliminado = service.eliminar(uow, id)
    if not eliminado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Token no encontrado")
    return {"message": "Token eliminado físicamente", "data": None}