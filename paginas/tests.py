from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class PruebasPaginaInicio(TestCase):
    def test_url_inicio_existe(self):
        respuesta = self.client.get("/")
        self.assertEqual(respuesta.status_code, 200)

    def test_vista_inicio_por_nombre_y_plantilla(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "inicio.html")
        self.assertTemplateUsed(respuesta, "base.html")
        self.assertContains(respuesta, "navbar-brand")

    def test_inicio_sin_sesion_invita_a_registrarse(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "Crear una cuenta")
        self.assertContains(respuesta, reverse("registro"))

    def test_inicio_saludo_con_edad(self):
        usuario = get_user_model().objects.create_user(
            username="maria",
            email="maria@ejemplo.mx",
            password="Clave-segura-2026",
            edad=20,
        )
        self.client.force_login(usuario)
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "Hola, maria (20 años)")

    def test_inicio_saludo_sin_edad(self):
        usuario = get_user_model().objects.create_user(
            username="carlos",
            email="carlos@ejemplo.mx",
            password="Clave-segura-2026",
        )
        self.client.force_login(usuario)
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "Hola, carlos.")
        self.assertNotContains(respuesta, "años")
