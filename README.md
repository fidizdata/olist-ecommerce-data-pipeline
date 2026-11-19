# Olist → PostgreSQL

Carga los datos públicos de e-commerce y marketing de Olist en PostgreSQL local. El pipeline prepara los 11 CSV originales, conserva sus relaciones y permite consultar las tablas desde cualquier cliente SQL compatible.

**Python 3.12+ · uv · Docker Compose · PostgreSQL 17 · pandas · psycopg**

## Arquitectura

| Carpeta o archivo | Contenido |
|---|---|
| `src/olist_etl/` | Validación, limpieza e ingesta de CSV con funciones de Python. |
| `sql/schema.sql` | Tablas, tipos y claves del esquema PostgreSQL `raw`. |
| `data/raw/` | Los 11 CSV originales. Esta carpeta está excluida de Git. |
| `docs/images/` | Diagramas de los modelos de e-commerce y marketing. |
| `docker-compose.yml` | PostgreSQL 17, puerto local 5432, zona horaria UTC y volumen persistente. |
| `.env.example` | Plantilla para las credenciales locales de PostgreSQL. |
| `pyproject.toml` y `uv.lock` | Dependencias y versiones reproducibles con `uv`. |

El proceso valida archivos y encabezados, convierte vacíos en valores nulos, convierte fechas y tipos numéricos, y usa PostgreSQL `COPY` para ingerir los datos por bloques. Elimina registros exactos duplicados y concilia las filas cargadas. Cada carga se ejecuta en una transacción, así que un error revierte la recarga completa.

## Puesta en marcha

### 1. Prepara el entorno y los archivos

Clona el repositorio e instala Git, [uv](https://docs.astral.sh/uv/) y Docker con Compose.

Copia `.env.example` como `.env` y establece una contraseña para `POSTGRES_PASSWORD`. Puedes dejar `POSTGRES_DB=olist` y `POSTGRES_USER=olist`, o personalizar esos valores.

En PowerShell:

```powershell
Copy-Item .env.example .env
```

En macOS o Linux:

```sh
cp .env.example .env
```

Descarga y extrae los datasets de [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) y [Marketing Funnel by Olist](https://www.kaggle.com/datasets/olistbr/marketing-funnel-olist). Coloca los archivos en `data/raw/` con los nombres de [su inventario](data/raw/README.md).

### 2. Levanta PostgreSQL

Desde la raíz del repositorio, inicia la base de datos:

```sh
docker compose up -d --wait
```

Compose espera a que la comprobación de salud confirme que PostgreSQL está listo. El servicio escucha en `localhost:5432`.

### 3. Instala las dependencias

Instala el entorno del proyecto con las versiones fijadas en el archivo de bloqueo:

```sh
uv sync --locked
```

### 4. Ejecuta la migración

Inicia el pipeline desde la raíz del repositorio:

```sh
uv run --locked python -m olist_etl
```

Este comando valida los 11 CSV, crea el esquema `raw`, normaliza los valores vacíos y las fechas, y carga los registros mediante `COPY`. Al final muestra un resumen con los conteos CSV, los duplicados retirados y las filas verificadas en PostgreSQL.

## Modelo de datos

### E-commerce

![Diagrama entidad-relación del conjunto de datos Brazilian E-Commerce de Olist](docs/images/olist_ecommerce_schema.png)

### Marketing Funnel

![Diagrama entidad-relación del embudo de marketing de Olist](docs/images/olist_marketing_funnel_schema.png)

### Relaciones y claves

- `orders.customer_id` referencia `customers.customer_id`. `customer_unique_id` identifica clientes que pueden aparecer en varios registros.
- `order_items` usa la clave compuesta `(order_id, order_item_id)` y se relaciona con pedidos, productos y vendedores.
- `order_payments` usa `(order_id, payment_sequential)`. Las reseñas conservan su clave compuesta `(order_id, review_id)`.
- `closed_deals.mql_id` referencia `marketing_qualified_leads.mql_id`. El conjunto de vendedores de marketing incluye identificadores que no aparecen en el catálogo e-commerce. Para enriquecer cierres con vendedores, usa `LEFT JOIN`.
- Un prefijo postal de `geolocation` puede tener muchas observaciones. Los prefijos se guardan como texto para conservar ceros iniciales. Agrupa la geolocalización por prefijo antes de unirla con clientes o vendedores.
- Algunas categorías de productos no tienen traducción y otros productos no tienen categoría. Conserva esas filas usando `LEFT JOIN` entre `products` y `product_category_name_translation`.

Consulta las definiciones completas en [sql/schema.sql](sql/schema.sql).

## Conexión con un cliente SQL

Usa estos parámetros desde DBeaver, pgAdmin, DataGrip, psql, dbt u otro cliente PostgreSQL estándar. La contraseña es la configurada en el archivo `.env`.

| Parámetro | Valor |
|---|---|
| Host | `localhost` |
| Puerto | `5432` |
| Base de datos | `POSTGRES_DB` en `.env`, por defecto `olist` |
| Usuario | `POSTGRES_USER` en `.env`, por defecto `olist` |
| Contraseña | `POSTGRES_PASSWORD` en `.env` |
| Esquema de datos | `raw` |

Para comprobar la conexión, ejecuta esta consulta:

```sql
SELECT count(*) FROM raw.orders;
```

Con los CSV originales, devuelve 99.441 filas. El contenedor usa UTC como zona horaria predeterminada y también reconoce el alias JDBC `America/Buenos_Aires`.

## Detener y volver a iniciar PostgreSQL

Detén el servicio sin borrar el volumen de datos:

```sh
docker compose stop
```

Vuelve a iniciarlo cuando lo necesites:

```sh
docker compose up -d --wait
```

Los datos permanecen guardados en el volumen Docker `postgres_data`. Para borrarlos permanentemente se puede ejecutar `docker compose down -v`.
