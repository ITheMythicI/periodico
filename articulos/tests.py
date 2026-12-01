from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Articulo, Comentario


class PruebasArticulosYComentarios(TestCase):
    @classmethod
    def setUpTestData(cls):
        Usuario = get_user_model()
        cls.autor = Usuario.objects.create_user(
            username="erick",
            email="erick@ejemplo.mx",
            password="Clave-segura-2026",
            edad=22,
        )
        cls.otro = Usuario.objects.create_user(
            username="alicia",
            email="alicia@ejemplo.mx",
            password="Clave-segura-2026",
            edad=21,
        )
        cls.articulo = Articulo.objects.create(
            titulo="Noticia principal del día",
            cuerpo="Contenido completo de la noticia principal.",
            autor=cls.autor,
        )
        cls.articulo_otro = Articulo.objects.create(
            titulo="Artículo de Alicia",
            cuerpo="Texto escrito por otro autor.",
            autor=cls.otro,
        )
        cls.comentario = Comentario.objects.create(
            articulo=cls.articulo,
            comentario="Excelente artículo, muy claro.",
            autor=cls.otro,
        )

    def test_modelo_articulo(self):
        self.assertEqual(str(self.articulo), "Noticia principal del día")
        self.assertEqual(
            self.articulo.get_absolute_url(),
            f"/articulos/{self.articulo.pk}/",
        )
        self.assertEqual(self.articulo.autor, self.autor)

    def test_lista_articulos_visible_sin_sesion(self):
        respuesta = self.client.get(reverse("articulo_lista"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "articulos/lista.html")
        self.assertContains(respuesta, "Noticia principal del día")

    def test_lista_articulos_muestra_numero_de_comentarios(self):
        Comentario.objects.create(
            articulo=self.articulo,
            comentario="Segundo comentario de prueba.",
            autor=self.autor,
        )
        respuesta = self.client.get(reverse("articulo_lista"))
        self.assertContains(respuesta, "2 comentarios")

    def test_detalle_articulo_visible_sin_sesion(self):
        respuesta = self.client.get(self.articulo.get_absolute_url())
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "articulos/detalle.html")
        self.assertContains(respuesta, "Contenido completo de la noticia principal.")

    def test_crear_articulo_requiere_sesion(self):
        respuesta = self.client.get(reverse("articulo_nuevo"))
        self.assertRedirects(respuesta, "/cuentas/login/?next=/articulos/nuevo/")

    def test_crear_articulo_asigna_autor_automaticamente(self):
        self.client.force_login(self.autor)
        respuesta = self.client.post(
            reverse("articulo_nuevo"),
            {
                "titulo": "Artículo recién creado",
                "cuerpo": "Cuerpo del nuevo artículo.",
            },
        )
        nuevo = Articulo.objects.get(titulo="Artículo recién creado")
        self.assertRedirects(respuesta, nuevo.get_absolute_url())
        self.assertEqual(nuevo.autor, self.autor)

    def test_editar_articulo_por_autor(self):
        self.client.force_login(self.autor)
        respuesta = self.client.post(
            reverse("articulo_editar", kwargs={"pk": self.articulo.pk}),
            {"titulo": "Noticia actualizada", "cuerpo": "Nuevo contenido actualizado."},
        )
        self.assertRedirects(respuesta, self.articulo.get_absolute_url())
        self.articulo.refresh_from_db()
        self.assertEqual(self.articulo.titulo, "Noticia actualizada")

    def test_editar_articulo_por_otro_usuario_devuelve_403(self):
        self.client.force_login(self.otro)
        respuesta = self.client.get(
            reverse("articulo_editar", kwargs={"pk": self.articulo.pk})
        )
        self.assertEqual(respuesta.status_code, 403)
        self.assertTemplateUsed(respuesta, "403.html")
        self.assertContains(respuesta, "Acceso denegado", status_code=403)

    def test_eliminar_articulo_por_autor(self):
        self.client.force_login(self.autor)
        respuesta = self.client.post(
            reverse("articulo_eliminar", kwargs={"pk": self.articulo.pk})
        )
        self.assertRedirects(respuesta, reverse("articulo_lista"))
        self.assertFalse(Articulo.objects.filter(pk=self.articulo.pk).exists())

    def test_eliminar_articulo_por_otro_usuario_devuelve_403(self):
        self.client.force_login(self.otro)
        respuesta = self.client.post(
            reverse("articulo_eliminar", kwargs={"pk": self.articulo.pk})
        )
        self.assertEqual(respuesta.status_code, 403)
        self.assertTrue(Articulo.objects.filter(pk=self.articulo.pk).exists())

    def test_mis_articulos_requiere_sesion(self):
        respuesta = self.client.get(reverse("articulo_mios"))
        self.assertRedirects(respuesta, "/cuentas/login/?next=/articulos/mios/")

    def test_mis_articulos_filtra_solo_del_usuario_actual(self):
        self.client.force_login(self.autor)
        respuesta = self.client.get(reverse("articulo_mios"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "articulos/mios.html")
        self.assertContains(respuesta, "Noticia principal del día")
        self.assertNotContains(respuesta, "Artículo de Alicia")

    def test_modelo_comentario(self):
        self.assertEqual(str(self.comentario), "Excelente artículo, muy claro.")
        self.assertEqual(
            self.comentario.get_absolute_url(), self.articulo.get_absolute_url()
        )

    def test_comentar_requiere_sesion(self):
        url = reverse("articulo_comentar", kwargs={"pk": self.articulo.pk})
        respuesta = self.client.post(url, {"comentario": "Intento anónimo"})
        self.assertRedirects(respuesta, f"/cuentas/login/?next={url}")
        self.assertEqual(Comentario.objects.count(), 1)

    def test_comentar_articulo_exitoso(self):
        self.client.force_login(self.autor)
        respuesta = self.client.post(
            reverse("articulo_comentar", kwargs={"pk": self.articulo.pk}),
            {"comentario": "Gracias por leer el artículo."},
        )
        self.assertRedirects(respuesta, self.articulo.get_absolute_url())
        self.assertEqual(self.articulo.comentarios.count(), 2)
        ultimo = self.articulo.comentarios.last()
        self.assertEqual(ultimo.autor, self.autor)

    def test_comentarios_visibles_sin_sesion(self):
        respuesta = self.client.get(self.articulo.get_absolute_url())
        self.assertContains(respuesta, "Excelente artículo, muy claro.")

    def test_eliminar_comentario_por_autor(self):
        self.client.force_login(self.otro)
        respuesta = self.client.post(
            reverse("comentario_eliminar", kwargs={"pk": self.comentario.pk})
        )
        self.assertRedirects(respuesta, self.articulo.get_absolute_url())
        self.assertFalse(Comentario.objects.filter(pk=self.comentario.pk).exists())

    def test_eliminar_comentario_por_otro_usuario_devuelve_403(self):
        self.client.force_login(self.autor)
        respuesta = self.client.post(
            reverse("comentario_eliminar", kwargs={"pk": self.comentario.pk})
        )
        self.assertEqual(respuesta.status_code, 403)
        self.assertTrue(Comentario.objects.filter(pk=self.comentario.pk).exists())
