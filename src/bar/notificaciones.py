"""Patrón Observer: los notificadores se suscriben al evento "pedido listo".

SOLID aplicado:
- ISP: la interfaz Notificador tiene un único método; los clientes no
  dependen de métodos que no usan.
- DIP: PedidoService depende de esta abstracción, no de una clase concreta.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from .modelos import Pedido


class Notificador(ABC):
    @abstractmethod
    def pedido_listo(self, pedido: Pedido) -> None:
        """Se invoca cuando el pedido está listo para retirar."""


class NotificadorEnMemoria(Notificador):
    """Guarda los mensajes; útil para pruebas y para la demo."""

    def __init__(self) -> None:
        self.mensajes: list[str] = []

    def pedido_listo(self, pedido: Pedido) -> None:
        self.mensajes.append(
            f"{pedido.cliente}: tu pedido {pedido.id} está listo para retirar"
        )


class NotificadorConsola(Notificador):
    def pedido_listo(self, pedido: Pedido) -> None:
        print(f"[PUSH] {pedido.cliente}: tu pedido {pedido.id} está listo")
