# app/modules/estadoPedido/service.py
from typing import List, Optional
from .unit_of_work import EstadoPedidoUnitOfWork
from .schemas import EstadoPedidoCreate, EstadoPedidoUpdate
from .models import EstadoPedido

def crear(uow: EstadoPedidoUnitOfWork, dto: EstadoPedidoCreate) -> EstadoPedido:
    with uow:
        nuevo = EstadoPedido(**dto.model_dump())
        return uow.estados.add(nuevo)

def obtener_todos(uow: EstadoPedidoUnitOfWork) -> List[EstadoPedido]:
    with uow:
        return uow.estados.get_sorted_by_orden()

def obtener_por_codigo(uow: EstadoPedidoUnitOfWork, codigo: str) -> Optional[EstadoPedido]:
    with uow:
        return uow.estados.session.get(EstadoPedido, codigo)

def actualizar(uow: EstadoPedidoUnitOfWork, codigo: str, dto: EstadoPedidoUpdate) -> Optional[EstadoPedido]:
    with uow:
        db_estado = uow.estados.session.get(EstadoPedido, codigo)
        if not db_estado:
            return None
        data = dto.model_dump(exclude_unset=True)
        for key, value in data.items():
            setattr(db_estado, key, value)
        return uow.estados.add(db_estado)

def eliminar(uow: EstadoPedidoUnitOfWork, codigo: str) -> bool:
    with uow:
        db_estado = uow.estados.session.get(EstadoPedido, codigo)
        if not db_estado:
            return False
        uow.estados.delete(db_estado)
        return True