from django.contrib import admin

from .models import (
    Comentario,
    MeGusta,
    Notificacion,
    Perfil,
    Publicacion,
    Seguimiento,
)

admin.site.register(Perfil)
admin.site.register(Seguimiento)
admin.site.register(Publicacion)
admin.site.register(Comentario)
admin.site.register(MeGusta)
admin.site.register(Notificacion)
