# app/modules/direccionEntrega/repository.py
from sqlmodel import Session, select
from typing import List, Optional
from app.core.repository import BaseRepository
from .models import DireccionEntrega

class DireccionEntregaRepository(BaseRepository[DireccionEntrega]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, DireccionEntrega)

    def get_all_by_usuario(self, usuario_id: int) -> List[DireccionEntrega]:
        """Retorna todas las direcciones activas de un usuario específico."""
        statement = (
            select(DireccionEntrega)
            .where(DireccionEntrega.usuario_id == usuario_id)
            .where(DireccionEntrega.deleted_at.is_(None))
        )
        return self.session.exec(statement).all()

    def deactivate_other_principals(self, usuario_id: int, current_id: int) -> None:
        """Pone en False el flag es_principal de todas las demás direcciones activas del usuario."""
        statement = (
            select(DireccionEntrega)
            .where(DireccionEntrega.usuario_id == usuario_id)
            .where(DireccionEntrega.id != current_id)
            .where(DireccionEntrega.es_principal == True)
            .where(DireccionEntrega.deleted_at.is_(None))
        )
        otras_principales = self.session.exec(statement).all()
        for direccion in otras_principales:
            direccion.es_principal = False
            self.session.add(direccion)
        self.session.flush()