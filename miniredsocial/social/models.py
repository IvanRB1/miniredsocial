# Copia SOLO estas 2 clases dentro del models.py que ya crearon juntos.
# No cambies campos: las migraciones ya estan hechas.

from django.contrib.auth.models import User
from django.db import models


class Perfil(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    biografia = models.TextField(blank=True)
    foto = models.ImageField(upload_to="perfiles/", blank=True)

    def __str__(self):
        return self.usuario.username


class Seguimiento(models.Model):
    seguidor = models.ForeignKey(
        User, related_name="siguiendo", on_delete=models.CASCADE
    )
    seguido = models.ForeignKey(
        User, related_name="seguidores", on_delete=models.CASCADE
    )
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.seguidor.username} sigue a {self.seguido.username}"
