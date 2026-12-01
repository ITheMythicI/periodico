import re
from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase
from django.urls import reverse


class PruebasModeloUsuario(TestCase):
    def test_crear_usuario_personalizado(self):
        Usuario = get_user_model()
        usuario = Usuario.objects.create_user(
            username="erick",
            email="erick@ejemplo.mx",
            password="Clave-segura-2026",
            edad=22,
        )
        self.assertEqual(usuario.username, "erick")
        self.assertEqual(usuario.email, "erick@ejemplo.mx")
        self.assertEqual(usuario.edad, 22)
        self.assertTrue(usuario.is_active)
        self.assertFalse(usuario.is_staff)
        self.assertFalse(usuario.is_superuser)

    def test_crear_superusuario(self):
        Usuario = get_user_model()
        admin = Usuario.objects.create_superuser(
            username="supererick",
            email="admin@ejemplo.mx",
            password="Clave-segura-2026",
        )
        self.assertTrue(admin.is_active)
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)


class PruebasRegistroYAuth(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = get_user_model().objects.create_user(
            username="maria",
            email="maria@ejemplo.mx",
            password="Clave-segura-2026",
            edad=20,
        )

    def test_pagina_registro_url_y_plantilla(self):
        respuesta = self.client.get(reverse("registro"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "registration/registro.html")
        self.assertContains(respuesta, "form-control")

    def test_formulario_registro_crea_usuario_con_edad(self):
        respuesta = self.client.post(
            reverse("registro"),
            {
                "username": "nuevousuario",
                "email": "nuevo@ejemplo.mx",
                "edad": 21,
                "password1": "Clave-segura-2026",
                "password2": "Clave-segura-2026",
            },
        )
        self.assertRedirects(respuesta, reverse("login"))
        nuevo = get_user_model().objects.get(username="nuevousuario")
        self.assertEqual(nuevo.email, "nuevo@ejemplo.mx")
        self.assertEqual(nuevo.edad, 21)

    def test_formulario_registro_contrasenas_distintas(self):
        respuesta = self.client.post(
            reverse("registro"),
            {
                "username": "otrousuario",
                "email": "otro@ejemplo.mx",
                "edad": 25,
                "password1": "Clave-segura-2026",
                "password2": "Otra-clave-distinta-2026",
            },
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(
            get_user_model().objects.filter(username="otrousuario").exists()
        )

    def test_iniciar_sesion_y_crispy_form_control(self):
        respuesta_get = self.client.get(reverse("login"))
        self.assertContains(respuesta_get, "form-control")
        respuesta = self.client.post(
            reverse("login"),
            {"username": "maria", "password": "Clave-segura-2026"},
        )
        self.assertRedirects(respuesta, reverse("inicio"))

    def test_cerrar_sesion_por_post(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(reverse("logout"))
        self.assertRedirects(respuesta, reverse("inicio"))
        respuesta_inicio = self.client.get(reverse("inicio"))
        self.assertContains(respuesta_inicio, "Iniciar sesión")

    def test_cambiar_contrasena_requiere_sesion(self):
        respuesta = self.client.get(reverse("password_change"))
        self.assertRedirects(
            respuesta, "/cuentas/login/?next=/cuentas/password_change/"
        )

    def test_cambiar_contrasena_exitoso(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(
            reverse("password_change"),
            {
                "old_password": "Clave-segura-2026",
                "new_password1": "Nueva-Clave-2026!",
                "new_password2": "Nueva-Clave-2026!",
            },
        )
        self.assertRedirects(respuesta, reverse("password_change_done"))
        self.usuario.refresh_from_db()
        self.assertTrue(self.usuario.check_password("Nueva-Clave-2026!"))

    def test_reinicio_contrasena_envia_correo(self):
        respuesta = self.client.post(
            reverse("password_reset"),
            {"email": "maria@ejemplo.mx"},
        )
        self.assertRedirects(respuesta, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["maria@ejemplo.mx"])
        self.assertIn("Recupera tu contraseña del Periódico", mail.outbox[0].subject)

    def test_reinicio_contrasena_abre_enlace_del_correo(self):
        self.client.post(reverse("password_reset"), {"email": "maria@ejemplo.mx"})
        self.assertEqual(len(mail.outbox), 1)
        cuerpo = mail.outbox[0].body
        coincidencia = re.search(r"https?://[^/\s]+(/[^\s]+)", cuerpo)
        self.assertIsNotNone(coincidencia)
        enlace = coincidencia.group(1)
        respuesta = self.client.get(enlace, follow=True)
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Escribe tu nueva contraseña")
