# Diagrama de clases

classDiagram
    class Producto {
        +codigo: str
        +nombre: str
        +precio: Decimal
    }
    class ItemPedido {
        +producto: Producto
        +cantidad: int
        +subtotal() Decimal
    }
    class Pedido {
        +id: str
        +cliente: str
        +items: list~ItemPedido~
        +estado: EstadoPedido
        +subtotal() Decimal
        +avanzar_a(nuevo)
    }
    class EstadoPedido {
        <<enumeration>>
        CREADO
        EN_PREPARACION
        LISTO
        RETIRADO
    }
    class Promocion {
        <<interface>>
        +descuento(pedido) Decimal
    }
    class SinPromocion
    class DescuentoPorcentual
    class DosPorUno
    class Notificador {
        <<interface>>
        +pedido_listo(pedido)
    }
    class NotificadorEnMemoria
    class NotificadorConsola
    class PedidoRepository {
        <<interface>>
        +guardar(pedido)
        +obtener(id) Pedido
    }
    class PedidoRepositoryMemoria
    class PedidoService {
        +crear_pedido(cliente, items) Pedido
        +calcular_total(pedido) Decimal
        +cambiar_estado(id, nuevo) Pedido
        +suscribir(notificador)
    }

    ItemPedido --> Producto
    Pedido "1" *-- "1..*" ItemPedido
    Pedido --> EstadoPedido
    Promocion <|.. SinPromocion
    Promocion <|.. DescuentoPorcentual
    Promocion <|.. DosPorUno
    Notificador <|.. NotificadorEnMemoria
    Notificador <|.. NotificadorConsola
    PedidoRepository <|.. PedidoRepositoryMemoria
    PedidoService --> Promocion : Strategy
    PedidoService --> Notificador : Observer
    PedidoService --> PedidoRepository : Repository

