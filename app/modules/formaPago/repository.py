
# app/modules/formaPago/repository.py
from sqlmodel import Session, select
from typing import List
from app.core.repository import BaseRepository
from .models import FormaPago

class FormaPagoRepository(BaseRepository[FormaPago]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, FormaPago)

    def get_all_active(self) -> List[FormaPago]:
        """Devuelve únicamente las formas de pago habilitadas."""
        statement = select(FormaPago).where(FormaPago.habilitado == True)
        return self.session.exec(statement).all()

