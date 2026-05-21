# app/modules/admin/router.py
from fastapi import APIRouter, HTTPException, Path, Query, Depends
from sqlmodel import Session
from typing import List, Optional

from . import schemas, service
from app.modules.usuario.unit_of_work import UsuarioUnitOfWork
from app.modules.usuario.schemas import UsuarioResponse
from app.core.database import get_session
from app.core.deps import RoleChecker
from app.modules.categoria.schemas import RespuestaEstandar

router = APIRouter(prefix="/admin", tags=["Administración de Usuarios"])

def get_usuario_uow(session: Session = Depends(get_session)) -> UsuarioUnitOfWork:
    return UsuarioUnitOfWork(session)

@router.get("/usuarios", response_model=RespuestaEstandar[List[UsuarioResponse]], dependencies=[Depends(RoleChecker(["ADMIN"]))])
def listar_usuarios_admin(
    skip: int = Query(0, ge=0), 
    limit: int = Query(50, le=100),
    rol: Optional[str] = Query(None, description="Filtrar por código de rol, ej: CLIENT, ADMIN"),
    uow: UsuarioUnitOfWork = Depends(get_usuario_uow)
):
    usuarios = service.listar_usuarios(uow, skip, limit, rol)
    return {"message": "Listado de usuarios", "data": usuarios}

@router.put("/usuarios/{id}", response_model=RespuestaEstandar[UsuarioResponse], dependencies=[Depends(RoleChecker(["ADMIN"]))])
def actualizar_usuario_admin(
    dto: schemas.UsuarioAdminUpdate,
    id: int = Path(..., gt=0),
    uow: UsuarioUnitOfWork = Depends(get_usuario_uow)
):
    actualizado = service.actualizar_usuario(uow, id, dto)
    if not actualizado:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return {"message": "Usuario actualizado", "data": actualizado}

@router.patch("/usuarios/{id}/roles", response_model=RespuestaEstandar[UsuarioResponse], dependencies=[Depends(RoleChecker(["ADMIN"]))])
def modificar_roles_usuario(
    dto: schemas.UsuarioRolesUpdate,
    id: int = Path(..., gt=0),
    uow: UsuarioUnitOfWork = Depends(get_usuario_uow)
):
    actualizado = service.asignar_roles(uow, id, dto)
    if not actualizado:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return {"message": "Roles actualizados con éxito", "data": actualizado}

@router.delete("/usuarios/{id}", response_model=RespuestaEstandar[None], dependencies=[Depends(RoleChecker(["ADMIN"]))])
def borrar_usuario_admin(
    id: int = Path(..., gt=0),
    uow: UsuarioUnitOfWork = Depends(get_usuario_uow)
):
    eliminado = service.eliminar_usuario(uow, id)
    if not eliminado:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return {"message": "Usuario eliminado lógicamente", "data": None}