from fastapi import APIRouter, HTTPException, Path, Query, status, Depends
from sqlmodel import Session
from typing import List

from . import schemas, service
from .unit_of_work import RolUnitOfWork
from app.core.database import get_session

router = APIRouter(prefix="/roles", tags=["Roles"])

def get_rol_uow(session: Session = Depends(get_session)) -> RolUnitOfWork:
    return RolUnitOfWork(session)

# ── CREATE ────────────────────────────────────────────────────────────────────

@router.post(
    "/",
    response_model=schemas.RespuestaEstandar[schemas.RolRead],
    status_code=status.HTTP_201_CREATED,
    summary="Crear un nuevo rol",
)
def alta_rol(
    rol: schemas.RolCreate,
    uow: RolUnitOfWork = Depends(get_rol_uow),
):
    try:
        nuevo = service.crear(uow, rol)
        return {"message": "Rol creado con éxito", "data": nuevo}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

# ── READ: lista plana ─────────────────────────────────────────────────────────

@router.get(
    "/",
    response_model=schemas.RespuestaEstandar[List[schemas.RolRead]],
    summary="Listar todos los roles",
)
def listar_roles(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=100),
    uow: RolUnitOfWork = Depends(get_rol_uow),
):
    roles = service.obtener_todos(uow, skip, limit)
    return {"message": "Lista de roles", "data": roles}

# ── READ: detalle de un nodo ──────────────────────────────────────────────────

@router.get(
    "/{id}",
    response_model=schemas.RespuestaEstandar[schemas.RolRead],
    status_code=status.HTTP_200_OK,
    summary="Detalle de un rol por ID",
)
def detalle_rol(
    id: int = Path(..., gt=0),
    uow: RolUnitOfWork = Depends(get_rol_uow),
):
    rol = service.obtener_por_id(uow, id)
    if not rol:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rol no encontrado")
    return {"message": "Rol encontrado", "data": rol}

# ── UPDATE ────────────────────────────────────────────────────────────────────

@router.put(
    "/{id}",
    response_model=schemas.RespuestaEstandar[schemas.RolRead],
    status_code=status.HTTP_200_OK,
    summary="Actualizar un rol existente",
)
def actualizar_rol(
    rol: schemas.RolUpdate,
    id: int = Path(..., gt=0),
    uow: RolUnitOfWork = Depends(get_rol_uow),
):
    try:
        actualizado = service.actualizar(uow, id, rol)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        
    if not actualizado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rol no encontrado")
    return {"message": "Rol actualizado con éxito", "data": actualizado}

# ── DELETE ────────────────────────────────────────────────────────────────────

@router.delete(
    "/{id}",
    response_model=schemas.RespuestaEstandar[None],
    status_code=status.HTTP_200_OK,
    summary="Eliminar un rol",
)
def borrar_rol(
    id: int = Path(..., gt=0),
    uow: RolUnitOfWork = Depends(get_rol_uow),
):
    eliminado = service.eliminar(uow, id)
    if not eliminado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rol no encontrado")
    return {"message": "Rol eliminado con éxito", "data": None}
