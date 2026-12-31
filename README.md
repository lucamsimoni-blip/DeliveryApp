
# DeliveryApp

API REST para la gestión de pedidos y operaciones de negocios gastronómicos, desarrollada con **Python, FastAPI y PostgreSQL**.

El proyecto busca construir una solución backend para restaurantes y negocios de delivery, con una arquitectura organizada y preparada para evolucionar hacia una plataforma SaaS multi-restaurante.

## Estado del proyecto

Actualmente se encuentran implementados los módulos principales para la gestión de clientes, restaurantes, productos y pedidos, junto con el seguimiento de estados, historial de movimientos y gestión de solicitudes de cancelación.

El proyecto cuenta con una arquitectura por capas, pruebas automatizadas y migraciones de base de datos mediante Alembic.

## Tecnologías utilizadas

- **Python:** lenguaje principal de desarrollo.
- **FastAPI:** framework para construir la API REST.
- **PostgreSQL:** sistema gestor de base de datos relacional.
- **SQLAlchemy:** ORM para interactuar con la base de datos.
- **Alembic:** control de versiones y migraciones del esquema de base de datos.
- **Pydantic:** validación y definición de esquemas de datos.
- **Uvicorn:** servidor ASGI para ejecutar la aplicación.
- **Psycopg:** controlador de conexión entre Python y PostgreSQL.
- **python-dotenv:** gestión de variables de entorno.
- **Pytest:** ejecución de pruebas automatizadas.

## Funcionalidades implementadas

### Gestión de clientes

- Registrar clientes como identidades globales, con DNI opcional y único.
- Asociar clientes con múltiples restaurantes.
- Guardar dirección y preferencias de forma independiente para cada restaurante.
- Consultar y actualizar los datos de una asociación cliente-restaurante.
- Mantener la dirección de entrega como snapshot en cada pedido.

### Gestión de productos

- Registrar productos.
- Consultar productos.
- Buscar productos por ID.
- Actualizar información.
- Eliminar productos.
- Asociar productos a restaurantes.

### Gestión de pedidos

- Crear pedidos asociados a clientes y restaurantes.
- Incorporar productos mediante detalles de pedido.
- Registrar cantidades y precios de los productos al momento de realizar el pedido.
- Calcular el total del pedido desde el servidor.
- Consultar pedidos individuales.
- Listar pedidos de un restaurante.
- Filtrar pedidos por estado.

### Estados e historial de pedidos

- Gestionar el ciclo de vida de los pedidos.
- Validar transiciones permitidas entre estados.
- Diferenciar el flujo de entrega a domicilio y retiro en el local.
- Registrar automáticamente los cambios de estado.
- Consultar el historial de movimientos de cada pedido.
- Registrar eventos relacionados con las solicitudes de cancelación.

### Gestión de cancelaciones

- Implementar cancelación directa para pedidos pendientes.
- Permitir solicitar cancelaciones para pedidos confirmados, en preparación, listos o en camino.
- Permitir que el restaurante acepte o rechace solicitudes de cancelación.
- Registrar el motivo, la fecha y el responsable de las cancelaciones.
- Registrar los eventos de resolución en el historial del pedido.
- Validar que las solicitudes solo puedan resolverse en estados permitidos.

## Arquitectura y organización

El proyecto utiliza una arquitectura por capas para separar responsabilidades:

- **Models:** definición de entidades y relaciones de base de datos.
- **Schemas:** validación y estructuración de datos de entrada y salida.
- **Services:** lógica de negocio y operaciones sobre los datos.
- **API / Routers:** definición de endpoints y manejo de solicitudes HTTP.

## Migraciones de base de datos

El proyecto utiliza **Alembic** para gestionar los cambios en el esquema de PostgreSQL.

Para aplicar las migraciones pendientes:

```bash
alembic upgrade head
```

Para generar una nueva migración a partir de los cambios en los modelos:

```bash
alembic revision --autogenerate -m "descripcion del cambio"
```

Las migraciones deben revisarse antes de aplicarse, ya que la generación automática no garantiza que todas las operaciones sean correctas.

## Pruebas

El proyecto cuenta con pruebas automatizadas utilizando Pytest.

Se realizan pruebas sobre la lógica de negocio y los endpoints, incluyendo:

- Operaciones CRUD.
- Validaciones de datos.
- Gestión de pedidos.
- Transiciones de estado.
- Historial de movimientos.
- Reglas de cancelación.
- Aceptación y rechazo de solicitudes de cancelación.

La suite se ejecuta automáticamente mediante GitHub Actions en cada push a ramas de refactor y en pull requests hacia `main`.

Para ejecutar las pruebas:

```bash
python -m pytest -v
```

## Instalación y ejecución

### Requisitos previos

- Python instalado.
- PostgreSQL instalado y en funcionamiento.
- Una base de datos llamada `delivery_db`.

### 1. Clonar el repositorio

```bash
git clone https://github.com/lucamsimoni-blip/DeliveryApp.git
```

### 2. Ingresar al directorio

```bash
cd DeliveryApp
```

### 3. Crear un entorno virtual

```bash
python -m venv venv
```

### 4. Activar el entorno virtual

En Windows:

```bash
venv\Scripts\activate
```

### 5. Instalar las dependencias

```bash
pip install -r requirements.txt
```

### 6. Configurar las variables de entorno

Crear un archivo `.env` en la raíz del proyecto:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=delivery_db
DB_USER=tu_usuario
DB_PASSWORD=tu_contraseña
```

Reemplazar los valores de ejemplo por las credenciales correspondientes de PostgreSQL.

### 7. Aplicar las migraciones

```bash
alembic upgrade head
```

### 8. Ejecutar la aplicación

```bash
uvicorn app.main:app --reload
```

La API estará disponible en:

`http://127.0.0.1:8000`

La documentación interactiva estará disponible en:

`http://127.0.0.1:8000/docs`

## Próximas mejoras

- Implementar autenticación y autorización.
- Reforzar el aislamiento de datos entre restaurantes.
- Mejorar el manejo de errores y códigos de respuesta HTTP.
- Incorporar autenticación y autorización por restaurante antes de considerar seguro el aislamiento multi-tenant.
- Incorporar pruebas adicionales de integración.
- Desarrollar una interfaz de usuario.
- Preparar el despliegue de la aplicación.
