"""Modelos del dominio: Producto, ItemPedido, EstadoPedido y Pedido.

Principio SRP: estas clases solo representan datos y reglas propias del
pedido. No calculan promociones ni envían notificaciones.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum


class EstadoPedido(Enum):
    CREADO = "creado"
    EN_PREPARACION = "en_preparacion"
    LISTO = "listo"
    RETIRADO = "retirado"


# Transiciones permitidas: un pedido solo avanza hacia adelante.
TRANSICIONES = {
    EstadoPedido.CREADO: {EstadoPedido.EN_PREPARACION},
    EstadoPedido.EN_PREPARACION: {EstadoPedido.LISTO},
    EstadoPedido.LISTO: {EstadoPedido.RETIRADO},
    EstadoPedido.RETIRADO: set(),
}


@dataclass(frozen=True)
class Producto:
    codigo: str
    nombre: str
    precio: Decimal


@dataclass(frozen=True)
class ItemPedido:
    producto: Producto
    cantidad: int

    def __post_init__(self) -> None:
        if self.cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero")

    @property
    def subtotal(self) -> Decimal:
        return self.producto.precio * self.cantidad


@dataclass
class Pedido:
    id: str
    cliente: str
    items: list[ItemPedido] = field(default_factory=list)
    estado: EstadoPedido = EstadoPedido.CREADO

    def __post_init__(self) -> None:
        if not self.items:
            raise ValueError("Un pedido debe tener al menos un ítem")

    @property
    def subtotal(self) -> Decimal:
        return sum((i.subtotal for i in self.items), Decimal("0"))

    def avanzar_a(self, nuevo: EstadoPedido) -> None:
        if nuevo not in TRANSICIONES[self.estado]:
            raise ValueError(
                f"Transición no permitida: {self.estado.value} -> {nuevo.value}"
            )
        self.estado = nuevo
