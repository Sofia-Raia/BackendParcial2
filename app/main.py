from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# =============================================================================
# 1. IMPORTACIÓN DE ROUTERS
# =============================================================================
from app.modules.producto.router import router as producto_router
from app.modules.categoria.router import router as categoria_router
from app.modules.ingrediente.router import router as ingrediente_router
from app.modules.usuario.router import router as usuario_router
from app.modules.rol.router import router as rol_router
from app.modules.direccionEntrega.router import router as direccion_router
from app.modules.refreshToken.router import router as refresh_token_router
from app.modules.admin.router import router as admin_router # Agregado módulo Admin

from app.modules.formaPago.router import router as forma_pago_router
from app.modules.estadoPedido.router import router as estado_pedido_router
from app.modules.pedido.router import router as pedido_router
from app.modules.pago.router import router as pago_router
# Eliminados detalle_pedido_router y historial_router ya que no tienen endpoints propios

# =============================================================================
# 2. CONFIGURACIÓN DE BASE DE DATOS Y MODELOS
# =============================================================================
from app.core.database import create_db_and_tables

from app.modules.categoria.models import Categoria
from app.modules.ingrediente.models import Ingrediente
from app.modules.producto.models import Producto, ProductoCategoria, ProductoIngrediente
from app.modules.usuario.models import Usuario
from app.modules.rol.models import Rol, UsuarioRol
from app.modules.direccionEntrega.models import DireccionEntrega
from app.modules.refreshToken.models import RefreshToken

from app.modules.formaPago.models import FormaPago
from app.modules.estadoPedido.models import EstadoPedido
from app.modules.pedido.models import Pedido
from app.modules.detallePedido.models import DetallePedido
from app.modules.pago.models import Pago
from app.modules.historialEstadoPedido.models import HistorialEstadoPedido

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Crea todas las tablas en orden respetando las claves foráneas en MySQL
    create_db_and_tables() 
    yield

def create_app() -> FastAPI:
    app = FastAPI(
        title="Parcial 2 - API Integradora",
        description="Backend FastAPI con UoW, Repository y FSM de Pedidos",
        version="1.0.0",
        lifespan=lifespan,
    )

    # Configuración de CORS con soporte estricto de credenciales para cookies HttpOnly
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # =========================================================================
    # 3. REGISTRO DE RUTAS CON PREFIJO DE CONTROL DE VERSIONES
    # =========================================================================
    # Agrupamos los endpoints bajo el prefijo global requerido por el parcial
    app.include_router(usuario_router, prefix="/api/v1")
    app.include_router(producto_router, prefix="/api/v1")
    app.include_router(categoria_router, prefix="/api/v1")
    app.include_router(direccion_router, prefix="/api/v1")
    app.include_router(pedido_router, prefix="/api/v1")
    app.include_router(admin_router, prefix="/api/v1") # Registro del router de Administración
    
    # Routers de soporte o infraestructura interna
    app.include_router(ingrediente_router, prefix="/api/v1")
    app.include_router(rol_router, prefix="/api/v1")
    app.include_router(refresh_token_router, prefix="/api/v1")
    app.include_router(forma_pago_router, prefix="/api/v1")
    app.include_router(estado_pedido_router, prefix="/api/v1") 
    app.include_router(pago_router, prefix="/api/v1")

    return app

app = create_app()