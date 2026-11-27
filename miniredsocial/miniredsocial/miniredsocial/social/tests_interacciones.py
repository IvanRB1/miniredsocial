# social/tests_interacciones.py -> PERSONA 3
# Ejecutar: python manage.py test social.tests_interacciones

import json

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Comentario, MeGusta, Notificacion, Perfil, Publicacion


class InteraccionesTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user(username="ana", password="Clave12345!")
        self.beto = User.objects.create_user(username="beto", password="Clave12345!")
        Perfil.objects.create(usuario=self.ana)
        Perfil.objects.create(usuario=self.beto)
        self.publicacion = Publicacion.objects.create(
            usuario=self.ana, contenido="Publicación de Ana"
        )

    # --- Comentarios ---
    def test_crear_comentario_requiere_login(self):
        respuesta = self.client.post(
            reverse("crear_comentario", args=[self.publicacion.pk]),
            {"texto": "Hola"},
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("login"), respuesta.url)

    def test_crear_comentario_guarda_texto_y_notifica(self):
        self.client.login(username="beto", password="Clave12345!")
        respuesta = self.client.post(
            reverse("crear_comentario", args=[self.publicacion.pk]),
            {"texto": "Bonita publicación"},
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(
            Comentario.objects.filter(
                publicacion=self.publicacion,
                usuario=self.beto,
                texto="Bonita publicación",
            ).exists()
        )
        self.assertTrue(
            Notificacion.objects.filter(
                usuario=self.ana, actor=self.beto, publicacion=self.publicacion
            ).exists()
        )

    def test_comentario_vacio_no_se_guarda(self):
        self.client.login(username="beto", password="Clave12345!")
        self.client.post(
            reverse("crear_comentario", args=[self.publicacion.pk]), {"texto": "   "}
        )
        self.assertFalse(Comentario.objects.exists())

    def test_eliminar_comentario_solo_autor(self):
        comentario = Comentario.objects.create(
            publicacion=self.publicacion, usuario=self.beto, texto="Mío"
        )
        self.client.login(username="ana", password="Clave12345!")
        respuesta = self.client.post(
            reverse("eliminar_comentario", args=[comentario.pk])
        )
        self.assertEqual(respuesta.status_code, 404)

    # --- Likes ---
    def test_dar_like_devuelve_json_y_total(self):
        self.client.login(username="beto", password="Clave12345!")
        respuesta = self.client.post(reverse("dar_like", args=[self.publicacion.pk]))
        self.assertEqual(respuesta.status_code, 200)
        datos = json.loads(respuesta.content)
        self.assertTrue(datos["ok"])
        self.assertTrue(datos["like"])
        self.assertEqual(datos["total"], 1)
        self.assertTrue(
            MeGusta.objects.filter(
                publicacion=self.publicacion, usuario=self.beto
            ).exists()
        )

    def test_like_duplicado_no_crea_otro_registro(self):
        self.client.login(username="beto", password="Clave12345!")
        self.client.post(reverse("dar_like", args=[self.publicacion.pk]))
        self.client.post(reverse("dar_like", args=[self.publicacion.pk]))
        self.assertEqual(MeGusta.objects.count(), 1)

    def test_dar_like_notifica_al_autor(self):
        self.client.login(username="beto", password="Clave12345!")
        self.client.post(reverse("dar_like", args=[self.publicacion.pk]))
        self.assertTrue(
            Notificacion.objects.filter(
                usuario=self.ana,
                actor=self.beto,
                mensaje__contains="le gustó",
            ).exists()
        )

    def test_quitar_like_elimina_registro(self):
        MeGusta.objects.create(publicacion=self.publicacion, usuario=self.beto)
        self.client.login(username="beto", password="Clave12345!")
        respuesta = self.client.post(reverse("quitar_like", args=[self.publicacion.pk]))
        datos = json.loads(respuesta.content)
        self.assertFalse(datos["like"])
        self.assertEqual(datos["total"], 0)
        self.assertFalse(MeGusta.objects.exists())

    def test_like_requiere_login(self):
        respuesta = self.client.post(reverse("dar_like", args=[self.publicacion.pk]))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("login"), respuesta.url)

    # --- Búsqueda ---
    def test_buscar_encuentra_usuario_y_publicacion(self):
        respuesta = self.client.get(reverse("buscar"), {"q": "ana"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "ana")
        self.assertContains(respuesta, "Publicación de Ana")

    def test_buscar_sin_query_no_falla(self):
        respuesta = self.client.get(reverse("buscar"))
        self.assertEqual(respuesta.status_code, 200)

    # --- Notificaciones ---
    def test_notificaciones_requiere_login(self):
        respuesta = self.client.get(reverse("notificaciones"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("login"), respuesta.url)

    def test_notificaciones_muestra_mensaje(self):
        Notificacion.objects.create(usuario=self.ana, mensaje="Tienes un nuevo like")
        self.client.login(username="ana", password="Clave12345!")
        respuesta = self.client.get(reverse("notificaciones"))
        self.assertContains(respuesta, "Tienes un nuevo like")

    def test_marcar_notificacion_como_leida(self):
        notificacion = Notificacion.objects.create(
            usuario=self.ana, mensaje="Aviso", leida=False
        )
        self.client.login(username="ana", password="Clave12345!")
        respuesta = self.client.post(
            reverse("marcar_notificacion_leida", args=[notificacion.pk])
        )
        self.assertEqual(respuesta.status_code, 302)
        notificacion.refresh_from_db()
        self.assertTrue(notificacion.leida)

    def test_marcar_todas_como_leidas(self):
        Notificacion.objects.create(usuario=self.ana, mensaje="Uno")
        Notificacion.objects.create(usuario=self.ana, mensaje="Dos")
        self.client.login(username="ana", password="Clave12345!")
        respuesta = self.client.post(reverse("marcar_todas_leidas"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(
            Notificacion.objects.filter(usuario=self.ana, leida=False).count(), 0
        )
