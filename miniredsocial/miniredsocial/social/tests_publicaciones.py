# social/tests_publicaciones.py -> PERSONA 2
# Ejecutar: python manage.py test social.tests_publicaciones

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Perfil, Publicacion, Seguimiento


class PublicacionesTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user(username="ana", password="Clave12345!")
        self.beto = User.objects.create_user(username="beto", password="Clave12345!")
        self.carlos = User.objects.create_user(username="carlos", password="Clave12345!")
        Perfil.objects.create(usuario=self.ana)
        Perfil.objects.create(usuario=self.beto)
        Perfil.objects.create(usuario=self.carlos)

    # --- Feed ---
    def test_feed_es_publico_y_responde_200(self):
        respuesta = self.client.get(reverse("feed"))
        self.assertEqual(respuesta.status_code, 200)

    def test_feed_muestra_propias_y_de_seguidos(self):
        Publicacion.objects.create(usuario=self.ana, contenido="Mensaje de Ana")
        Publicacion.objects.create(usuario=self.beto, contenido="Mensaje de Beto")
        Publicacion.objects.create(usuario=self.carlos, contenido="Mensaje de Carlos")
        Seguimiento.objects.create(seguidor=self.ana, seguido=self.beto)

        self.client.login(username="ana", password="Clave12345!")
        respuesta = self.client.get(reverse("feed"))

        self.assertContains(respuesta, "Mensaje de Ana")
        self.assertContains(respuesta, "Mensaje de Beto")
        self.assertNotContains(respuesta, "Mensaje de Carlos")

    def test_feed_pagina_resultados(self):
        for i in range(12):
            Publicacion.objects.create(usuario=self.ana, contenido=f"Publicación {i}")
        respuesta = self.client.get(reverse("feed"), {"page": 2})
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Página 2 de 2")

    # --- Crear ---
    def test_crear_publicacion_requiere_login(self):
        respuesta = self.client.get(reverse("crear_publicacion"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("login"), respuesta.url)

    def test_crear_publicacion_guarda_usuario_autenticado(self):
        self.client.login(username="ana", password="Clave12345!")
        respuesta = self.client.post(
            reverse("crear_publicacion"),
            {"contenido": "Hola desde el feed", "imagen": ""},
        )
        self.assertEqual(respuesta.status_code, 302)
        publicacion = Publicacion.objects.get(contenido="Hola desde el feed")
        self.assertEqual(publicacion.usuario, self.ana)

    def test_crear_publicacion_rechaza_contenido_vacio(self):
        self.client.login(username="ana", password="Clave12345!")
        respuesta = self.client.post(
            reverse("crear_publicacion"), {"contenido": "", "imagen": ""}
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(Publicacion.objects.exists())

    # --- Editar / eliminar ---
    def test_editar_publicacion_actualiza_contenido(self):
        publicacion = Publicacion.objects.create(
            usuario=self.ana, contenido="Contenido original"
        )
        self.client.login(username="ana", password="Clave12345!")
        respuesta = self.client.post(
            reverse("editar_publicacion", args=[publicacion.pk]),
            {"contenido": "Contenido editado", "imagen": ""},
        )
        self.assertEqual(respuesta.status_code, 302)
        publicacion.refresh_from_db()
        self.assertEqual(publicacion.contenido, "Contenido editado")

    def test_no_se_puede_editar_publicacion_ajena(self):
        publicacion = Publicacion.objects.create(usuario=self.ana, contenido="Mía")
        self.client.login(username="beto", password="Clave12345!")
        respuesta = self.client.get(
            reverse("editar_publicacion", args=[publicacion.pk])
        )
        self.assertEqual(respuesta.status_code, 404)

    def test_eliminar_publicacion_borra_registro(self):
        publicacion = Publicacion.objects.create(usuario=self.ana, contenido="Borrar")
        self.client.login(username="ana", password="Clave12345!")
        respuesta = self.client.post(
            reverse("eliminar_publicacion", args=[publicacion.pk])
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertFalse(Publicacion.objects.filter(pk=publicacion.pk).exists())

    # --- Detalle ---
    def test_detalle_muestra_contenido_y_autor(self):
        publicacion = Publicacion.objects.create(
            usuario=self.ana, contenido="Detalle de prueba"
        )
        respuesta = self.client.get(
            reverse("detalle_publicacion", args=[publicacion.pk])
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Detalle de prueba")
        self.assertContains(respuesta, "ana")

    def test_detalle_inexistente_da_404(self):
        respuesta = self.client.get(reverse("detalle_publicacion", args=[9999]))
        self.assertEqual(respuesta.status_code, 404)
