# Bar universitario: módulo de pedidos

Módulo central para que los estudiantes hagan pedidos desde el celular y los retiren sin incovenientes: **crear pedido**, **calcular el total con promociones** y **notificar cuando esté listo**.

## Cómo ejecutarlo

```bash
pip install -r requirements-dev.txt # INSTALACION DE DEPENDENCIAS
pytest -q                       # EJECUTAR PRUEBAS UNITARIAS
PYTHONPATH=src python src/demo.py # PROBAR LA DEMO
```

## Estructura

```
src/bar/modelos.py          Producto, ItemPedido, EstadoPedido, Pedido
src/bar/promociones.py      Strategy: SinPromocion, DescuentoPorcentual, DosPorUno
src/bar/notificaciones.py   Observer: Notificador, NotificadorEnMemoria, NotificadorConsola
src/bar/repositorio.py      Repository: PedidoRepository, PedidoRepositoryMemoria
src/bar/servicio.py         PedidoService (orquesta los casos de uso)
tests/test_pedidos.py       12 pruebas unitarias
docs/diagrama_clases.md     Diagrama de clases (Mermaid)
.github/workflows/ci.yml    Pipeline de CI
```

## Patrones de diseño

| Patrón | Dónde | Problema que resuelve | Costo (trade-off) |
|---|---|---|---|
| Strategy | `Promocion` y sus variantes | Cambiar la regla de descuento sin tocar el servicio | Más clases para reglas simples |
| Observer | `Notificador` + `PedidoService.suscribir` | Avisar al estudiante sin acoplar el servicio al canal (push, correo) | Las notificaciones son síncronas; un observador lento retrasa el cambio de estado |
| Repository | `PedidoRepository` | Aislar el almacenamiento; hoy memoria, mañana base de datos | Una capa extra de indirección |

## Principios SOLID

| Principio | Evidencia |
|---|---|
| SRP | `Pedido` solo guarda datos y reglas de estado; `PedidoService` coordina; las promociones calculan; los notificadores avisan |
| Open/Closed | Agregar una promoción = clase nueva; `PedidoService` no cambia |
| Liskov | `test_liskov_descuento_entre_cero_y_subtotal`: toda `Promocion` cumple el mismo contrato |
| ISP | `Notificador` y `PedidoRepository` son interfaces pequeñas |
| DIP | `PedidoService` recibe repositorio y promoción por el constructor y depende de abstracciones |

## Pipeline de CI (seudocódigo)

```
EN cada push o pull request a main:
  1. descargar el código
  2. instalar Python 3.11
  3. instalar dependencias (pip install -r requirements-dev.txt)
  4. ejecutar las pruebas (pytest)
  5. si alguna falla, el push queda en color rojo
```
