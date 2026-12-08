# ComidApp

Aplicación web en Django para buscar restaurantes según preferencias y publicar reseñas. Proyecto en equipo del curso CC4401 (Grupo 6).

## Mi aporte

Fue un trabajo en equipo; mi parte fue acotada:

- Ventana de filtros de búsqueda (plantilla, CSS y JavaScript).
- Ajustes para que la búsqueda se active al filtrar solo por etiquetas o tipo de cocina.
- Filtro de plantilla para las rutas de las fotos.
- Resolución de conflictos de integración y retiro de la base de datos del control de versiones.

## Descripción
Esta es una aplicación web desarrollada en Django que permite a los usuarios
descubrir y valorar restaurantes según sus necesidades específicas y preferencias.
Los restaurantes pueden ser filtrados mediante **tags**, tales como:

- Valoraciones
- Restricción alimenticia
- Accesibilidad
- Acceso a mascotas
- Calidad de atención al cliente, etc.

En cuanto al usuario, la aplicacion responde a dos historias de usuario; en primer lugar, a la capacidad del usuario registrado de subir, editar y eliminar sus propias valoraciones, fotos y comentarios (reseñas) acerca de algún restaurante que hayan visitado, con la finalidad de compartir sus apreciaciones; por otro lado, se le permite al usuario justamente aprovechar de la funcionalidad de los filtros para buscar cuál restaurante se acerca a sus preferencias o requisitos.

## Características
- Registro y autenticación de usuarios.
- Administración de perfil e información personal.
- Gestión de tags específicos para restaurantes.
- Acceso a búsqueda para variedad de restaurantes.
- Filtrado según necesidades y preferencias.
- Subida, edición y eliminación de reseñas.

## Estructura del proyecto

```bash
Proyecto-IngeSo/
|
├── aplicacion/                 # Carpeta de la aplicación principal
│   ├── migrations/             # Historial de cambios en la estructura de la base de datos
│   │
│   ├── static/                 # Archivos estáticos públicos
│   │   ├── js/                 # Scripts de JavaScript
│   │   └── styles/             # Hojas de estilo CSS
│   │
│   ├── templates/              # Plantillas HTML
│   │   └──_componentes         # Fragmentos HTML reutilizables
│   │
│   ├── templatetags/           # Carpeta para acciones que Django no trae por defecto
│   │   ├── __init__.py         # Indica que esta carpeta es un paquete de Python
│   │   └── pathquote.py        # Limpia ruta de archivo compleja para pasarla a URL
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
├── miespacio/                  # Carpeta para la configuración de la aplicación
│   ├── __init__.py             # Indica que esta carpeta es un paquete Python
│   ├── asgi.py                 # Configuración para servidores asíncronos
│   ├── settings.py             # CONFIGURACIÓN GLOBAL: Base de datos, Idioma, Apps instaladas, Rutas estáticas
│   ├── urls.py                 # Dirige el tráfico a 'aplicacion' o 'usuarios'
│   └── wsgi.py                 # Configuración para servidores web estándar 
│
├── tools/                      # Herramientas extra de utilidad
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
├── manage.py                   # Para ejecutar comandos en Django
├── README.md                   # Documentación general del proyecto
├── requirements.txt            # Lista de librerías necesarias
```

## Instalación

1. Clonar el repositorio:
```bash
git clone https://github.com/Lit-Lucius/Proyecto-IngeSo.git
cd Proyecto-IngeSo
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
# Si no se incluyen los archivos de migración,
# ejecutar primero: python manage.py makemigrations
python manage.py migrate
```

5. Cargar datos iniciales (la base de datos no viene en el repositorio):
```bash
# Ejecutar desde la raíz del repositorio
# 1. Cargar estructura y datos (Restaurantes, Platos, Tags)
python data/load_fixture.py

# 2. Asociar imágenes a los restaurantes
python cargar_fotos.py
```

6. Crear superusuario(opcional)
```bash
python manage.py createsuperuser
```

7. Iniciar servidor
```bash
python manage.py runserver
```

## Uso

Una vez que el servidor esté corriendo (python manage.py runserver), puedes acceder a la aplicación desde tu navegador en: http://127.0.0.1:8000/.

1. **Panel de Administración (Backend)**:
    Para gestionar la base de datos (agregar restaurantes, crear etiquetas, moderar fotos), utiliza el panel de Django. 
    1. Ve a: http://127.0.0.1:8000/admin/
    2. Inicia sesión con el superusuario que creaste en la instalación.
    3. Desde aquí puedes:
        - Restaurantes: Crear locales, asignarles ubicación (lat/lon) y tipos de cocina.
        - Platos: Agregar el menú de cada restaurante con sus precios.
        - Etiquetas (Tags): Gestionar etiquetas como "Vegano", "Pet Friendly", etc.
        - Fotos: Subir fotos oficiales para la galería. Nota: Las fotos también se pueden cargar masivamente usando el script cargar_fotos.py.

2. **Navegación y Búsqueda**:
    Cualquier usuario (registrado o no) puede navegar por el sitio.
- Home: Muestra un listado de restaurantes destacados con su foto de portada.
- Buscador: En la barra de navegación puedes buscar por:
    - Nombre del restaurante o plato.
    - Filtros avanzados: Rango de precio, Calificación mínima y Etiquetas específicas.

3. **Dejar una Reseña (Usuarios Registrados)**:
    La funcionalidad principal de interacción requiere una cuenta de usuario.
    1. Registro/Login: Crea una cuenta o inicia sesión.
    2. Detalle del Restaurante: Entra a la ficha de un restaurante. Verás la galería de fotos, información, menú y la sección de reseñas.
    3. Añadir Reseña:
        - Haz clic en el botón "+ Añadir Reseña" (solo visible si estás logueado).
        - Se abrirá una ventana modal.
        - Ingresa tu calificación (1-7), un comentario, selecciona etiquetas (ej: "Rápido", "Sabroso") y opcionalmente sube una foto de tu experiencia.
        - Al guardar, el promedio del restaurante se actualizará automáticamente.

4. **Gestión de Reseñas**:
    Los usuarios pueden gestionar su propio contenido.
    - Ve a la sección "Mis Reseñas" (en el menú de usuario).
    - Verás un listado de todas tus opiniones.
    - **Editar**: Abre el formulario para modificar texto, nota o foto.
    - **Eliminar**: Abre un modal de confirmación para borrar la reseña permanentemente.

## Tecnologías

- Python 3.10 o superior
- Django 5.2
- SQLite (por defecto)
- HTML, CSS, JS

## Autores

Grupo 6 - CC4401-1:

- Benjamín Alcaíno
- Juan Balboa
- Amanda Chiong
- Maira Rojas
- Luciano Tapia
- Emiliano Vásquez
