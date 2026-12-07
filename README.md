# DeliveryApp

API REST para la gestión de productos y clientes de negocios gastronómicos, desarrollada con Python, FastAPI y PostgreSQL.

El proyecto busca construir una solución que permita administrar información fundamental de un negocio de delivery, con una arquitectura organizada, escalable y preparada para incorporar nuevas funcionalidades.

## Estado del proyecto

Actualmente se encuentran implementadas las operaciones CRUD de productos y clientes, con persistencia de datos en PostgreSQL.

## Tecnologías utilizadas

- **Python:** lenguaje principal de desarrollo.
- **FastAPI:** framework utilizado para construir la API REST.
- **PostgreSQL:** sistema gestor de base de datos relacional.
- **SQLAlchemy:** ORM para interactuar con la base de datos desde Python.
- **Pydantic:** validación y definición de los esquemas de datos.
- **Uvicorn:** servidor utilizado para ejecutar la aplicación.
- **Psycopg:** controlador que permite la conexión entre Python y PostgreSQL.
- **python-dotenv:** gestión de variables de entorno.

## Funcionalidades implementadas

### Gestión de productos

- Registrar nuevos productos.
- Consultar todos los productos registrados.
- Buscar un producto por su ID.
- Actualizar la información de un producto.
- Eliminar productos.

### Gestión de clientes

- Registrar nuevos clientes.
- Consultar todos los clientes registrados.
- Buscar un cliente por su ID.
- Actualizar la información de un cliente.
- Eliminar clientes.

## Instalación y ejecución

### Requisitos previos

- Tener Python instalado.
- Tener PostgreSQL instalado y en funcionamiento.
- Crear una base de datos llamada `delivery_db`.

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

Crear un archivo `.env` en la raíz del proyecto con las siguientes variables:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=delivery_db
DB_USER=tu_usuario
DB_PASSWORD=tu_contraseña
```

Reemplazar `tu_usuario` y `tu_contraseña` por las credenciales correspondientes de PostgreSQL.

### 7. Ejecutar la aplicación

```bash
uvicorn app.main:app --reload
```

La API estará disponible en:

http://127.0.0.1:8000

La documentación interactiva estará disponible en:

http://127.0.0.1:8000/docs