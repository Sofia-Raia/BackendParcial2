# app/modules/direccionEntrega/service.py
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import HTTPException, status
from .unit_of_work import DireccionEntregaUnitOfWork
from .schemas import DireccionEntregaCreate, DireccionEntregaUpdate
from .models import DireccionEntrega

def crear(uow: DireccionEntregaUnitOfWork, usuario_id: int, dto: DireccionEntregaCreate) -> DireccionEntrega:
    """Crea una dirección asociada al usuario autenticado."""
    with uow:
        direcciones_existentes = uow.direcciones.get_all_by_usuario(usuario_id)
        es_primera = len(direcciones_existentes) == 0

        nueva_direccion = DireccionEntrega(
            **dto.model_dump(),
            usuario_id=usuario_id,
            es_principal=es_primera
        )
        return uow.direcciones.add(nueva_direccion)

def obtener_mis_direcciones(uow: DireccionEntregaUnitOfWork, usuario_id: int) -> List[DireccionEntrega]:
    """Lista todas las direcciones activas del usuario."""
    with uow:
        return uow.direcciones.get_all_by_usuario(usuario_id)

def actualizar(uow: DireccionEntregaUnitOfWork, id: int, usuario_id: int, dto: DireccionEntregaUpdate) -> Optional[DireccionEntrega]:
    """Actualiza una dirección asegurando que pertenezca al usuario."""
    with uow:
        db_direccion = uow.direcciones.get_by_id(id)
        if not db_direccion or db_direccion.deleted_at is not None or db_direccion.usuario_id != usuario_id:
            return None

        data = dto.model_dump(exclude_unset=True)
        for key, value in data.items():
            setattr(db_direccion, key, value)

        db_direccion.updated_at = datetime.now(timezone.utc)
        return uow.direcciones.add(db_direccion)

def marcar_como_principal(uow: DireccionEntregaUnitOfWork, id: int, usuario_id: int) -> Optional[DireccionEntrega]:
    """Establece una dirección como principal y limpia el flag en las demás."""
    with uow:
        db_direccion = uow.direcciones.get_by_id(id)
        if not db_direccion or db_direccion.deleted_at is not None or db_direccion.usuario_id != usuario_id:
            return None

        db_direccion.es_principal = True
        uow.direcciones.add(db_direccion)
        
        uow.direcciones.deactivate_other_principals(usuario_id, id)
        uow.commit()
        return db_direccion

def eliminar(uow: DireccionEntregaUnitOfWork, id: int, usuario_id: int) -> bool:
    """Soft delete de la dirección si le pertenece al usuario."""
    with uow:
        db_direccion = uow.direcciones.get_by_id(id)
        if not db_direccion or db_direccion.deleted_at is not None or db_direccion.usuario_id != usuario_id:
            return False

        db_direccion.deleted_at = datetime.now(timezone.utc)
        if db_direccion.es_principal:
            db_direccion.es_principal = False
            
        uow.direcciones.add(db_direccion)
        return True