# AGENTS.md - Migración Olist (E-Commerce + Marketing Funnel) a PostgreSQL

## Objetivo del Proyecto
Construir un pipeline reproducible para ingestar los archivos CSV de dos datasets de Kaggle: "Brazilian E-Commerce Public Dataset by Olist" (9 tablas) y "Marketing Funnel by Olist" (2 tablas) en una base de datos PostgreSQL local. El proyecto debe ser fácil de clonar y ejecutar por cualquier usuario desde GitHub.

## Stack Tecnológico y Herramientas
- **Gestor de paquetes y entorno Python:** `uv` (usar siempre `uv init`, `uv add`, `uv run`). No usar `pip` ni `requirements.txt` sueltos; mantener `pyproject.toml` y `uv.lock`.
- **Infraestructura.** Usar Docker y Docker Compose para levantar PostgreSQL. Configurar `docker-compose.yml` con un **volumen persistente** y publicar el **puerto `5432`** en `localhost` para permitir conexiones desde cualquier cliente PostgreSQL.
- **Librerías Python:** `pandas` (o `polars`), `sqlalchemy`, `psycopg[binary]` (o `psycopg2-binary`), `python-dotenv`.

## Estilo de Código Python (Regla Estricta)
- **Programación funcional / procedural:** Escribe todo el código utilizando funciones convencionales (`def ...`) pequeñas, puras y bien documentadas.
- **Cero clases innecesarias:** Evita estrictamente el uso de programación orientada a objetos (`class ...`), patrones complejos o abstracciones innecesarias, a menos que una librería externa lo exija obligatoriamente.
- Usa *type hints* básicos en las firmas de las funciones (ej. `def load_csv(file_path: Path) -> pd.DataFrame:`).

## Estructura de Directorios Esperada
- `data/raw/`: Carpeta donde el usuario colocará los 11 CSV originales de Olist (ignorada en `.gitignore`, incluir un `README.md` listando los nombres exactos de los 11 archivos requeridos).
- `docs/images/`: Diagramas entidad-relación originales de Olist como referencia visual.
- `src/`: Scripts de Python modulares basados en funciones para creación de esquema, limpieza e ingesta.
- `sql/`: Scripts DDL (`schema.sql`) con definición explícita de tablas, tipos de datos, Primary Keys (PK) y Foreign Keys (FK).
- `docker-compose.yml`: Servicio de PostgreSQL configurado con variables de entorno, puerto `5432` y volumen persistente.
- `.env.example`: Plantilla de variables de entorno (nunca subir `.env` real).

## Reglas de Base de Datos y Modelado
- **Esquema:** Cargar las 11 tablas originales dentro de un esquema dedicado llamado `raw` (ej. `raw.orders`, `raw.marketing_qualified_leads`) para facilitar una futura integración con **dbt**.
- **Convenciones:** Nombres de tablas y columnas en `snake_case` y minúsculas.
- **Integridad Referencial y Orden de Carga:** Definir explícitamente PKs y FKs respetando el orden jerárquico:
  1. Tablas independientes / catálogo (`customers`, `sellers`, `products`, `product_category_name_translation`, `geolocation`, `marketing_qualified_leads`).
  2. Tablas dependientes de primer nivel (`orders`, `closed_deals`).
  3. Tablas dependientes de segundo nivel (`order_items`, `order_payments`, `order_reviews`).
- **Excepciones conocidas de los datos de Olist:**
  - `geolocation`: Tiene códigos postales (`geolocation_zip_code_prefix`) duplicados. No definir como PK única ni forzar FK desde `customers`/`sellers`.
  - `closed_deals`: Se relaciona con `marketing_qualified_leads` vía `mql_id`. Verificar antes de imponer una FK estricta hacia `sellers.seller_id`, ya que puede haber vendedores cerrados que aún no registran ventas en el dataset de e-commerce.
  - `products`: Puede contener categorías que no existan en `product_category_name_translation` o valores nulos.
- **Idempotencia:** Los scripts deben poder ejecutarse múltiples veces sin duplicar datos ni fallar (ej. recreando o truncando tablas en `raw` antes de cargar).
- **Referencia visual:** Consulta los diagramas ER en `docs/images/` para validar las claves de unión entre tablas, contrastándolas siempre contra los datos reales de los CSV.

- **Estrategia de Carga (Rendimiento):** Para tablas grandes (especialmente `geolocation` con ~1M de filas y `order_items`), evitar `INSERT` fila por fila. Utilizar el comando nativo `COPY` de PostgreSQL desde un buffer en memoria (`io.StringIO`) con `psycopg` o inserción por lotes (`chunksize=5000` con `method="multi"`).
- **Limpieza previa a la carga:** Estandarizar cadenas vacías como `NULL` reales, parsear columnas de fechas (`timestamp`) antes de insertar y deduplicar filas exactas si existen en los CSV.


## Optimización y Manejo de Archivos Grandes
- **Nunca leer CSV completos como texto:** Los archivos en `data/raw/` tienen cientos de miles de filas. Para inspeccionar estructuras, tipos de datos, nulos o duplicados, ejecuta siempre comandos cortos en Python (ej. `head -n 5` o un one-liner con `pandas`/`csv`) en lugar de abrir o volcar los archivos enteros en consola.

## Estándares de Seguridad y Documentación
- Nunca hardcodear credenciales; leer todo desde `.env` con valores por defecto seguros para desarrollo local.
- Validar al inicio del script que los 11 CSV existan en `data/raw/`, mostrando un mensaje claro si falta alguno.
- Documentar en el `README.md` los pasos exactos para levantar el proyecto desde cero (`docker compose up -d`, `uv sync`, `uv run ...`) y los parámetros de conexión para cualquier cliente PostgreSQL, como DBeaver, pgAdmin, DataGrip, psql o dbt. Usar `localhost`, el puerto `5432` y los valores de `POSTGRES_DB`, `POSTGRES_USER` y `POSTGRES_PASSWORD` de `.env`.

## Verificación Obligatoria
- Al finalizar la carga, ejecutar una función de validación que compare el conteo de filas de cada uno de los 11 CSV contra las filas insertadas en PostgreSQL e imprima una tabla resumen en consola.

## Control de Versiones y Commits (Git)
- **Formato:** Seguir el estándar **Conventional Commits** (`<type>(<optional scope>): <short description>`).
- **Tipos permitidos:**
  - `feat`: Nueva funcionalidad (ej. `feat(etl): add closed_deals table ingestion`).
  - `fix`: Corrección de errores (ej. `fix(schema): fix timestamp parsing in orders table`).
  - `docs`: Cambios en documentación (`README.md`, `AGENTS.md`).
  - `refactor`: Refactorización de código sin cambiar comportamiento.
  - `chore`: Configuración de herramientas, Docker, `uv`, `.gitignore`.
- **Reglas de commits:**
  - Escribir todos los mensajes de commit estrictamente en **inglés**, en modo imperativo, en minúsculas y sin punto final (máximo 72 caracteres en la primera línea).
  - Mantener los commits atómicos: un cambio lógico por commit.
  - **Prohibido hacer `git push` automático:** El agente puede preparar (`git add`) y crear commits (`git commit`) solo cuando el usuario lo solicite explícitamente, y nunca debe subir cambios al repositorio remoto por su cuenta.

