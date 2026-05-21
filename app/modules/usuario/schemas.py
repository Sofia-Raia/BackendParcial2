from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

class UsuarioRegister(BaseModel):
    nombre: str = Field(..., max_length=80)
    apellido: str = Field(..., max_length=80)
    email: EmailStr = Field(..., max_length=254)
    password: str = Field(..., min_length=6, max_length=100)
    celular: Optional[str] = Field(default=None, max_length=20)

class UsuarioLogin(BaseModel):
    email: EmailStr
    password: str

class RolResponse(BaseModel):
    codigo: str
    nombre: str

    class Config:
        from_attributes = True

class UsuarioResponse(BaseModel):
    id: int
    nombre: str
    apellido: str
    email: EmailStr
    celular: Optional[str]
    roles: List[RolResponse]
    created_at: datetime

    class Config:
        from_attributes = True