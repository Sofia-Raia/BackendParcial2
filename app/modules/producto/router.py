# app/modules/producto/router.py
from fastapi import APIRouter, HTTPException, Path, Query, status, Depends
from sqlmodel import Session
from typing import List, Annotated, Optional

from . import schemas, service
from .unit_of_work import ProductoUnitOfWork
from app.core.database import get_session
from app.modules.categoria.schemas import RespuestaEstandar
from app.core.deps import RoleChecker

router = APIRouter(prefix="/productos", tags=["Productos"])

def get_producto_uow(session: Session = Depends(get_session)) -> ProductoUnitOfWork:
    return ProductoUnitOfWork(session)

# ── PUBLIC ENDPOINTS ──────────────────────────────────────────────────────────

@router.get("/", response_model=RespuestaEstandar[List[schemas.ProductoRead]])
def listar_productos(
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(le=100)] = 50,
    nombre: Annotated[Optional[str], Query(description="Filtrar por texto")] = None,
    categoria_id: Annotated[Optional[int], Query(description="Filtrar por ID de categoría")] = None,
    disponible: Annotated[Optional[bool], Query(description="Filtrar por disponibilidad")] = None,
    uow: ProductoUnitOfWork = Depends(get_producto_uow)
):
    productos = service.obtener_todos(uow, skip, limit, nombre, categoria_id, disponible)
    return {"message": "Productos listados", "data": productos}

@router.get("/{id}", response_model=RespuestaEstandar[schemas.ProductoRead], status_code=status.HTTP_200_OK)
def detalle_producto(id: int = Path(..., gt=0), uow: ProductoUnitOfWork = Depends(get_producto_uow)):
    producto = service.obtener_por_id(uow, id)
    if not producto:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return {"message": "Producto encontrado", "data": producto}

# ── ADMIN ENDPOINTS ───────────────────────────────────────────────────────────

@router.post(
    "/",
    response_model=RespuestaEstandar[schemas.ProductoRead],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(RoleChecker(["ADMIN"]))]
)
def alta_producto(producto: schemas.ProductoCreate, uow: ProductoUnitOfWork = Depends(get_producto_uow)):
    nuevo = service.crear(uow, producto)
    return {"message": "Producto creado", "data": nuevo}

@router.put(
    "/{id}",
    response_model=RespuestaEstandar[schemas.ProductoRead],
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(RoleChecker(["ADMIN"]))]
)
def actualizar_producto(producto: schemas.ProductoUpdate, id: int = Path(..., gt=0), uow: ProductoUnitOfWork = Depends(get_producto_uow)):
    actualizado = service.actualizar(uow, id, producto)
    if not actualizado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return {"message": "Producto actualizado con éxito", "data": actualizado}

@router.delete("/{id}", response_model=RespuestaEstandar[None], status_code=status.HTTP_200_OK, dependencies=[Depends(RoleChecker(["ADMIN"]))])
def borrar_producto(id: int = Path(..., gt=0), uow: ProductoUnitOfWork = Depends(get_producto_uow)):
    eliminado = service.eliminar(uow, id)
    if not eliminado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return {"message": "Producto eliminado con éxito", "data": None}

# ── MIXED ROLES ENDPOINTS (ADMIN & STOCK) ─────────────────────────────────────

@router.patch(
    "/{id}/disponibilidad",
    response_model=RespuestaEstandar[schemas.ProductoRead],
    status_code=status.HTTP_200_OK,
    summary="Activar/Desactivar producto (Solo ADMIN y STOCK)",
    dependencies=[Depends(RoleChecker(["ADMIN", "STOCK"]))]
)
def modificar_disponibilidad(
    payload: schemas.ProductoDisponibilidadUpdate, 
    id: int = Path(..., gt=0), 
    uow: ProductoUnitOfWork = Depends(get_producto_uow)
):
    actualizado = service.actualizar_disponibilidad(uow, id, payload)
    if not actualizado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return {"message": "Disponibilidad actualizada", "data": actualizado}