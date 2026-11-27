# social/models.py -> MODELOS COMPARTIDOS (los 3 integrantes)
# Persona 1: Perfil, Seguimiento
# Persona 2: Publicacion
# Persona 3: Comentario, MeGusta, Notificacion

from django.conf import settings
from django.db import models


class Perfil(models.Model):
    """Datos extra del usuario: foto y biografía."""

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="perfil",
    )
    biografia = models.TextField(blank=True)
    foto = models.ImageField(upload_to="perfiles/", blank=True, null=True)

    def __str__(self):
        return self.usuario.username


class Seguimiento(models.Model):
    """Relación de seguimiento entre usuarios."""

    seguidor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="siguiendo",
    )
    seguido = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="seguidores",
    )
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["seguidor", "seguido"], name="unico_seguimiento"
            )
        ]

    def __str__(self):
        return f"{self.seguidor.username} sigue a {self.seguido.username}"


class Publicacion(models.Model):
    """Publicación del feed (Persona 2)."""

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="publicaciones",
    )
    contenido = models.TextField(max_length=2000)
    imagen = models.ImageField(upload_to="publicaciones/", blank=True, null=True)
    fecha = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-fecha"]

    def __str__(self):
        return f"Publicación de {self.usuario.username}"


class Comentario(models.Model):
    """Comentario en una publicación (Persona 3)."""

    publicacion = models.ForeignKey(
        Publicacion, on_delete=models.CASCADE, related_name="comentarios"
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comentarios",
    )
    texto = models.TextField(max_length=1000)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["fecha"]

    def __str__(self):
        return f"Comentario de {self.usuario.username}"


class MeGusta(models.Model):
    """Like en una publicación (Persona 3)."""

    publicacion = models.ForeignKey(
        Publicacion, on_delete=models.CASCADE, related_name="me_gusta"
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="likes"
    )
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["publicacion", "usuario"], name="unico_like"
            )
        ]

    def __str__(self):
        return f"{self.usuario.username} le gusta la publicación {self.publicacion_id}"


class Notificacion(models.Model):
    """Aviso para el usuario (Persona 3)."""

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notificaciones",
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notificaciones_creadas",
        null=True,
        blank=True,
    )
    publicacion = models.ForeignKey(
        Publicacion, on_delete=models.CASCADE, null=True, blank=True
    )
    mensaje = models.CharField(max_length=255)
    leida = models.BooleanField(default=False)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha"]

    def __str__(self):
        return self.mensaje
