from datetime import datetime
from typing import List, Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Text  # <-- AGREGADO PARA EL TIPO TEXTO LARGO

# Evitamos importaciones circulares para los tipados del editor
if TYPE_CHECKING:
    from app.modules.categoria.models import Categoria
    from app.modules.ingrediente.models import Ingrediente
    from app.modules.detallePedido.models import DetallePedido


# ─────────────────────────────────────────────────────────────────────────────
# Tabla de enlace N:M  →  Producto ↔ Categoria
# ─────────────────────────────────────────────────────────────────────────────
class ProductoCategoria(SQLModel, table=True):
    __tablename__ = "producto_categoria"

    producto_id: int = Field(foreign_key="producto.id", ondelete="CASCADE", primary_key=True)
    categoria_id: int = Field(foreign_key="categorias.id", ondelete="CASCADE", primary_key=True) # <-- ACÁ VA LA S


# ─────────────────────────────────────────────────────────────────────────────
# Tabla de enlace N:M  →  Producto ↔ Ingrediente
# ─────────────────────────────────────────────────────────────────────────────
class ProductoIngrediente(SQLModel, table=True):
    __tablename__ = "producto_ingrediente"
    
    producto_id: int = Field(foreign_key="producto.id", ondelete="CASCADE", primary_key=True)
    ingrediente_id: int = Field(foreign_key="ingredientes.id", ondelete="CASCADE", primary_key=True) 
    es_removible: bool = Field(default=False, nullable=False)

# ─────────────────────────────────────────────────────────────────────────────
# Entidad Principal: Producto
# ─────────────────────────────────────────────────────────────────────────────
class Producto(SQLModel, table=True):
    __tablename__ = "producto"

    # 1. CLAVE PRIMARIA
    id: Optional[int] = Field(default=None, primary_key=True)
    
    # 2. ATRIBUTOS ESPECÍFICOS DEL DIAGRAMA
    nombre: str = Field(max_length=150, nullable=False)
    
    # CORREGIDO: Uso de sa_type=Text
    descripcion: Optional[str] = Field(default=None, sa_type=Text) 
    precio_base: float = Field(nullable=False, ge=0)
    
    # CORREGIDO: Uso de sa_type=Text
    imagenes_url: Optional[str] = Field(default=None, sa_type=Text)
    
    stock_cantidad: int = Field(default=0, ge=0, nullable=False)
    disponible: bool = Field(default=True, nullable=False)

    # 3. AUDITORÍA
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    deleted_at: Optional[datetime] = Field(default=None)

    # ── RELACIONES N:M (INTERNAS DEL DOMINIO) ──────────────────────────────────
    
    categorias: List["Categoria"] = Relationship(
        back_populates="productos",
        link_model=ProductoCategoria,
    )
    
    ingredientes: List["Ingrediente"] = Relationship(
        back_populates="productos",
        link_model=ProductoIngrediente,
    )

    # ── RELACIONES CON OTROS DOMINIOS (DOMINIO 3) ──────────────────────────────
    detalles: List["DetallePedido"] = Relationship(back_populates="producto")