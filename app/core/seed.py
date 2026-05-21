# app/core/seed.py
from sqlmodel import Session, select
from app.core.database import engine
from app.modules.rol.models import Rol, UsuarioRol
from app.modules.estadoPedido.models import EstadoPedido
from app.modules.formaPago.models import FormaPago
from app.modules.usuario.models import Usuario
from app.core.security import hash_password
from app.modules.pedido.models import Pedido
import app.main

def run_seed():
    print("Iniciando carga de datos semilla (Seed)...")
    with Session(engine) as session:
        # 1. Inicializar Roles del Sistema
        roles_data = [
            {"codigo": "ADMIN", "nombre": "Administrador", "descripcion": "Acceso total al sistema"},
            {"codigo": "CLIENT", "nombre": "Cliente", "descripcion": "Usuario comprador estándar"},
            {"codigo": "STOCK", "nombre": "Gestor de Stock", "descripcion": "Gestiona catálogo y disponibilidad"},
            {"codigo": "PEDIDOS", "nombre": "Gestor de Pedidos", "descripcion": "Avanza la máquina de estados de pedidos"}
        ]
        for r_data in roles_data:
            if not session.get(Rol, r_data["codigo"]):
                session.add(Rol(**r_data))
        
        # 2. Inicializar Formas de Pago
        formas_pago_data = [
            {"codigo": "EFECTIVO", "descripcion": "Pago en efectivo al entregar", "habilitado": True},
            {"codigo": "MERCADOPAGO", "descripcion": "Pago mediante MercadoPago (QR/Link)", "habilitado": True}
        ]
        for fp_data in formas_pago_data:
            if not session.get(FormaPago, fp_data["codigo"]):
                session.add(FormaPago(**fp_data))

        # 3. Inicializar Estados de Pedido (Máquina de Estados)
        estados_data = [
            {"codigo": "PENDIENTE", "descripcion": "Pedido recibido, pendiente de confirmación", "orden": 1, "es_terminal": False},
            {"codigo": "CONFIRMADO", "descripcion": "Pedido confirmado por el local", "orden": 2, "es_terminal": False},
            {"codigo": "EN_PREP", "descripcion": "En preparación en cocina", "orden": 3, "es_terminal": False},
            {"codigo": "EN_CAMINO", "descripcion": "En camino al domicilio del cliente", "orden": 4, "es_terminal": False},
            {"codigo": "ENTREGADO", "descripcion": "Entregado exitosamente", "orden": 5, "es_terminal": True},
            {"codigo": "CANCELADO", "descripcion": "Pedido cancelado", "orden": 99, "es_terminal": True}
        ]
        for est_data in estados_data:
            if not session.get(EstadoPedido, est_data["codigo"]):
                session.add(EstadoPedido(**est_data))
                
        # Consolidamos los datos maestros antes de crear al usuario
        session.commit()

        # 4. Inicializar Usuario Administrador por Defecto
        admin_email = "admin@admin.com"
        statement = select(Usuario).where(Usuario.email == admin_email)
        admin_user = session.exec(statement).first()
        
        if not admin_user:
            admin_user = Usuario(
                nombre="Admin",
                apellido="Sistema",
                email=admin_email,
                password_hash=hash_password("admin123"), # Contraseña por defecto exigida
                celular="0000000000"
            )
            session.add(admin_user)
            session.commit()
            session.refresh(admin_user)
            
            # Vincular el usuario recién creado con el rol ADMIN
            vinculo = UsuarioRol(usuario_id=admin_user.id, rol_codigo="ADMIN")
            session.add(vinculo)
            session.commit()
            
        print("Seed ejecutado con éxito. Base de datos lista para operar.")

if __name__ == "__main__":
    run_seed()