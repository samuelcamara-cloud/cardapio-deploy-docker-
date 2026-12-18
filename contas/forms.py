from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Usuario


class CadastroForm(UserCreationForm):
    # os campos password1 e password2 (confirmação) já vêm no UserCreationForm
    class Meta:
        model = Usuario
        fields = ["first_name", "email"]
        labels = {
            "first_name": "Nome",
            "email": "E-mail",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # no modelo o nome é opcional, mas no cadastro é obrigatório
        self.fields["first_name"].required = True


class PerfilForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ["first_name"]
        labels = {
            "first_name": "Nome",
        }
