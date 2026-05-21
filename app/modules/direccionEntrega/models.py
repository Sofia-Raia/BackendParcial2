from datetime import datetime
from typing import TYPE_CHECKING, Optional
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from app.modules.usuario.models import Usuario

class DireccionEntrega(SQLModel, table=True):
    __tablename__ = "direccion_entrega"
    
    # 1. CLAVE PRIMARIA (Mapea el BIGSERIAL del diagrama a un BIGINT autoincremental en MySQL)
    id: Optional[int] = Field(default=None, primary_key=True)
    
    # 2. CLAVE FORÁNEA (Relación N a 1: Muchas direcciones pertenecen a un mismo usuario)
    usuario_id: int = Field(foreign_key="usuario.id", nullable=False)
    
    # 3. ATRIBUTOS ESPECÍFICOS DEL DIAGRAMA
    alias: Optional[str] = Field(default=None, max_length=50) # Ejemplo: "Casa", "Oficina"
    linea1: str = Field(nullable=False) # Dirección principal (Calle, número, etc.)
    linea2: Optional[str] = Field(default=None) # Datos extra (Piso, departamento)
    ciudad: str = Field(max_length=100, nullable=False)
    provincia: str = Field(max_length=100, nullable=False)
    codigo_postal: str = Field(max_length=10, nullable=False)
    
    # Coordenadas geográficas obligatorias para el mapa del delivery (Mapean a DECIMAL(9,6) en MySQL)
    latitud: Optional[float] = Field(default=None)  
    longitud: Optional[float] = Field(default=None) 
    
    # Flag para identificar cuál es la dirección activa o predeterminada del cliente
    es_principal: bool = Field(default=False, nullable=False)
    
    # 4. CAMPOS DE AUDITORÍA Y BORRADO LÓGICO (Soft Delete)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    deleted_at: Optional[datetime] = Field(default=None)
    
    # 5. RELACIÓN INVERSA CON USUARIO
    # Usamos el tipado en cadena de texto ("Usuario") de forma lazy para que 
    # Python no intente importarlo en este momento y evitar referencias circulares.
    usuario: "Usuario" = Relationship(back_populates="direcciones")