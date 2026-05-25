# 🍔 Backend - Sistema de Gestión de Pedidos

API RESTful desarrollada con **FastAPI** y **MySQL** para la gestión completa de un sistema de comercio electrónico/delivery. Este proyecto implementa una arquitectura robusta con separación de responsabilidades, seguridad avanzada y patrones de diseño empresariales.

## 👥 Integrantes del Equipo

- Sofia Raia
- Carlos Muñoz
- Agustín Marín
- Octavio Rolon

## 🚀 Tecnologías Utilizadas

- **Framework:** FastAPI
- **ORM:** SQLModel
- **Base de Datos:** MySQL
- **Seguridad:** JWT (JSON Web Tokens) en cookies HttpOnly y bcrypt (Cost Factor ≥ 12)
- **Validación:** Pydantic
- **Servidor:** Uvicorn

## 🏗️ Arquitectura y Patrones de Diseño

El proyecto está estructurado para ser escalable y cumplir con reglas de negocio estrictas, aplicando los siguientes conceptos:

- **Service Layer:** Toda la lógica de negocio se encuentra en servicios stateless aislados de los enrutadores.
- **Repository Pattern:** Implementación de un `BaseRepository[T]` genérico para estandarizar el acceso a la base de datos.
- **Unit of Work:** Gestión de transacciones atómicas para asegurar la consistencia al momento de registrar ventas.
- **Snapshot Pattern:** Los precios y nombres de los productos se copian y mantienen inmutables en el Detalle del Pedido.
- **Audit Trail (Append-Only):** El historial de estados de los pedidos se registra mediante una tabla de solo inserción (`INSERT`), prohibiendo los `UPDATE` y `DELETE`.
- **Soft Delete:** Eliminación lógica de registros (mediante `deleted_at`) en todas las entidades principales.
- **Modelado de Datos Optimizado:** Uso estratégico de relaciones. Por ejemplo, se utiliza una relación unidireccional estricta donde el Usuario posee una lista de pedidos, pero el Pedido no contiene conocimiento directo del Usuario.

## ⚙️ Instalación y Ejecución Local

### 1. Clonar el repositorio

```bash
git clone <URL_DEL_REPOSITORIO>
cd <NOMBRE_DE_LA_CARPETA>
```

### 2. Crear y activar un entorno virtual

```bash
python -m venv venv

# En Windows:
venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar Variables de Entorno

Crear un archivo `.env` en la raíz del proyecto y configurar la conexión a MySQL y el secreto JWT:

```env
DATABASE_URL=mysql+pymysql://usuario:contraseña@localhost:3306/nombre_base_datos
SECRET_KEY=tu_clave_secreta_super_segura
```

### 5. Inicializar la Base de Datos (Seed)

Asegurarse de ejecutar el script de seed correspondiente para popular la base de datos con:

- Roles obligatorios
- Estados de pedido
- Formas de pago
- Usuario administrador por defecto

### 6. Levantar el servidor de desarrollo

```bash
uvicorn app.main:app --reload
```

## 📚 Documentación de la API

Una vez que el servidor esté en ejecución, la documentación interactiva generada automáticamente estará disponible en:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## 🎥 Video de Presentación Grupal

En el siguiente enlace se puede visualizar la presentación grupal del proyecto:

- [Ver presentación grupal](https://drive.google.com/file/d/1-_afy8FrryFXcRcSOoZT4KknUJ5LWsgj/view?usp=sharing)
