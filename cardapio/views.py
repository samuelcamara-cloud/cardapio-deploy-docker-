from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Categoria, Produto, Pedido, ItemPedido
from .forms import QuantidadeForm, PedidoForm, AvaliacaoForm


def index(request):
    busca = request.GET.get("q", "")
    # cada seção do cardápio tem uma categoria e os seus produtos
    secoes = []
    for categoria in Categoria.objects.all():
        produtos = Produto.objects.filter(categoria=categoria)
        if busca:
            produtos = produtos.filter(nome__icontains=busca)
        if produtos:
            secoes.append({"categoria": categoria, "produtos": produtos})
    context = {
        "secoes": secoes,
        "busca": busca,
    }
    return render(request, "cardapio/index.html", context)


def detalhar_produto(request, id):
    produto = get_object_or_404(Produto, id=id)
    form = QuantidadeForm()
    return render(request, "cardapio/detalhar_produto.html", {"produto": produto, "form": form})


@login_required
def adicionar_a_sacola(request, id):
    if request.method == "POST":
        produto = get_object_or_404(Produto, id=id)
        form = QuantidadeForm(request.POST)
        if not produto.disponivel:
            messages.error(request, f"{produto.nome} está indisponível no momento.")
        elif form.is_valid():
            # A sacola fica na sessão no formato {id_do_produto: quantidade}
            # As chaves são strings (o JSON não aceita int como chave)
            sacola = request.session.get("sacola", {})
            quantidade = sacola.get(str(produto.id), 0) + form.cleaned_data["quantidade"]
            if quantidade > 20:
                quantidade = 20
            sacola[str(produto.id)] = quantidade
            request.session["sacola"] = sacola
            messages.success(request, f"{produto.nome} adicionado à sacola!")
        else:
            messages.error(request, "Quantidade inválida! Escolha de 1 a 20.")
    return redirect("cardapio:index")


def itens_da_sacola(request):
    """Monta a lista de itens da sacola (guardada na sessão) com os produtos do BD"""
    sacola = request.session.get("sacola", {})
    produtos = Produto.objects.filter(id__in=sacola.keys())
    itens = []
    for produto in produtos:
        quantidade = sacola[str(produto.id)]
        itens.append({
            "produto": produto,
            "quantidade": quantidade,
            "subtotal": produto.preco * quantidade,
        })
    return itens


def validar_sacola(request, itens):
    """Regras de negócio para enviar o pedido. Retorna a mensagem de erro ou None"""
    if not itens:
        return "O pedido precisa de pelo menos um item."
    for item in itens:
        if not item["produto"].disponivel:
            return f"{item['produto'].nome} está indisponível. Remova-o da sacola para continuar."
    # cada cliente pode ter no máximo 2 pedidos em aberto
    abertos = Pedido.objects.filter(
        cliente=request.user,
        status__in=[Pedido.RECEBIDO, Pedido.EM_PREPARO, Pedido.PRONTO],
    ).count()
    if abertos >= 2:
        return "Você já tem 2 pedidos em aberto. Aguarde a entrega para fazer outro."
    return None


@login_required
def sacola(request):
    itens = itens_da_sacola(request)
    total = 0
    for item in itens:
        total += item["subtotal"]

    if request.method == "POST":
        form = PedidoForm(request.POST)
        if form.is_valid():
            erro = validar_sacola(request, itens)
            if erro:
                messages.error(request, erro)
            else:
                pedido = form.save(commit=False)
                pedido.cliente = request.user  # o dono é sempre o usuário logado
                pedido.save()
                for item in itens:
                    ItemPedido.objects.create(
                        pedido=pedido,
                        produto=item["produto"],
                        quantidade=item["quantidade"],
                        # preço congelado: copiado do produto no momento do pedido
                        preco_unitario=item["produto"].preco,
                    )
                # limpa a sacola
                del request.session["sacola"]
                return redirect("cardapio:pedido-enviado", pedido.id)
    else:
        form = PedidoForm()

    context = {
        "itens": itens,
        "total": total,
        "form": form,
    }
    return render(request, "cardapio/sacola.html", context)


