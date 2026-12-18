from django.urls import path
from . import views

# namespace para urls
# permite usar urls do tipo 'app_name:name'
# Ex. 'cardapio:index'
app_name = "cardapio"
urlpatterns = [
    path("", views.index, name="index"),
    path("produtos/<int:id>/", views.detalhar_produto, name="detalhar-produto"),
    path("sacola/", views.sacola, name="sacola"),
    path("sacola/adicionar/<int:id>/", views.adicionar_a_sacola, name="adicionar"),
    path("sacola/alterar/<int:id>/", views.alterar_quantidade, name="alterar-quantidade"),
    path("sacola/remover/<int:id>/", views.remover_da_sacola, name="remover-da-sacola"),
    path("pedidos/", views.meus_pedidos, name="meus-pedidos"),
    path("pedidos/<int:id>/", views.acompanhar_pedido, name="acompanhar-pedido"),
    path("pedidos/<int:id>/enviado/", views.pedido_enviado, name="pedido-enviado"),
    path("pedidos/<int:id>/andamento/", views.ajax_andamento_pedido, name="ajax-andamento-pedido"),
    path("pedidos/<int:id>/cancelar/", views.cancelar_pedido, name="cancelar-pedido"),
    path("pedidos/<int:id>/avaliar/", views.avaliar_pedido, name="avaliar-pedido"),
    path("pedidos/<int:id>/pedir-de-novo/", views.pedir_de_novo, name="pedir-de-novo"),
]
