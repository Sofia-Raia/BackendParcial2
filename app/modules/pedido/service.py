# app/modules/pedido/service.py
from datetime import datetime, timezone
from typing import Sequence, Optional
from fastapi import HTTPException, status
from .unit_of_work import PedidoUnitOfWork
from .schemas import PedidoCreate, EstadoPedidoUpdate
from .models import Pedido
from app.modules.detallePedido.models import DetallePedido
from app.modules.historialEstadoPedido.models import HistorialEstadoPedido

# Máquina de estados (Finite State Machine) dictando las transiciones válidas
FSM_TRANSITIONS = {
    "PENDIENTE": ["CONFIRMADO", "CANCELADO"],
    "CONFIRMADO": ["EN_PREP", "CANCELADO"],
    "EN_PREP": ["EN_CAMINO"],
    "EN_CAMINO": ["ENTREGADO"],
    "ENTREGADO": [],
    "CANCELADO": []
}

def crear_pedido(uow: PedidoUnitOfWork, usuario_id: int, dto: PedidoCreate) -> Pedido:
    """
    Crea el pedido aplicando Unit of Work (transacción atómica) y 
    Snapshot Pattern (congelando el precio del producto).
    """
    with uow:
        # 1. Validar estado inicial
        estado_inicial = uow.estados.session.get(uow.estados.model, "PENDIENTE")
        if not estado_inicial:
            raise HTTPException(status_code=500, detail="Estado 'PENDIENTE' no configurado en BD.")

        subtotal_pedido = 0.0
        detalles_db = []

        # 2. Procesar carrito (Snapshot Pattern)
        for item in dto.detalles:
            producto = uow.productos.get_by_id(item.producto_id)
            if not producto or producto.deleted_at is not None or not producto.disponible:
                raise HTTPException(status_code=400, detail=f"Producto {item.producto_id} no disponible.")
            
            if producto.stock_cantidad < item.cantidad:
                raise HTTPException(status_code=400, detail=f"Stock insuficiente para {producto.nombre}.")

            # Descontar stock (Requerimiento de gestor de stock/pedidos)
            producto.stock_cantidad -= item.cantidad
            uow.productos.add(producto)

            # Congelar precio
            precio_congelado = producto.precio_base
            subtotal_item = precio_congelado * item.cantidad
            subtotal_pedido += subtotal_item

            detalles_db.append(DetallePedido(
                producto_id=producto.id,
                cantidad=item.cantidad,
                precio_unitario=precio_congelado,
                subtotal_item=subtotal_item
            ))

        costo_envio = 50.0 if dto.direccion_id else 0.0
        total_pedido = subtotal_pedido + costo_envio

        # 3. Crear cabecera del Pedido
        nuevo_pedido = Pedido(
            usuario_id=usuario_id,
            direccion_id=dto.direccion_id,
            estado_codigo="PENDIENTE",
            forma_pago_codigo=dto.forma_pago_codigo,
            subtotal=subtotal_pedido,
            descuento=0.0,
            costo_envio=costo_envio,
            total=total_pedido,
            notas=dto.notas
        )
        uow.pedidos.add(nuevo_pedido) # Flush interno asigna ID

        # 4. Asociar detalles
        for det in detalles_db:
            det.pedido_id = nuevo_pedido.id
            uow.detalles.add(det)

        # 5. Audit Trail (Append-Only)
        historial = HistorialEstadoPedido(
            pedido_id=nuevo_pedido.id,
            estado_desde_codigo=None,
            estado_hacia_codigo="PENDIENTE",
            usuario_id=usuario_id,
            justificacion="Creación inicial del pedido"
        )
        uow.historial.add(historial)
        
        # El context manager hace commit() de todo junto (UoW)
        return nuevo_pedido

def avanzar_estado(uow: PedidoUnitOfWork, pedido_id: int, usuario_id: int, dto: EstadoPedidoUpdate) -> Pedido:
    """Lógica de FSM y Audit Trail. Restringido según rol en el router."""
    with uow:
        pedido = uow.pedidos.get_by_id(pedido_id)
        if not pedido:
            raise HTTPException(status_code=404, detail="Pedido no encontrado.")

        estado_actual = pedido.estado_codigo
        nuevo_estado = dto.nuevo_estado

        if nuevo_estado not in FSM_TRANSITIONS.get(estado_actual, []):
            raise HTTPException(
                status_code=400, 
                detail=f"Transición inválida: No se puede pasar de {estado_actual} a {nuevo_estado}."
            )

        # Actualizar cabecera
        pedido.estado_codigo = nuevo_estado
        pedido.updated_at = datetime.now(timezone.utc)
        uow.pedidos.add(pedido)

        # Audit Trail
        historial = HistorialEstadoPedido(
            pedido_id=pedido.id,
            estado_desde_codigo=estado_actual,
            estado_hacia_codigo=nuevo_estado,
            usuario_id=usuario_id,
            justificacion=dto.justificacion
        )
        uow.historial.add(historial)

        return pedido

def cancelar_pedido_cliente(uow: PedidoUnitOfWork, pedido_id: int, usuario_id: int) -> Pedido:
    """Un cliente solo puede cancelar si está PENDIENTE o CONFIRMADO."""
    with uow:
        pedido = uow.pedidos.get_by_id(pedido_id)
        if not pedido or pedido.usuario_id != usuario_id:
            raise HTTPException(status_code=404, detail="Pedido no encontrado.")

        if pedido.estado_codigo not in ["PENDIENTE", "CONFIRMADO"]:
            raise HTTPException(
                status_code=400, 
                detail="El pedido ya está en preparación o posterior y no puede ser cancelado por el cliente."
            )

        return avanzar_estado(
            uow, 
            pedido_id, 
            usuario_id, 
            EstadoPedidoUpdate(nuevo_estado="CANCELADO", justificacion="Cancelado por el cliente")
        )