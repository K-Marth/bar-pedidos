"""Patrón Repository: oculta cómo y dónde se guardan los pedidos.

Hoy es en memoria; mañana podría ser SQLite o una API sin tocar o afectar el servicio.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from .modelos import Pedido


class PedidoRepository(ABC):
    @abstractmethod
    def guardar(self, pedido: Pedido) -> None: ...

    @abstractmethod
    def obtener(self, id_pedido: str) -> Pedido | None: ...


class PedidoRepositoryMemoria(PedidoRepository):
    def __init__(self) -> None:
        self._datos: dict[str, Pedido] = {}

    def guardar(self, pedido: Pedido) -> None:
        self._datos[pedido.id] = pedido

    def obtener(self, id_pedido: str) -> Pedido | None:
        return self._datos.get(id_pedido)
