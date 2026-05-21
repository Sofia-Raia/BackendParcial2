# app/modules/ingrediente/service.py
from datetime import datetime, timezone
from .unit_of_work import IngredienteUnitOfWork
from .schemas import IngredienteCreate, IngredienteUpdate
from .models import Ingrediente

def crear(uow: IngredienteUnitOfWork, ingrediente_in: IngredienteCreate):
    with uow:
        db_ingrediente = Ingrediente(**ingrediente_in.model_dump())
        return uow.ingredientes.add(db_ingrediente)

def obtener_todos(uow: IngredienteUnitOfWork, skip: int = 0, limit: int = 50):
    with uow:
        return uow.ingredientes.get_all_active(skip, limit)

def obtener_por_id(uow: IngredienteUnitOfWork, id: int):
    with uow:
        ingrediente = uow.ingredientes.get_by_id(id)
        if ingrediente and ingrediente.deleted_at is None:
            return ingrediente
        return None

def actualizar(uow: IngredienteUnitOfWork, id: int, ingrediente_in: IngredienteUpdate):
    with uow:
        db_ingrediente = uow.ingredientes.get_by_id(id)
        if not db_ingrediente or db_ingrediente.deleted_at is not None:
            return None
        
        ingrediente_data = ingrediente_in.model_dump(exclude_unset=True)
        for key, value in ingrediente_data.items():
            setattr(db_ingrediente, key, value)
            
        # Al tener el campo en el modelo, ya puedes registrar el cambio temporal de forma segura
        db_ingrediente.updated_at = datetime.now(timezone.utc) # <-- DESCOMENTAR O AGREGAR ESTA LÍNEA
        
        return uow.ingredientes.add(db_ingrediente)

def eliminar(uow: IngredienteUnitOfWork, id: int):
    """Borrado lógico para ingredientes"""
    with uow:
        db_ingrediente = uow.ingredientes.get_by_id(id)
        if not db_ingrediente or db_ingrediente.deleted_at is not None:
            return False
        
        db_ingrediente.deleted_at = datetime.now(timezone.utc)
        uow.ingredientes.add(db_ingrediente)
        return True