# app/modules/estadoPedido/router.py
from fastapi import APIRouter, HTTPException, Path, status, Depends
from sqlmodel import Session
from typing import List
from . import schemas, service
from .unit_of_work import EstadoPedidoUnitOfWork
from app.core.database import get_session
from app.core.deps import RoleChecker
from app.modules.categoria.schemas import RespuestaEstandar

router = APIRouter(prefix="/estados-pedido", tags=["Estados de Pedido"])

def get_estado_pedido_uow(session: Session = Depends(get_session)) -> EstadoPedidoUnitOfWork:
    return EstadoPedidoUnitOfWork(session)

@router.post("/", response_model=RespuestaEstandar[schemas.EstadoPedidoRead], status_code=status.HTTP_201_CREATED, dependencies=[Depends(RoleChecker(["ADMIN"]))])
def alta_estado_pedido(dto: schemas.EstadoPedidoCreate, uow: EstadoPedidoUnitOfWork = Depends(get_estado_pedido_uow)):
    nuevo = service.crear(uow, dto)
    return {"message": "Estado de pedido creado con éxito", "data": nuevo}

@router.get("/", response_model=RespuestaEstandar[List[schemas.EstadoPedidoRead]], status_code=status.HTTP_200_OK)
def listar_estados_pedido(uow: EstadoPedidoUnitOfWork = Depends(get_estado_pedido_uow)):
    estados = service.obtener_todos(uow)
    return {"message": "Estados de pedido obtenidos con éxito", "data": estados}

@router.put("/{codigo}", response_model=RespuestaEstandar[schemas.EstadoPedidoRead], status_code=status.HTTP_200_OK, dependencies=[Depends(RoleChecker(["ADMIN"]))])
def actualizar_estado_pedido(dto: schemas.EstadoPedidoUpdate, codigo: str = Path(..., max_length=20), uow: EstadoPedidoUnitOfWork = Depends(get_estado_pedido_uow)):
    actualizado = service.actualizar(uow, codigo, dto)
    if not actualizado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Estado de pedido no encontrado")
    return {"message": "Estado de pedido actualizado con éxito", "data": actualizado}

@router.delete("/{codigo}", response_model=RespuestaEstandar[None], status_code=status.HTTP_200_OK, dependencies=[Depends(RoleChecker(["ADMIN"]))])
def borrar_estado_pedido(codigo: str = Path(..., max_length=20), uow: EstadoPedidoUnitOfWork = Depends(get_estado_pedido_uow)):
    eliminado = service.eliminar(uow, codigo)
    if not eliminado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Estado de pedido no encontrado")
    return {"message": "Estado de pedido eliminado con éxito", "data": None}