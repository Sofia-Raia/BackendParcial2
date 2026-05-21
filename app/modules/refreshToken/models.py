from datetime import datetime
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

# Evitamos que el editor marque en rojo "Usuario"
if TYPE_CHECKING:
    from app.modules.usuario.models import Usuario

class RefreshToken(SQLModel, table=True):
    __tablename__ = "refresh_token"
    
    # 1. CLAVE PRIMARIA (Mapea BIGSERIAL del diagrama a BIGINT autoincremental)
    id: Optional[int] = Field(default=None, primary_key=True)
    
    # 2. CLAVE FORÁNEA HACIA USUARIO (Un usuario puede tener varios tokens activos o historial)
    usuario_id: int = Field(foreign_key="usuario.id", nullable=False)
    
    # 3. ATRIBUTOS ESPECÍFICOS DEL DIAGRAMA
    # Almacena el hash del token (SHA-256 da 64 caracteres) obligatorio y único
    token_hash: str = Field(max_length=64, unique=True, nullable=False)
    
    # Fechas de control de la sesión
    expires_at: datetime = Field(nullable=False)
    revoked_at: Optional[datetime] = Field(default=None) # Se completa de forma segura al hacer logout
    
    # 4. AUDITORÍA (Mapea el TIMESTAMPTZ del diagrama)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # 5. RELACIÓN INVERSA CON USUARIO
    usuario: "Usuario" = Relationship(back_populates="tokens")