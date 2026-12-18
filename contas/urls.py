from django.urls import path, include
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("cadastro/", views.cadastro, name="cadastro"),
    path("perfil/", views.perfil, name="perfil"),
    # Login customizado: redireciona para LOGIN_REDIRECT_URL
    # se o usuário já logado tentar acessar a página de login
    path(
        "login/",
        auth_views.LoginView.as_view(redirect_authenticated_user=True),
        name="login",
    ),
    # O urlpatterns testa na sequência, então o 'login/' acima
    # é encontrado antes do padrão incluído abaixo.
    path("", include("django.contrib.auth.urls")),
]
