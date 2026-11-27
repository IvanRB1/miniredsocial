# social/tests_cuentas.py  ->  PERSONA 1
# Ejecutar: python manage.py test social.tests_cuentas

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Perfil, Seguimiento


class CuentasTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user(username="ana", password="Clave12345!")
        self.beto = User.objects.create_user(username="beto", password="Clave12345!")
        Perfil.objects.create(usuario=self.ana, biografia="Hola, soy Ana")
        Perfil.objects.create(usuario=self.beto)

    # --- Registro ---
    def test_registro_crea_usuario_y_perfil(self):
        respuesta = self.client.post(
            reverse("registro"),
            {
                "username": "nuevo",
                "email": "nuevo@correo.com",
                "password1": "ClaveSegura123!",
                "password2": "ClaveSegura123!",
            },
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(User.objects.filter(username="nuevo").exists())
        self.assertTrue(Perfil.objects.filter(usuario__username="nuevo").exists())

    def test_registro_rechaza_datos_invalidos(self):
        respuesta = self.client.post(
            reverse("registro"),
            {"username": "x", "email": "no-es-email", "password1": "1", "password2": "2"},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(User.objects.filter(username="x").exists())

    # --- Login / logout ---
    def test_login_con_credenciales_correctas(self):
        respuesta = self.client.post(
            reverse("login"), {"username": "ana", "password": "Clave12345!"}
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(
            self.client.get(reverse("perfil", args=["ana"])).status_code, 200
        )

    def test_login_con_credenciales_incorrectas(self):
        respuesta = self.client.post(
            reverse("login"), {"username": "ana", "password": "mala"}
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_cierra_sesion(self):
        self.client.login(username="ana", password="Clave12345!")
        respuesta = self.client.get(reverse("logout"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertNotIn("_auth_user_id", self.client.session)

    # --- Perfil publico ---
    def test_perfil_publico_muestra_biografia(self):
        respuesta = self.client.get(reverse("perfil", args=["ana"]))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Hola, soy Ana")

    def test_perfil_de_usuario_inexistente_da_404(self):
        respuesta = self.client.get(reverse("perfil", args=["noexiste"]))
        self.assertEqual(respuesta.status_code, 404)

    # --- Editar perfil ---
    def test_editar_perfil_requiere_login(self):
        respuesta = self.client.get(reverse("editar_perfil"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("login"), respuesta.url)

    def test_editar_perfil_actualiza_biografia(self):
        self.client.login(username="ana", password="Clave12345!")
        respuesta = self.client.post(
            reverse("editar_perfil"),
            {
                "biografia": "Nueva bio",
                "foto": "",
                "first_name": "Ana",
                "last_name": "Pérez",
                "email": "ana@correo.com",
            },
        )
        self.assertEqual(respuesta.status_code, 302)
        self.ana.refresh_from_db()
        self.assertEqual(self.ana.perfil.biografia, "Nueva bio")
        self.assertEqual(self.ana.first_name, "Ana")

    # --- Seguir / dejar de seguir ---
    def test_seguir_crea_relacion(self):
        self.client.login(username="ana", password="Clave12345!")
        respuesta = self.client.post(reverse("seguir", args=[self.beto.pk]))
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(
            Seguimiento.objects.filter(seguidor=self.ana, seguido=self.beto).exists()
        )

    def test_dejar_de_seguir_borra_relacion(self):
        Seguimiento.objects.create(seguidor=self.ana, seguido=self.beto)
        self.client.login(username="ana", password="Clave12345!")
        respuesta = self.client.post(reverse("dejar_seguir", args=[self.beto.pk]))
        self.assertEqual(respuesta.status_code, 302)
        self.assertFalse(
            Seguimiento.objects.filter(seguidor=self.ana, seguido=self.beto).exists()
        )

    def test_no_puede_seguirse_a_si_mismo(self):
        self.client.login(username="ana", password="Clave12345!")
        self.client.post(reverse("seguir", args=[self.ana.pk]))
        self.assertFalse(
            Seguimiento.objects.filter(seguidor=self.ana, seguido=self.ana).exists()
        )

    def test_seguir_requiere_login(self):
        respuesta = self.client.post(reverse("seguir", args=[self.beto.pk]))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("login"), respuesta.url)

    def test_seguir_solo_por_post(self):
        self.client.login(username="ana", password="Clave12345!")
        respuesta = self.client.get(reverse("seguir", args=[self.beto.pk]))
        self.assertEqual(respuesta.status_code, 405)

    # --- Lista de seguidores ---
    def test_lista_seguidores_muestra_usuarios(self):
        Seguimiento.objects.create(seguidor=self.beto, seguido=self.ana)
        respuesta = self.client.get(reverse("lista_seguidores", args=["ana"]))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "beto")
