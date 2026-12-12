from decimal import Decimal

import pytest

from bar.modelos import EstadoPedido, ItemPedido, Pedido, Producto
from bar.notificaciones import NotificadorEnMemoria
from bar.promociones import DescuentoPorcentual, DosPorUno, SinPromocion
from bar.repositorio import PedidoRepositoryMemoria
from bar.servicio import PedidoService

CAFE = Producto("CAF", "Café", Decimal("1.50"))
SANDWICH = Producto("SAN", "Sándwich", Decimal("3.00"))


@pytest.fixture
def servicio():
    return PedidoService(PedidoRepositoryMemoria())


# 1. Crear pedido con ítems
def test_crear_pedido_con_items(servicio):
    pedido = servicio.crear_pedido("Ana", [ItemPedido(CAFE, 2), ItemPedido(SANDWICH, 1)])
    assert pedido.id == "P0001"
    assert pedido.estado is EstadoPedido.CREADO
    assert len(pedido.items) == 2


# 2. Rechazar pedido vacío
def test_rechaza_pedido_vacio(servicio):
    with pytest.raises(ValueError):
        servicio.crear_pedido("Ana", [])


# 3. Total sin promoción
def test_total_sin_promocion(servicio):
    pedido = servicio.crear_pedido("Ana", [ItemPedido(CAFE, 2), ItemPedido(SANDWICH, 1)])
    assert servicio.calcular_total(pedido) == Decimal("6.00")


# 4. Total con descuento porcentual
def test_total_con_descuento_porcentual():
    servicio = PedidoService(PedidoRepositoryMemoria(), DescuentoPorcentual(Decimal("10")))
    pedido = servicio.crear_pedido("Ana", [ItemPedido(SANDWICH, 2)])
    assert servicio.calcular_total(pedido) == Decimal("5.40")


# 5. Total con 2x1
def test_total_con_dos_por_uno():
    servicio = PedidoService(PedidoRepositoryMemoria(), DosPorUno("CAF"))
    pedido = servicio.crear_pedido("Ana", [ItemPedido(CAFE, 3), ItemPedido(SANDWICH, 1)])
    # 3 cafés: 1 gratis -> 4.50 + 3.00 - 1.50 = 6.00
    assert servicio.calcular_total(pedido) == Decimal("6.00")


# 6. Cambio de estado válido e inválido
def test_cambio_de_estado(servicio):
    pedido = servicio.crear_pedido("Ana", [ItemPedido(CAFE, 1)])
    servicio.cambiar_estado(pedido.id, EstadoPedido.EN_PREPARACION)
    servicio.cambiar_estado(pedido.id, EstadoPedido.LISTO)
    assert pedido.estado is EstadoPedido.LISTO
    with pytest.raises(ValueError):
        servicio.cambiar_estado(pedido.id, EstadoPedido.CREADO)


# 7. El observer se dispara solo al estar listo
def test_observer_notifica_al_estar_listo(servicio):
    notificador = NotificadorEnMemoria()
    servicio.suscribir(notificador)
    pedido = servicio.crear_pedido("Ana", [ItemPedido(CAFE, 1)])
    servicio.cambiar_estado(pedido.id, EstadoPedido.EN_PREPARACION)
    assert notificador.mensajes == []
    servicio.cambiar_estado(pedido.id, EstadoPedido.LISTO)
    assert len(notificador.mensajes) == 1
    assert "P0001" in notificador.mensajes[0]


# 8. El repositorio guarda y recupera un pedido
def test_repositorio_guarda_y_recupera():
    repo = PedidoRepositoryMemoria()
    pedido = Pedido(id="X1", cliente="Luis", items=[ItemPedido(CAFE, 1)])
    repo.guardar(pedido)
    assert repo.obtener("X1") is pedido
    assert repo.obtener("no-existe") is None


# 9. Liskov: toda promoción devuelve un descuento válido
@pytest.mark.parametrize(
    "promocion",
    [SinPromocion(), DescuentoPorcentual(Decimal("25")), DosPorUno("CAF")],
)
def test_liskov_descuento_entre_cero_y_subtotal(promocion):
    pedido = Pedido(id="L1", cliente="Eva", items=[ItemPedido(CAFE, 4), ItemPedido(SANDWICH, 1)])
    d = promocion.descuento(pedido)
    assert Decimal("0") <= d <= pedido.subtotal


# 10. Validaciones del dominio
def test_cantidad_invalida_y_porcentaje_invalido():
    with pytest.raises(ValueError):
        ItemPedido(CAFE, 0)
    with pytest.raises(ValueError):
        DescuentoPorcentual(Decimal("150"))
