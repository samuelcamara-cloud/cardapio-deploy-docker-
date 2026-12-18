from django.db import models
from django.contrib.auth.models import AbstractUser


class Usuario(AbstractUser):
    # O e-mail é usado como login, então precisa ser único
    email = models.EmailField(unique=True)

    # Define qual campo é o nome de usuário
    USERNAME_FIELD = "email"
    # Necessário para o createsuperuser continuar funcionando
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        return self.first_name or self.email
