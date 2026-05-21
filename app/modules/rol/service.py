from datetime import datetime, timezone
from typing import List, Optional

from .unit_of_work import RolUnitOfWork
from .schemas import RolCreate, RolUpdate
from .models import Rol


def crear(uow: RolUnitOfWork, rol_in: RolCreate) -> Rol:
    """Crea un nuevo rol, validando que el nombre no exista previamente."""
    with uow:
        # Validación de unicidad
        rol_existente = uow.roles.get_by_nombre(rol_in.nombre)
        if rol_existente:
            raise ValueError(f"Ya existe un rol con el nombre '{rol_in.nombre}'")

        db_rol = Rol(**rol_in.model_dump())
        return uow.roles.add(db_rol)


def obtener_todos(uow: RolUnitOfWork, skip: int = 0, limit: int = 50) -> List[Rol]:
    """Lista plana de todos los roles activos."""
    with uow:
        return uow.roles.get_all(skip, limit)


def obtener_por_id(uow: RolUnitOfWork, id: int) -> Optional[Rol]:
    """Obtiene un rol por su ID."""
    with uow:
        return uow.roles.get_by_id(id)


def actualizar(uow: RolUnitOfWork, id: int, rol_in: RolUpdate) -> Optional[Rol]:
    """Actualiza los datos de un rol existente."""
    with uow:
        db_rol = uow.roles.get_by_id(id)
        if not db_rol:
            return None

        data = rol_in.model_dump(exclude_unset=True)
        
        # Si intentan cambiar el nombre, validamos que el nuevo no esté en uso
        if "nombre" in data and data["nombre"] != db_rol.nombre:
            rol_existente = uow.roles.get_by_nombre(data["nombre"])
            if rol_existente:
                raise ValueError(f"Ya existe otro rol con el nombre '{data['nombre']}'")

        for key, value in data.items():
            setattr(db_rol, key, value)
            
        db_rol.updated_at = datetime.now(timezone.utc)
        return uow.roles.add(db_rol)


def eliminar(uow: RolUnitOfWork, id: int) -> bool:
    """Elimina (soft delete) un rol por su ID."""
    with uow:
        db_rol = uow.roles.get_by_id(id)
        if not db_rol:
            return False
        uow.roles.delete(db_rol)
        return True