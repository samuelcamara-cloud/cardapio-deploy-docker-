from django.urls import path
from . import views

# namespace para urls
# permite usar urls do tipo 'app_name:name'
# Ex. 'dashboard:cozinha'
app_name = "dashboard"
urlpatterns = [
    path("", views.cozinha, name="cozinha"),
    path("cozinha/colunas/", views.ajax_cozinha, name="ajax-cozinha"),
    path("pedidos/", views.listar_pedidos, name="pedidos"),
    path("pedidos/<int:id>/", views.detalhar_pedido, name="detalhar-pedido"),
    path("pedidos/<int:id>/avancar/", views.avancar_pedido, name="avancar-pedido"),
    path("pedidos/<int:id>/cancelar/", views.cancelar_pedido, name="cancelar-pedido"),
    path("produtos/", views.listar_produtos, name="produtos"),
    path("produtos/criar/", views.criar_produto, name="criar-produto"),
    path("produtos/<int:id>/editar/", views.editar_produto, name="editar-produto"),
    path("produtos/<int:id>/disponibilidade/", views.alternar_disponibilidade, name="alternar-disponibilidade"),
    path("produtos/<int:id>/remover/", views.remover_produto, name="remover-produto"),
    path("categorias/", views.listar_categorias, name="categorias"),
    path("categorias/<int:id>/editar/", views.editar_categoria, name="editar-categoria"),
    path("categorias/<int:id>/mover/<str:direcao>/", views.mover_categoria, name="mover-categoria"),
    path("categorias/<int:id>/remover/", views.remover_categoria, name="remover-categoria"),
]
