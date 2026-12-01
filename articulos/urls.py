from django.urls import path
from .views import (
    VistaComentar,
    VistaCrearArticulo,
    VistaDetalleArticulo,
    VistaEditarArticulo,
    VistaEliminarArticulo,
    VistaEliminarComentario,
    VistaListaArticulos,
    VistaMisArticulos,
)

urlpatterns = [
    path("mios/", VistaMisArticulos.as_view(), name="articulo_mios"),
    path("nuevo/", VistaCrearArticulo.as_view(), name="articulo_nuevo"),
    path(
        "comentario/<int:pk>/eliminar/",
        VistaEliminarComentario.as_view(),
        name="comentario_eliminar",
    ),
    path("<int:pk>/comentar/", VistaComentar.as_view(), name="articulo_comentar"),
    path("<int:pk>/editar/", VistaEditarArticulo.as_view(), name="articulo_editar"),
    path(
        "<int:pk>/eliminar/",
        VistaEliminarArticulo.as_view(),
        name="articulo_eliminar",
    ),
    path("<int:pk>/", VistaDetalleArticulo.as_view(), name="articulo_detalle"),
    path("", VistaListaArticulos.as_view(), name="articulo_lista"),
]
