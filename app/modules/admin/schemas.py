# app/modules/admin/schemas.py
from pydantic import BaseModel, Field
from typing import List, Optional

class UsuarioAdminUpdate(BaseModel):
    nombre: Optional[str] = Field(None, max_length=80)
    apellido: Optional[str] = Field(None, max_length=80)
    celular: Optional[str] = Field(None, max_length=20)
    # Permite inhabilitar o restaurar a un usuario directamente desde el panel
    eliminado: Optional[bool] = None

class UsuarioRolesUpdate(BaseModel):
    # Exige al menos un rol para evitar dejar usuarios huerfanos en el sistema
    rol_codigos: List[str] = Field(..., min_length=1, description="Lista de códigos de roles, ej: ['ADMIN', 'CLIENT']")