# app/modules/admin/service.py
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import HTTPException, status
from sqlmodel import select

from app.modules.usuario.unit_of_work import UsuarioUnitOfWork
from app.modules.usuario.models import Usuario
from app.modules.rol.models import Rol
from .schemas import UsuarioAdminUpdate, UsuarioRolesUpdate

def listar_usuarios(uow: UsuarioUnitOfWork, skip: int = 0, limit: int = 50, rol_codigo: Optional[str] = None) -> List[Usuario]:
    """Lista todos los usuarios con paginación y filtro opcional por rol."""
    with uow:
        statement = select(Usuario)
        if rol_codigo:
            # Filtro por relación N:M utilizando sintaxis compatible con el motor relacional
            statement = statement.where(Usuario.roles.any(codigo=rol_codigo)) # type: ignore
        
        statement = statement.offset(skip).limit(limit)
        return uow.usuarios.session.exec(statement).all()

def actualizar_usuario(uow: UsuarioUnitOfWork, id: int, dto: UsuarioAdminUpdate) -> Optional[Usuario]:
    """Actualiza datos del usuario, permitiendo aplicar o remover el borrado lógico."""
    with uow:
        db_usuario = uow.usuarios.get_by_id(id)
        if not db_usuario:
            return None
        
        data = dto.model_dump(exclude_unset=True, exclude={"eliminado"})
        for key, value in data.items():
            setattr(db_usuario, key, value)
            
        if dto.eliminado is not None:
            if dto.eliminado:
                db_usuario.deleted_at = datetime.now(timezone.utc)
            else:
                db_usuario.deleted_at = None
                
        db_usuario.updated_at = datetime.now(timezone.utc)
        return uow.usuarios.add(db_usuario)

def asignar_roles(uow: UsuarioUnitOfWork, id: int, dto: UsuarioRolesUpdate) -> Optional[Usuario]:
    """Reemplaza la lista completa de roles del usuario por la nueva."""
    with uow:
        db_usuario = uow.usuarios.get_by_id(id)
        if not db_usuario:
            return None
            
        nuevos_roles = []
        for codigo in dto.rol_codigos:
            rol = uow.roles.session.get(Rol, codigo)
            if not rol:
                raise HTTPException(status_code=404, detail=f"El rol '{codigo}' no existe.")
            nuevos_roles.append(rol)
            
        # Actualizamos la relación física limpiando la tabla intermedia y reasignando
        db_usuario.roles.clear()
        db_usuario.roles.extend(nuevos_roles)
        db_usuario.updated_at = datetime.now(timezone.utc)
        
        return uow.usuarios.add(db_usuario)

def eliminar_usuario(uow: UsuarioUnitOfWork, id: int) -> bool:
    """Soft delete del usuario desde el panel."""
    with uow:
        db_usuario = uow.usuarios.get_by_id(id)
        if not db_usuario or db_usuario.deleted_at is not None:
            return False
            
        db_usuario.deleted_at = datetime.now(timezone.utc)
        uow.usuarios.add(db_usuario)
        return True