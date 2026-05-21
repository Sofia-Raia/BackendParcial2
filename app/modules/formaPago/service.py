# app/modules/formaPago/service.py
from typing import List, Optional
from .unit_of_work import FormaPagoUnitOfWork
from .schemas import FormaPagoCreate, FormaPagoUpdate
from .models import FormaPago

def crear(uow: FormaPagoUnitOfWork, dto: FormaPagoCreate) -> FormaPago:
    with uow:
        nueva = FormaPago(**dto.model_dump())
        return uow.formas_pago.add(nueva)

def obtener_todas(uow: FormaPagoUnitOfWork, solo_habilitadas: bool = False) -> List[FormaPago]:
    with uow:
        if solo_habilitadas:
            return uow.formas_pago.get_all_active()
        return uow.formas_pago.get_all()

def obtener_por_codigo(uow: FormaPagoUnitOfWork, codigo: str) -> Optional[FormaPago]:
    with uow:
        return uow.formas_pago.session.get(FormaPago, codigo)

def actualizar(uow: FormaPagoUnitOfWork, codigo: str, dto: FormaPagoUpdate) -> Optional[FormaPago]:
    with uow:
        db_forma = uow.formas_pago.session.get(FormaPago, codigo)
        if not db_forma:
            return None
        data = dto.model_dump(exclude_unset=True)
        for key, value in data.items():
            setattr(db_forma, key, value)
        return uow.formas_pago.add(db_forma)

def eliminar(uow: FormaPagoUnitOfWork, codigo: str) -> bool:
    with uow:
        db_forma = uow.formas_pago.session.get(FormaPago, codigo)
        if not db_forma:
            return False
        uow.formas_pago.delete(db_forma)
        return True