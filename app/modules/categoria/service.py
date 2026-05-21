
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import HTTPException, status

from .unit_of_work import CategoriaUnitOfWork
from .schemas import CategoriaCreate, CategoriaUpdate
from .models import Categoria


def crear(uow: CategoriaUnitOfWork, categoria_in: CategoriaCreate) -> Categoria:
    """Crea una categoría. Si tiene parent_id es subcategoría, si no es raíz."""
    with uow:
        db_categoria = Categoria(**categoria_in.model_dump())
        return uow.categorias.add(db_categoria)


def obtener_todos(uow: CategoriaUnitOfWork, skip: int = 0, limit: int = 50, parent_id: Optional[int] = None) -> List[Categoria]:
    """Lista plana de todas las categorías activas, filtrables por parent_id."""
    with uow:
        return uow.categorias.get_all_active(skip, limit, parent_id)


def obtener_roots(uow: CategoriaUnitOfWork, skip: int = 0, limit: int = 50) -> List[Categoria]:
    """Lista solo las categorías raíz activas (sin padre)."""
    with uow:
        return uow.categorias.get_roots(skip, limit)


def obtener_arbol(uow: CategoriaUnitOfWork, skip: int = 0, limit: int = 50) -> List[Categoria]:
    """
    Devuelve las raíces con todo el árbol de subcategorías anidadas.
    """
    with uow:
        return uow.categorias.get_full_tree(skip, limit)


def obtener_por_id(uow: CategoriaUnitOfWork, id: int) -> Optional[Categoria]:
    """Obtiene una categoría activa por id."""
    with uow:
        categoria = uow.categorias.get_by_id(id)
        if categoria and categoria.deleted_at is None:
            return categoria
        return None


def obtener_hijos(uow: CategoriaUnitOfWork, parent_id: int) -> List[Categoria]:
    """Devuelve los hijos directos activos de una categoría."""
    with uow:
        return uow.categorias.get_children(parent_id)


def actualizar(uow: CategoriaUnitOfWork, id: int, categoria_in: CategoriaUpdate) -> Optional[Categoria]:
    with uow:
        db_categoria = uow.categorias.get_by_id(id)
        if not db_categoria or db_categoria.deleted_at is not None:
            return None

        data = categoria_in.model_dump(exclude_unset=True)
        if data.get("parent_id") == id:
            raise ValueError("Una categoría no puede ser su propio padre.")

        for key, value in data.items():
            setattr(db_categoria, key, value)
        db_categoria.updated_at = datetime.now(timezone.utc)
        return uow.categorias.add(db_categoria)


def eliminar(uow: CategoriaUnitOfWork, id: int) -> bool:
    """
    Realiza un borrado lógico (Soft Delete).
    Valida previamente que la categoría no tenga productos activos asociados.
    """
    with uow:
        db_categoria = uow.categorias.get_by_id(id)
        if not db_categoria or db_categoria.deleted_at is not None:
            return False

        # Validación estricta del parcial: HTTP 409 si tiene productos activos
        productos_activos = [p for p in db_categoria.productos if p.deleted_at is None]
        if productos_activos:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="No se puede eliminar la categoría porque tiene productos activos asociados."
            )

        # Aplicamos Soft Delete
        db_categoria.deleted_at = datetime.now(timezone.utc)
        uow.categorias.add(db_categoria)
        return True