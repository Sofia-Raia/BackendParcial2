from datetime import datetime
from typing import List, Optional
from sqlmodel import SQLModel, Field, Relationship

# =========================================================================
# IMPORTACIONES ABSOLUTAS DE LOS OTROS MÓDULOS DE TU PROYECTO
# =========================================================================
from app.modules.rol.models import Rol, UsuarioRol
from app.modules.direccionEntrega.models import DireccionEntrega
from app.modules.refreshToken.models import RefreshToken


class Usuario(SQLModel, table=True):
    __tablename__ = "usuario"
    
    # 1. CLAVE PRIMARIA (BIGSERIAL del diagrama a BIGINT autoincremental)
    id: Optional[int] = Field(default=None, primary_key=True)
    
    # 2. DATOS PERSONALES DEL USUARIO
    nombre: str = Field(max_length=80, nullable=False)
    apellido: str = Field(max_length=80, nullable=False)
    email: str = Field(max_length=254, unique=True, nullable=False) # NN, UQ
    celular: Optional[str] = Field(default=None, max_length=20)
    password_hash: str = Field(max_length=60, nullable=False) # NN, bcrypt
    
    # 3. CAMPOS DE AUDITORÍA Y BORRADO LÓGICO (Soft Delete)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    deleted_at: Optional[datetime] = Field(default=None)
    
    # =========================================================================
    # RELACIONES INTERNAS DEL DOMINIO 1
    # =========================================================================
    
    # CORRECCIÓN: Le decimos a SQLAlchemy qué columnas exactas mirar
    roles: List[Rol] = Relationship(
        back_populates="usuarios", 
        link_model=UsuarioRol,
        sa_relationship_kwargs={
            "primaryjoin": "Usuario.id == UsuarioRol.usuario_id",
            "secondaryjoin": "Rol.codigo == UsuarioRol.rol_codigo"
        }
    )
    
    # Relación One-to-Many hacia DireccionEntrega (1 usuario tiene muchas direcciones)
    direcciones: List[DireccionEntrega] = Relationship(back_populates="usuario")
    
    # Relación One-to-Many hacia RefreshToken (1 usuario maneja varias sesiones/historial)
    tokens: List[RefreshToken] = Relationship(back_populates="usuario")
    
    # =========================================================================
    # RELACIONES UNIDIRECCIONALES CON OTROS DOMINIOS (2 y 3)
    # =========================================================================
    
    # Historial de pedidos que ha realizado este cliente 
    # (Relación unidireccional estricta, Pedido no conoce a Usuario)
    pedidos: List["Pedido"] = Relationship()
    
    # Historial de cambios de estado que este usuario (empleado/admin) ejecutó en el sistema
    estados_modificados: List["HistorialEstadoPedido"] = Relationship()