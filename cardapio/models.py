from django.db import models
from django.conf import settings


class Categoria(models.Model):
    nome = models.CharField(max_length=50, unique=True)
    ordem = models.PositiveIntegerField(default=0, help_text="Posição no cardápio")

    class Meta:
        ordering = ["ordem", "nome"]

    def __str__(self):
        return self.nome


class Produto(models.Model):
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT)
    nome = models.CharField(max_length=100)
    descricao = models.TextField("descrição", blank=True)
    preco = models.DecimalField("preço", max_digits=8, decimal_places=2)
    imagem = models.ImageField(upload_to="cardapio/produtos/", blank=True)
    disponivel = models.BooleanField("disponível", default=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Pedido(models.Model):
    RECEBIDO = "recebido"
    EM_PREPARO = "em_preparo"
    PRONTO = "pronto"
    ENTREGUE = "entregue"
    CANCELADO = "cancelado"
    STATUS = {
        RECEBIDO: "Recebido",
        EM_PREPARO: "Em preparo",
        PRONTO: "Pronto",
        ENTREGUE: "Entregue",
        CANCELADO: "Cancelado",
    }
    # Próximo status de cada etapa do preparo
    PROXIMO_STATUS = {
        RECEBIDO: EM_PREPARO,
        EM_PREPARO: PRONTO,
        PRONTO: ENTREGUE,
    }
    # Cor do Bootstrap usada para cada status
    CORES = {
        RECEBIDO: "primary",
        EM_PREPARO: "warning",
        PRONTO: "info",
        ENTREGUE: "success",
        CANCELADO: "secondary",
    }

    RETIRADA = "retirada"
    MESA = "mesa"
    TIPOS = {
        RETIRADA: "Retirada no balcão",
        MESA: "Mesa",
    }

    NOTAS = {
        1: "1 - Péssimo",
        2: "2 - Ruim",
        3: "3 - Regular",
        4: "4 - Bom",
        5: "5 - Ótimo",
    }

    cliente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS, default=RECEBIDO)
    tipo = models.CharField(max_length=8, choices=TIPOS, default=RETIRADA)
    mesa = models.PositiveIntegerField(blank=True, null=True)
    observacoes = models.TextField("observações", blank=True)
    criado_em = models.DateTimeField("criado em", auto_now_add=True)
    nota = models.PositiveIntegerField(choices=NOTAS, blank=True, null=True)
    comentario = models.TextField("comentário", blank=True)

    class Meta:
        ordering = ["-criado_em"]

    def __str__(self):
        return f"Pedido #{self.id}"

    @property
    def itens(self):
        return ItemPedido.objects.filter(pedido=self)

    @property
    def total(self):
        total = 0
        for item in self.itens:
            total += item.subtotal
        return total

    @property
    def cor(self):
        return self.CORES[self.status]

    @property
    def aberto(self):
        """Pedido que ainda não foi entregue nem cancelado"""
        return self.status not in [self.ENTREGUE, self.CANCELADO]

    @property
    def pode_avancar(self):
        return self.status in self.PROXIMO_STATUS

    @property
    def nome_proximo_status(self):
        return self.STATUS[self.PROXIMO_STATUS[self.status]]

    @property
    def pode_avaliar(self):
        return self.status == self.ENTREGUE and self.nota is None

    def pode_ser_cancelado_por(self, usuario):
        # O administrador cancela em "recebido" ou "em preparo"
        if usuario.has_perm("cardapio.change_pedido"):
            return self.status in [self.RECEBIDO, self.EM_PREPARO]
        # O cliente só cancela o próprio pedido em "recebido"
        return self.cliente == usuario and self.status == self.RECEBIDO

    def avancar(self):
        self.status = self.PROXIMO_STATUS[self.status]
        self.save()

    def cancelar(self):
        self.status = self.CANCELADO
        self.save()

    def etapas(self):
        """Lista das etapas do preparo, indicando quais já foram concluídas"""
        ordem = [self.RECEBIDO, self.EM_PREPARO, self.PRONTO, self.ENTREGUE]
        if self.status in ordem:
            atual = ordem.index(self.status)
        else:
            atual = -1
        etapas = []
        for posicao, status in enumerate(ordem):
            etapas.append({
                "nome": self.STATUS[status],
                "concluida": posicao <= atual,
            })
        return etapas


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE)
    # PROTECT impede remover um produto que já foi pedido
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT)
    quantidade = models.PositiveIntegerField()
    # Copiado do produto no momento do pedido (preço congelado)
    preco_unitario = models.DecimalField("preço unitário", max_digits=8, decimal_places=2)

    class Meta:
        verbose_name = "item do pedido"
        verbose_name_plural = "itens do pedido"

    def __str__(self):
        return f"{self.quantidade}x {self.produto}"

    @property
    def subtotal(self):
        return self.quantidade * self.preco_unitario
