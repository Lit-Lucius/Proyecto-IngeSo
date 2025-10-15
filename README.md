## Cambios realizados en esta rama:

- Inserción de un dato de prueba a la base de datos.

- aplicacion/urls.py: Se añadió la url para acceder, por ejemplo, a http://127.0.0.1:8000/restaurantes/5 donde 5 seria la id, de esta forma se puede acceder a información de cada restaurante según su id.

- aplicacion/views.py: Se creó la funcion detalle_restaurante(request, restaurate_id) que retorna a la pagina detalle_restaurante.html la cual muestra la informacion del restaurante que haya sido clickeado en la pagina principal.

- base.html: Sirve de base para el resto de archivos html y su funcion es proporcionar el menu de navegacion en la parte superior.

- En la carpeta statics se almacenará lo estetico como imagenes o archivos css.

- En la carpeta statics/styles se almacenaran los archivos css. Se creó un primer archivo css con los primeros estilos para la barra de navegacion y colores del fondo y del texto principal.


