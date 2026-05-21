# app/modules/direccionEntrega/router.py
from fastapi import APIRouter, HTTPException, Path, status, Depends
from sqlmodel import Session
from typing import List

from . import schemas, service
from .unit_of_work import DireccionEntregaUnitOfWork
from app.core.database import get_session
from app.core.deps import get_current_user
from app.modules.usuario.models import Usuario
from app.modules.categoria.schemas import RespuestaEstandar

router = APIRouter(prefix="/direcciones", tags=["Direcciones de Entrega"])

def get_direccion_uow(session: Session = Depends(get_session)) -> DireccionEntregaUnitOfWork:
    return DireccionEntregaUnitOfWork(session)

@router.post("/", response_model=RespuestaEstandar[schemas.DireccionEntregaRead], status_code=status.HTTP_201_CREATED)
def crear_direccion(
    direccion: schemas.DireccionEntregaCreate,
    current_user: Usuario = Depends(get_current_user),
    uow: DireccionEntregaUnitOfWork = Depends(get_direccion_uow)
):
    nuevo = service.crear(uow, current_user.id, direccion)
    return {"message": "Dirección registrada con éxito", "data": nuevo}

@router.get("/", response_model=RespuestaEstandar[List[schemas.DireccionEntregaRead]], status_code=status.HTTP_200_OK)
def listar_mis_direcciones(
    current_user: Usuario = Depends(get_current_user),
    uow: DireccionEntregaUnitOfWork = Depends(get_direccion_uow)
):
    direcciones = service.obtener_mis_direcciones(uow, current_user.id)
    return {"message": "Direcciones obtenidas con éxito", "data": direcciones}

@router.put("/{id}", response_model=RespuestaEstandar[schemas.DireccionEntregaRead], status_code=status.HTTP_200_OK)
def actualizar_direccion(
    direccion: schemas.DireccionEntregaUpdate,
    id: int = Path(..., gt=0),
    current_user: Usuario = Depends(get_current_user),
    uow: DireccionEntregaUnitOfWork = Depends(get_direccion_uow)
):
    actualizado = service.actualizar(uow, id, current_user.id, direccion)
    if not actualizado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dirección no encontrada o no autorizada")
    return {"message": "Dirección actualizada con éxito", "data": actualizado}

@router.patch("/{id}/principal", response_model=RespuestaEstandar[schemas.DireccionEntregaRead], status_code=status.HTTP_200_OK)
def establecer_principal(
    id: int = Path(..., gt=0),
    current_user: Usuario = Depends(get_current_user),
    uow: DireccionEntregaUnitOfWork = Depends(get_direccion_uow)
):
    actualizado = service.marcar_como_principal(uow, id, current_user.id)
    if not actualizado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dirección no encontrada o no autorizada")
    return {"message": "Dirección marcada como principal con éxito", "data": actualizado}

@router.delete("/{id}", response_model=RespuestaEstandar[None], status_code=status.HTTP_200_OK)
def borrar_direccion(
    id: int = Path(..., gt=0),
    current_user: Usuario = Depends(get_current_user),
    uow: DireccionEntregaUnitOfWork = Depends(get_direccion_uow)
):
    eliminado = service.eliminar(uow, id, current_user.id)
    if not eliminado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dirección no encontrada o no autorizada")
    return {"message": "Dirección eliminada con éxito", "data": None}