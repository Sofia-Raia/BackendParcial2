# app/modules/ingrediente/schemas.py
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class IngredienteBase(BaseModel):
    nombre: str = Field(..., max_length=100)
    descripcion: Optional[str] = None
    es_alergeno: bool = False

class IngredienteCreate(IngredienteBase): 
    pass

class IngredienteUpdate(BaseModel):
    nombre: Optional[str] = Field(None, max_length=100)
    descripcion: Optional[str] = None
    es_alergeno: Optional[bool] = None

class IngredienteRead(IngredienteBase):
    id: int
    created_at: datetime
    updated_at: datetime # Cuidado: en tu models.py de ingrediente no declaraste updated_at, agregalo al modelo o quitalo de acá. Asumiré que lo agregarás.
    
    class Config: 
        from_attributes = True