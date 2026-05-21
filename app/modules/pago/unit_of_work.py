# app/modules/pago/unit_of_work.py
from sqlmodel import Session
from typing import Self
from app.modules.pago.repository import PagoRepository

class PagoUnitOfWork:
    def __init__(self, session: Session):
        self.session = session
        self.repository = PagoRepository(self.session)

    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type, exc_val, traceback):
        if exc_type is not None:
            self.rollback()

    def commit(self):
        self.session.commit()

    def rollback(self):
        self.session.rollback()