"""Prueba la demo de forma rápida haciendo lo siguiente: python src/demo.py"""
from decimal import Decimal

from bar.modelos import EstadoPedido, ItemPedido, Producto
from bar.notificaciones import NotificadorConsola
from bar.promociones import DosPorUno
from bar.repositorio import PedidoRepositoryMemoria
from bar.servicio import PedidoService

cafe = Producto("CAF", "Café", Decimal("1.50"))
sandwich = Producto("SAN", "Sándwich", Decimal("3.00"))

servicio = PedidoService(PedidoRepositoryMemoria(), DosPorUno("CAF"))
servicio.suscribir(NotificadorConsola())

pedido = servicio.crear_pedido("Ana", [ItemPedido(cafe, 2), ItemPedido(sandwich, 1)])
print(f"Pedido {pedido.id} total: ${servicio.calcular_total(pedido)}")
servicio.cambiar_estado(pedido.id, EstadoPedido.EN_PREPARACION)
servicio.cambiar_estado(pedido.id, EstadoPedido.LISTO)
