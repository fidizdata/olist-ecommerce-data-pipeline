# Business Rules — Data Warehouse (`raw` -> modelo analítico)

## 1. Estados de órdenes (`raw.orders.order_status`)
- **Pedidos efectivos / entregados:** `delivered` (`96,478` órdenes). Base principal para métricas de ventas y pedidos completados.
- **Pedidos en curso / no finalizados:** `shipped` (`1,107`), `invoiced` (`314`), `processing` (`301`), `created` (`5`), `approved` (`2`). Tratar por separado de las entregas confirmadas según el caso de uso.
- **Pedidos no efectivos / excluidos de venta confirmada:** `canceled` (`625`), `unavailable` (`609`).

## 2. Granularidad y prevención de multiplicación en `JOIN`
- `raw.orders` y `raw.order_payments` operan a nivel de `order_id` (una orden puede tener múltiples registros de pago), mientras que `raw.order_items` opera a nivel de línea de ítem (`order_id`, `order_item_id`).
- **Regla:** nunca unir directamente tablas de distinta granularidad sumando métricas sin pre-agregar previamente por clave (`order_id`), para evitar inflar montos o conteos por producto cartesiano.

## 3. Cobertura de pagos y conciliación (`raw.order_payments` vs. `raw.order_items`)
- Existe **1 orden `delivered` sin registro de pago**, cuyos productos suman **`R$ 134.97`** (`96,477` órdenes con pago de `96,478` totales). Ese monto explica exactamente la diferencia observada al usar `INNER JOIN` frente al total de ítems.
- Se observan montos pagados en estados como `canceled` (`R$ 143,255.60`), `unavailable` (`R$ 126,479.51`) y `created` (`R$ 688.10`), sin correspondencia directa 1:1 con el monto de ítems de esos estados.
- **Regla:** utilizar `LEFT JOIN` al incorporar pagos cuando se busque conservar todas las órdenes del alcance (incluyendo la orden `delivered` sin pago), filtrar siempre por `order_status` según la métrica y no equiparar `payment_value` con `price + freight_value` en órdenes `canceled`, `unavailable` o `created`.

## 4. Categorías de producto y traducción (`raw.products`)
- En el cruce con la tabla de traducción de categorías:
  - `translated`: `32,328` productos (`111,023` ítems; `R$ 13,406,593.94`).
  - `missing_category_name`: `610` productos (`1,603` ítems; `R$ 179,535.28`).
  - `missing_translation`: `13` productos (`24` ítems; `R$ 5,514.48`).
- **Regla:** enriquecer categorías mediante `LEFT JOIN` y asignar rótulos explícitos a los casos sin categoría o sin traducción para conservar los `1,627` ítems (`R$ 185,049.76`) y mantener la consistencia de totales entre reportes.