from django import forms
from django.core.exceptions import ValidationError
from .models import Pedido


class QuantidadeForm(forms.Form):
    quantidade = forms.IntegerField(min_value=1, max_value=20, initial=1)


class PedidoForm(forms.ModelForm):
    class Meta:
        model = Pedido
        fields = ["tipo", "mesa", "observacoes"]
        widgets = {
            "tipo": forms.RadioSelect(),
            "observacoes": forms.Textarea(attrs={"rows": 3, "placeholder": "Ex.: sem cebola"}),
        }
        help_texts = {
            "mesa": "Obrigatório para pedidos na mesa (1 a 30).",
        }

    def clean_mesa(self):
        # o campo tipo vem antes de mesa, então já foi validado
        tipo = self.cleaned_data.get("tipo")
        mesa = self.cleaned_data["mesa"]
        if tipo == Pedido.MESA:
            if not mesa:
                raise ValidationError("Informe o número da mesa.")
            if mesa < 1 or mesa > 30:
                raise ValidationError("A mesa deve ser um número de 1 a 30.")
        else:
            # pedido para retirada não tem mesa
            mesa = None
        return mesa


class AvaliacaoForm(forms.ModelForm):
    class Meta:
        model = Pedido
        fields = ["nota", "comentario"]
        widgets = {
            "nota": forms.RadioSelect(),
            "comentario": forms.Textarea(attrs={"rows": 3, "placeholder": "Conte como foi o seu pedido"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # no modelo a nota é opcional (o pedido começa sem nota), mas na avaliação é obrigatória
        self.fields["nota"].required = True
        # remove a opção vazia ("---------") que o Django coloca em campos opcionais
        self.fields["nota"].choices = Pedido.NOTAS.items()
