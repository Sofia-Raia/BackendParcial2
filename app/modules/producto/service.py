# app/modules/producto/service.py
from datetime import datetime, timezone
from typing import Optional, List
from fastapi import HTTPException, status
from .unit_of_work import ProductoUnitOfWork
from .schemas import ProductoCreate, ProductoUpdate, ProductoDisponibilidadUpdate
from .models import Producto


def _resolver_categorias(uow: ProductoUnitOfWork, categoria_ids: list) -> list:
    categorias = []
    for c_id in categoria_ids:
        cat = uow.categorias.get_by_id(c_id)
        if not cat or cat.deleted_at is not None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Categoría con id {c_id} no existe o está eliminada"
            )
        categorias.append(cat)
    return categorias


def _resolver_ingredientes(uow: ProductoUnitOfWork, ingrediente_ids: list) -> list:
    ingredientes = []
    for i_id in ingrediente_ids:
        ing = uow.ingredientes.get_by_id(i_id)
        if not ing or ing.deleted_at is not None:
             raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ingrediente con id {i_id} no existe o está eliminado"
            )
        ingredientes.append(ing)
    return ingredientes


def crear(uow: ProductoUnitOfWork, producto_in: ProductoCreate):
    with uow:
        prod_data = producto_in.model_dump(exclude={"categoria_ids", "ingrediente_ids"})
        # Mapear imagen_url de Pydantic al nombre de tu modelo SQLModel si es necesario.
        # Aquí asumimos nombres idénticos o que ya lo corregiste.
        db_producto = Producto(**prod_data)

        categorias = _resolver_categorias(uow, producto_in.categoria_ids)
        db_producto.categorias.extend(categorias)

        if producto_in.ingrediente_ids:
            ingredientes = _resolver_ingredientes(uow, producto_in.ingrediente_ids)
            db_producto.ingredientes.extend(ingredientes)

        return uow.productos.add(db_producto)


def obtener_todos(
    uow: ProductoUnitOfWork, 
    skip: int, 
    limit: int, 
    nombre: Optional[str] = None,
    categoria_id: Optional[int] = None,
    disponible: Optional[bool] = None
):
    with uow:
        return uow.productos.get_all_active(skip, limit, nombre, categoria_id, disponible)


def obtener_por_id(uow: ProductoUnitOfWork, id: int):
    with uow:
        prod = uow.productos.get_by_id(id)
        if prod and prod.deleted_at is None:
            return prod
        return None


def actualizar(uow: ProductoUnitOfWork, id: int, producto_in: ProductoUpdate):
    with uow:
        db_producto = uow.productos.get_by_id(id)
        if not db_producto or db_producto.deleted_at is not None:
            return None

        prod_data = producto_in.model_dump(
            exclude={"categoria_ids", "ingrediente_ids"},
            exclude_unset=True
        )
        for key, value in prod_data.items():
            setattr(db_producto, key, value)

        if producto_in.categoria_ids is not None:
            categorias = _resolver_categorias(uow, producto_in.categoria_ids)
            db_producto.categorias.clear()
            db_producto.categorias.extend(categorias)

        if producto_in.ingrediente_ids is not None:
            ingredientes = _resolver_ingredientes(uow, producto_in.ingrediente_ids)
            db_producto.ingredientes.clear()
            db_producto.ingredientes.extend(ingredientes)

        db_producto.updated_at = datetime.now(timezone.utc)
        return uow.productos.add(db_producto)


def actualizar_disponibilidad(uow: ProductoUnitOfWork, id: int, payload: ProductoDisponibilidadUpdate):
    """Cumple el requerimiento específico: PATCH /disponibilidad"""
    with uow:
        db_producto = uow.productos.get_by_id(id)
        if not db_producto or db_producto.deleted_at is not None:
            return None
            
        db_producto.disponible = payload.disponible
        db_producto.updated_at = datetime.now(timezone.utc)
        return uow.productos.add(db_producto)


def eliminar(uow: ProductoUnitOfWork, id: int):
    """Soft delete del producto."""
    with uow:
        db_producto = uow.productos.get_by_id(id)
        if not db_producto or db_producto.deleted_at is not None:
            return False
        db_producto.deleted_at = datetime.now(timezone.utc)
        uow.productos.add(db_producto)
        return True