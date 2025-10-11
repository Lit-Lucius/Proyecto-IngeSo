
# Create your models here.
from django.db import models
from django.conf import settings

class Reseña(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    comentario = models.TextField()
    estrellas = models.PositiveSmallIntegerField(default=5)
    imagen = models.ImageField(upload_to='reseñas/', blank=True, null=True)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.usuario.username} - {self.estrellas}⭐"
