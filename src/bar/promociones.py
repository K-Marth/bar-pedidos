"""Patrón Strategy: cada promoción es una estrategia intercambiable.

SOLID aplicado:
- Open/Closed: para agregar una promoción nueva se crea una clase nueva;
  PedidoService no se modifica.
- Liskov: cualquier Promocion puede usarse donde se espera la interfaz y
  siempre devuelve un descuento >= 0 y <= subtotal.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from decimal import Decimal, ROUND_HALF_UP

from .modelos import Pedido

CENTAVO = Decimal("0.01")


class Promocion(ABC):
    nombre: str = "promocion"

    @abstractmethod
    def descuento(self, pedido: Pedido) -> Decimal:
        """Monto a descontar del subtotal del pedido."""


class SinPromocion(Promocion):
    nombre = "sin_promocion"

    def descuento(self, pedido: Pedido) -> Decimal:
        return Decimal("0.00")


class DescuentoPorcentual(Promocion):
    nombre = "descuento_porcentual"

    def __init__(self, porcentaje: Decimal) -> None:
        if not (Decimal("0") <= porcentaje <= Decimal("100")):
            raise ValueError("El porcentaje debe estar entre 0 y 100")
        self.porcentaje = porcentaje

    def descuento(self, pedido: Pedido) -> Decimal:
        valor = pedido.subtotal * self.porcentaje / Decimal("100")
        return valor.quantize(CENTAVO, rounding=ROUND_HALF_UP)


class DosPorUno(Promocion):
    """Por cada par de unidades de un producto, una es gratis."""

    nombre = "dos_por_uno"

    def __init__(self, codigo_producto: str) -> None:
        self.codigo_producto = codigo_producto

    def descuento(self, pedido: Pedido) -> Decimal:
        total = Decimal("0.00")
        for item in pedido.items:
            if item.producto.codigo == self.codigo_producto:
                gratis = item.cantidad // 2
                total += item.producto.precio * gratis
        return total.quantize(CENTAVO, rounding=ROUND_HALF_UP)
