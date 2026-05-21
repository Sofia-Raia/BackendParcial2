# app/modules/pedido/router.py
from fastapi import APIRouter, HTTPException, Path, Query, status, Depends
from sqlmodel import Session
from typing import List

from . import schemas, service
from .unit_of_work import PedidoUnitOfWork
from app.core.database import get_session
from app.core.deps import get_current_user, RoleChecker
from app.modules.usuario.models import Usuario
from app.modules.categoria.schemas import RespuestaEstandar

router = APIRouter(prefix="/pedidos", tags=["Gestión de Pedidos"])

def get_pedido_uow(session: Session = Depends(get_session)) -> PedidoUnitOfWork:
    return PedidoUnitOfWork(session)

# ── ENDPOINTS CLIENTE ─────────────────────────────────────────────────────────

@router.post("/", response_model=RespuestaEstandar[schemas.PedidoRead], status_code=status.HTTP_201_CREATED)
def crear_mi_pedido(
    dto: schemas.PedidoCreate,
    current_user: Usuario = Depends(get_current_user),
    uow: PedidoUnitOfWork = Depends(get_pedido_uow)
):
    nuevo = service.crear_pedido(uow, current_user.id, dto)
    return {"message": "Pedido creado con éxito", "data": nuevo}

@router.get("/mis-pedidos", response_model=RespuestaEstandar[List[schemas.PedidoRead]])
def listar_mis_pedidos(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=100),
    current_user: Usuario = Depends(get_current_user),
    uow: PedidoUnitOfWork = Depends(get_pedido_uow)
):
    pedidos = uow.pedidos.get_all_by_usuario(current_user.id, skip, limit)
    return {"message": "Tus pedidos", "data": pedidos}

@router.patch("/{id}/cancelar", response_model=RespuestaEstandar[schemas.PedidoRead])
def cancelar_mi_pedido(
    id: int = Path(..., gt=0),
    current_user: Usuario = Depends(get_current_user),
    uow: PedidoUnitOfWork = Depends(get_pedido_uow)
):
    pedido = service.cancelar_pedido_cliente(uow, id, current_user.id)
    return {"message": "Pedido cancelado", "data": pedido}

# ── ENDPOINTS GESTIÓN (ADMIN Y PEDIDOS) ───────────────────────────────────────

@router.get("/", response_model=RespuestaEstandar[List[schemas.PedidoRead]], dependencies=[Depends(RoleChecker(["ADMIN", "PEDIDOS"]))])
def listar_todos_los_pedidos(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=100),
    uow: PedidoUnitOfWork = Depends(get_pedido_uow)
):
    pedidos = uow.pedidos.get_all_pedidos(skip, limit)
    return {"message": "Todos los pedidos", "data": pedidos}

@router.patch("/{id}/estado", response_model=RespuestaEstandar[schemas.PedidoRead], dependencies=[Depends(RoleChecker(["ADMIN", "PEDIDOS"]))])
def avanzar_estado_pedido(
    dto: schemas.EstadoPedidoUpdate,
    id: int = Path(..., gt=0),
    current_user: Usuario = Depends(get_current_user),
    uow: PedidoUnitOfWork = Depends(get_pedido_uow)
):
    pedido = service.avanzar_estado(uow, id, current_user.id, dto)
    return {"message": f"Pedido actualizado a {dto.nuevo_estado}", "data": pedido}

@router.get("/{id}", response_model=RespuestaEstandar[schemas.PedidoRead])
def detalle_pedido(
    id: int = Path(..., gt=0),
    current_user: Usuario = Depends(get_current_user),
    uow: PedidoUnitOfWork = Depends(get_pedido_uow)
):
    pedido = uow.pedidos.get_by_id(id)
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    
    # Validar que si es CLIENT, solo vea el suyo. Admin y Pedidos pueden ver cualquiera.
    roles = [r.codigo for r in current_user.roles]
    if "ADMIN" not in roles and "PEDIDOS" not in roles:
        if pedido.usuario_id != current_user.id:
            raise HTTPException(status_code=403, detail="No autorizado para ver este pedido")

    return {"message": "Detalle del pedido", "data": pedido}