@login_required
def alterar_quantidade(request, id):
    if request.method == "POST":
        form = QuantidadeForm(request.POST)
        sacola = request.session.get("sacola", {})
        if form.is_valid() and str(id) in sacola:
            sacola[str(id)] = form.cleaned_data["quantidade"]
            request.session["sacola"] = sacola
        else:
            messages.error(request, "Quantidade inválida! Escolha de 1 a 20.")
    return redirect("cardapio:sacola")


@login_required
def remover_da_sacola(request, id):
    if request.method == "POST":
        sacola = request.session.get("sacola", {})
        if str(id) in sacola:
            del sacola[str(id)]
            request.session["sacola"] = sacola
            messages.success(request, "Item removido da sacola.")
    return redirect("cardapio:sacola")


@login_required
def pedido_enviado(request, id):
    pedido = get_object_or_404(Pedido, id=id, cliente=request.user)
    return render(request, "cardapio/pedido_enviado.html", {"pedido": pedido})


@login_required
def meus_pedidos(request):
    pedidos = Pedido.objects.filter(cliente=request.user).order_by("-criado_em")
    paginator = Paginator(pedidos, 10)
    numero_da_pagina = request.GET.get("p")  # Pega o número da página da URL
    pedidos_paginados = paginator.get_page(numero_da_pagina)
    return render(request, "cardapio/meus_pedidos.html", {"pedidos": pedidos_paginados})


@login_required
def acompanhar_pedido(request, id):
    # o cliente só vê os próprios pedidos
    pedido = get_object_or_404(Pedido, id=id, cliente=request.user)
    return render(request, "cardapio/acompanhar_pedido.html", {"pedido": pedido})


@login_required
def ajax_andamento_pedido(request, id):
    """Devolve só o trecho da página com o andamento, para a atualização via AJAX"""
    pedido = get_object_or_404(Pedido, id=id, cliente=request.user)
    return render(request, "cardapio/partials/_andamento_pedido.html", {"pedido": pedido})


@login_required
def cancelar_pedido(request, id):
    pedido = get_object_or_404(Pedido, id=id, cliente=request.user)
    if request.method == "POST":
        if pedido.pode_ser_cancelado_por(request.user):
            pedido.cancelar()
            messages.success(request, f"Pedido #{pedido.id} cancelado.")
        else:
            messages.error(request, "Não é possível cancelar: o preparo já começou.")
    return redirect("cardapio:acompanhar-pedido", pedido.id)


@login_required
def avaliar_pedido(request, id):
    pedido = get_object_or_404(Pedido, id=id, cliente=request.user)
    if not pedido.pode_avaliar:
        if pedido.nota:
            messages.error(request, "Este pedido já foi avaliado.")
        else:
            messages.error(request, "Só é possível avaliar pedidos entregues.")
        return redirect("cardapio:acompanhar-pedido", pedido.id)

    if request.method == "POST":
        form = AvaliacaoForm(request.POST, instance=pedido)
        if form.is_valid():
            form.save()
            messages.success(request, "Obrigado pela avaliação!")
            return redirect("cardapio:acompanhar-pedido", pedido.id)
    else:
        form = AvaliacaoForm(instance=pedido)
    return render(request, "cardapio/avaliar_pedido.html", {"pedido": pedido, "form": form})


@login_required
def pedir_de_novo(request, id):
    pedido = get_object_or_404(Pedido, id=id, cliente=request.user)
    if request.method == "POST":
        sacola = request.session.get("sacola", {})
        for item in pedido.itens:
            if item.produto.disponivel:
                sacola[str(item.produto.id)] = item.quantidade
            else:
                messages.warning(request, f"{item.produto.nome} está indisponível e não foi adicionado.")
        request.session["sacola"] = sacola
        messages.success(request, "Itens do pedido colocados na sacola!")
    return redirect("cardapio:sacola")
