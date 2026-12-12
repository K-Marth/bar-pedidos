"""PedidoService: orquesta crear pedido, calcular total y notificar.

SRP: coordina; no calcula descuentos (Promocion), no guarda (Repository) y
no envía mensajes (Notificador). DIP: recibe todo por el constructor.
"""
from __future__ import annotations

from decimal import Decimal
from itertools import count

from .modelos import EstadoPedido, ItemPedido, Pedido
from .notificaciones import Notificador
from .promociones import Promocion, SinPromocion
from .repositorio import PedidoRepository


class PedidoService:
    def __init__(
        self,
        repositorio: PedidoRepository,
        promocion: Promocion | None = None,
    ) -> None:
        self._repositorio = repositorio
        self._promocion = promocion or SinPromocion()
        self._observadores: list[Notificador] = []
        self._secuencia = count(1)

    # --- Observer ---
    def suscribir(self, notificador: Notificador) -> None:
        self._observadores.append(notificador)

    def _notificar_listo(self, pedido: Pedido) -> None:
        for obs in self._observadores:
            obs.pedido_listo(pedido)

    # --- Casos de uso ---
    def crear_pedido(self, cliente: str, items: list[ItemPedido]) -> Pedido:
        pedido = Pedido(id=f"P{next(self._secuencia):04d}", cliente=cliente, items=items)
        self._repositorio.guardar(pedido)
        return pedido

    def calcular_total(self, pedido: Pedido) -> Decimal:
        return pedido.subtotal - self._promocion.descuento(pedido)

    def cambiar_estado(self, id_pedido: str, nuevo: EstadoPedido) -> Pedido:
        pedido = self._repositorio.obtener(id_pedido)
        if pedido is None:
            raise KeyError(f"No existe el pedido {id_pedido}")
        pedido.avanzar_a(nuevo)
        self._repositorio.guardar(pedido)
        if nuevo is EstadoPedido.LISTO:
            self._notificar_listo(pedido)
        return pedido
