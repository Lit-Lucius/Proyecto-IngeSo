# ComidApp

## Descripción
Esta es una aplicación web desarrollada en Django que permite a los usuarios
descubrir y valorar restaurantes según sus necesidades específicas y preferencias.
Los restaurantes pueden ser filtrados mediante **tags**, tales como:

- Valoraciones
- Restricción alimenticia
- Accesibilidad
- Acceso a mascotas
- Calidad de atención al cliente, etc.

En cuanto al usuario, la aplicacion responde a dos historias de usuario; en primer lugar, a la capacidad del usuario registrado de subir, editar y eliminar sus propias valoraciones, fotos y comentarios (resñas) acerca de algún restaurante que hayan visitado, con la finalidad de compartir sus apreciaciones; por otro lado, se le permite al usuario justamente aprovechar de la funcionalidad de los filtros para buscar cuál restaurante se acerca a sus preferencias o requisitos.

## Características
- Registro y autenticación de usuarios.
- Administración de perfil e información personal.
- Gestión de tags específicos para restaurantes.
- Acceso a búsqueda para variedad de restaurantes.
- Filtrado según necesidades y preferencias.
- Subida, edición y eliminación de reseñas.

## Estructura del proyecto

```bash
DCC-CC4401/2025-2-CC4401-grupo-6/
|
├── aplicacion/                 # Carpeta de la aplicación principal
│   ├── migrations/             # Historial de cambios en la estructura de la base de datos
│   ├── static/                 # Archivos estáticos públicos
│   │   ├── js/                 # Scripts de JavaScript
│   │   └── styles/             # Hojas de estilo CSS
│   ├── templates/              # Plantillas HTML
│   │   └──_componentes         # Fragmentos HTML reutilizables
│   │
│   ├── __init__.py             # Indica que esta carpeta es un paquete de Python
│   ├── admin.py                # Configuración del panel de administración
│   ├── apps.py                 # Configuración de la aplicación y metadatos
│   ├── forms.py                # Definición de formularios y validación de datos
│   ├── models.py               # Estructura de la base de datos (Tablas y campos)
│   ├── tests.py                # Pruebas automatizadas
│   ├── urls.py                 # Rutas URL locales de esta aplicación
│   └── views.py                # Lógica que procesa las peticiones y devuelve respuesta
│       
├── data/                       # Carpeta para datos
│   ├── fixtures/               # Archivos CSV con datos iniciales
│   ├── perfiles/               # Carpeta de destino para fotos de perfil de usuarios
│   ├── photos/                 # Carpeta fuente con las imágenes de restaurantes
│   ├── review_photos/          # Carpeta de destino para fotos subidas en las reseñas
│   ├── build_photos_csv.py     # Script para generar catálogo de imágenes (carga masiva de imágenes)
│   ├── load_fixture.py         # Script para poblar base de datos
│   └── README.md               # Consideraciones para ejecutar scripts
│
├── mi_espacio/                 
│   ├── __init__.py             # Indica que esta carpeta es un paquete Python
│   ├── asgi.py                 # Configuración para servidores asíncronos
│   ├── settings.py             # CONFIGURACIÓN GLOBAL: Base de datos, Idioma, Apps instaladas, Rutas estáticas
│   ├── urls.py                 # Dirige el tráfico a 'aplicacion' o 'usuarios'
│   └── wsgi.py                 # Configuración para servidores web estándar 
│
├── tools/
│   └── check_home.py           # Script de diagnóstico para verificar el estado de la página de inicio
│
├── usuarios/                   # Aplicación dedicada a gestión de cuentas
│   ├── migrations/             # Historial de cambios en la tabla de Usuarios
│   ├── templates/              # Archivos HTML específicos
│   ├── __init__.py             # Convierte la carpeta en paquete Python
│   ├── admin.py                # Configuración para ver/editar Usuarios en el panel de admin
│   ├── apps.py                 # Metadatos de la app
│   ├── forms.py                # Formularios de Registro y Login
│   ├── models.py               # Definición de la tabla Usuario
│   ├── tests.py                # Pruebas automatizadas para el sistema de login
│   ├── urls.py                 # Rutas internas: /login, /logout, /perfil, etc.
│   └── views.py                # Lógica: procesar el login, cerrar sesión, crear usuario
│
├── .gitignore                  # Lista de archivos que Git debe ignorar
├── cargar_fotos.py             # Script auxiliar para reparar/asociar fotos a restaurantes existentes
├── db.sqlite3                  # Base de datos local
├── manage.py                   # Para ejecutar comandos en Django
├── README.md                   # Documentación general del proyecto
├── requirements.txt            # Lista de librerías necesarias
└── server-log.txt              # Archivo de texto donde se guardan los errores o actividades del servidor
```

## Instalación

1. Clonar el repositorio:
```bash
git clone https://github.com/DCC-CC4401/2025-2-CC4401-grupo-6.git
cd DCC-CC4401/2025-2-CC4401-grupo-6/
```
2. Crear y activar un entorno virtual:
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```
3. Instalar dependencias
```bash
pip install -r requirements.txt
```
4. Ejecutar migraciones
```bash
python manage.py migrate
```
5. Crear superusuario(opcional)
```bash
python manage.py createsuperuser
```
6. Iniciar servidor
```bash
python manage.py runserver
```
## Uso
- Acceder al panel de administración en `http://localhost:8000/admin` para añadir 
restaurantes y tags.
- Los usuarios pueden registrarse, filtrar restaurantes por tags, dejar valoraciones
y subir fotos.

## Tecnologías
- Python 3.x
- Django 4.x
- SQLite (por defecto)
- HTML, CSS, JS
