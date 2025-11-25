from django.db import models
from django.contrib.auth.models import AbstractUser
from PIL import Image

class Usuario(AbstractUser):
    """
    Modelo personalizado de usuario que extiende AbstractUser.

    Campos adicionales:
    - foto_perfil: imagen opcional subida por el usuario.
    - favoritos: relación ManyToMany con Restaurant, para guardar
      restaurantes marcados como favoritos por el usuario.

    Este modelo permite ampliar el comportamiento base del sistema
    de usuarios de Django y personalizar su información asociada.
    """
    
    # Foto de perfil del usuario (opcional)
    foto_perfil = models.ImageField(
        upload_to='perfiles/',
        blank=True,
        null=True
    )

    # Relación ManyToMany con restaurantes
    favoritos = models.ManyToManyField(
        'aplicacion.Restaurant',
        blank=True,
        related_name='usuarios_favoritos'
    )

    def save(self, *args, **kwargs):
        """
        Guarda el usuario y procesa la imagen de perfil si existe.

        - Llama primero al método save original.
        - Si se subió una imagen, la abre y la redimensiona.
        - La imagen se limita a un tamaño máximo de 300x300 px,
          manteniendo la proporción original gracias a `thumbnail`.

        Esto evita imágenes muy grandes y mejora el rendimiento
        de carga en la aplicación.
        """
        # Guardado original del modelo
        super().save(*args, **kwargs)

        # Procesamiento de la foto de perfil
        if self.foto_perfil:
            path = self.foto_perfil.path
            img = Image.open(path)

            # Tamaño máximo permitido
            max_size = (300, 300)

            # Redimensiona manteniendo proporción
            img.thumbnail(max_size)

            # Guarda la imagen optimizada encima de la original
            img.save(path)
