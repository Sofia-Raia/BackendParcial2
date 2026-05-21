# app/modules/formaPago/router.py
from fastapi import APIRouter, HTTPException, Path, Query, status, Depends
from sqlmodel import Session
from typing import List
from . import schemas, service
from .unit_of_work import FormaPagoUnitOfWork
from app.core.database import get_session
from app.core.deps import RoleChecker
from app.modules.categoria.schemas import RespuestaEstandar

router = APIRouter(prefix="/formas-pago", tags=["Formas de Pago"])

def get_forma_pago_uow(session: Session = Depends(get_session)) -> FormaPagoUnitOfWork:
    return FormaPagoUnitOfWork(session)

@router.post("/", response_model=RespuestaEstandar[schemas.FormaPagoRead], status_code=status.HTTP_201_CREATED, dependencies=[Depends(RoleChecker(["ADMIN"]))])
def alta_forma_pago(dto: schemas.FormaPagoCreate, uow: FormaPagoUnitOfWork = Depends(get_forma_pago_uow)):
    nuevo = service.crear(uow, dto)
    return {"message": "Forma de pago creada con éxito", "data": nuevo}

@router.get("/", response_model=RespuestaEstandar[List[schemas.FormaPagoRead]], status_code=status.HTTP_200_OK)
def listar_formas_pago(solo_habilitadas: bool = Query(True), uow: FormaPagoUnitOfWork = Depends(get_forma_pago_uow)):
    formas = service.obtener_todas(uow, solo_habilitadas)
    return {"message": "Formas de pago obtenidas con éxito", "data": formas}

@router.put("/{codigo}", response_model=RespuestaEstandar[schemas.FormaPagoRead], status_code=status.HTTP_200_OK, dependencies=[Depends(RoleChecker(["ADMIN"]))])
def actualizar_forma_pago(dto: schemas.FormaPagoUpdate, codigo: str = Path(..., max_length=20), uow: FormaPagoUnitOfWork = Depends(get_forma_pago_uow)):
    actualizado = service.actualizar(uow, codigo, dto)
    if not actualizado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Forma de pago no encontrada")
    return {"message": "Forma de pago actualizada con éxito", "data": actualizado}

@router.delete("/{codigo}", response_model=RespuestaEstandar[None], status_code=status.HTTP_200_OK, dependencies=[Depends(RoleChecker(["ADMIN"]))])
def borrar_forma_pago(codigo: str = Path(..., max_length=20), uow: FormaPagoUnitOfWork = Depends(get_forma_pago_uow)):
    eliminado = service.eliminar(uow, codigo)
    if not eliminado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Forma de pago no encontrada")
    return {"message": "Forma de pago eliminada con éxito", "data": None}