from datetime import datetime
from typing import TYPE_CHECKING, List, Optional
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from app.modules.usuario.models import Usuario

# =========================================================================
# 1. TABLA INTERMEDIA: UsuarioRol (N:M)
# =========================================================================
class UsuarioRol(SQLModel, table=True):
    __tablename__ = "usuario_rol"
    
    # Claves primarias compuestas que actúan como FKs
    usuario_id: int = Field(foreign_key="usuario.id", primary_key=True)
    rol_codigo: str = Field(foreign_key="rol.codigo", primary_key=True, max_length=20)
    
    # Atributos específicos de la relación según tu diagrama de auditoría
    asignado_por_id: Optional[int] = Field(default=None, foreign_key="usuario.id")
    expires_at: Optional[datetime] = Field(default=None)
    
    # Auditoría básica de la asignación
    created_at: datetime = Field(default_factory=datetime.utcnow)


# =========================================================================
# 2. ENTIDAD PRINCIPAL: Rol
# =========================================================================
class Rol(SQLModel, table=True):
    __tablename__ = "rol"
    
    # Clave Primaria Semántica (VARCHAR(20)) según tu diagrama
    codigo: str = Field(primary_key=True, max_length=20)
    nombre: str = Field(max_length=50, unique=True, nullable=False)
    descripcion: Optional[str] = Field(default=None) # TEXT en MySQL
    
    # CORRECCIÓN: Le decimos a SQLAlchemy qué columnas exactas mirar
    usuarios: List["Usuario"] = Relationship(
        back_populates="roles", 
        link_model=UsuarioRol,
        sa_relationship_kwargs={
            "primaryjoin": "Rol.codigo == UsuarioRol.rol_codigo",
            "secondaryjoin": "Usuario.id == UsuarioRol.usuario_id"
        }
    )