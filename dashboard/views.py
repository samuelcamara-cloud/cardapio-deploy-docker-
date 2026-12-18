from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.utils import timezone
from cardapio.models import Categoria, Produto, Pedido, ItemPedido
from .forms import FiltroPedidosForm, ProdutoForm, CategoriaForm


# ---------- Pedidos ----------

def colunas_da_cozinha():
    """Pedidos de hoje separados por status, do mais antigo para o mais novo"""
    hoje = timezone.localdate()
    colunas = []
    for status in [Pedido.RECEBIDO, Pedido.EM_PREPARO, Pedido.PRONTO]:
        pedidos = Pedido.objects.filter(status=status, criado_em__date=hoje).order_by("criado_em")
        colunas.append({
            "nome": Pedido.STATUS[status],
            "cor": Pedido.CORES[status],
            "pedidos": pedidos,
        })
    return colunas


@login_required
@permission_required("cardapio.change_pedido", raise_exception=True)
def cozinha(request):
    return render(request, "dashboard/cozinha.html", {"colunas": colunas_da_cozinha()})


@login_required
@permission_required("cardapio.change_pedido", raise_exception=True)
def ajax_cozinha(request):
    """Devolve só as colunas da cozinha, para a atualização via AJAX"""
    return render(request, "dashboard/partials/_colunas_cozinha.html", {"colunas": colunas_da_cozinha()})


@login_required
@permission_required("cardapio.change_pedido", raise_exception=True)
def listar_pedidos(request):
    pedidos = Pedido.objects.all().order_by("-criado_em")
    form = FiltroPedidosForm(request.GET)
    total_vendido = None
    filtros = ""  # mantém os filtros nos links da paginação
    if form.is_valid():
        status = form.cleaned_data["status"]
        data = form.cleaned_data["data"]
        q = form.cleaned_data["q"]
        if status:
            pedidos = pedidos.filter(status=status)
        if data:
            pedidos = pedidos.filter(criado_em__date=data)
            # total vendido no dia (pedidos cancelados não contam)
            total_vendido = 0
            for pedido in pedidos:
                if pedido.status != Pedido.CANCELADO:
                    total_vendido += pedido.total
        if q:
            pedidos_nome = pedidos.filter(cliente__first_name__icontains=q)
            pedidos_email = pedidos.filter(cliente__email__icontains=q)
            pedidos = pedidos_nome | pedidos_email
        filtros = f"&status={status}&data={request.GET.get('data', '')}&q={q}"

    paginator = Paginator(pedidos, 10)
    numero_da_pagina = request.GET.get("p")
    pedidos_paginados = paginator.get_page(numero_da_pagina)
    context = {
        "pedidos": pedidos_paginados,
        "form": form,
        "total_vendido": total_vendido,
        "filtros": filtros,
    }
    return render(request, "dashboard/pedidos.html", context)


@login_required
@permission_required("cardapio.change_pedido", raise_exception=True)
def detalhar_pedido(request, id):
    pedido = get_object_or_404(Pedido, id=id)
    return render(request, "dashboard/detalhar_pedido.html", {"pedido": pedido})


def voltar(request, pedido):
    """Volta para a cozinha ou para o detalhe, dependendo de onde veio o clique"""
    if request.POST.get("origem") == "cozinha":
        return redirect("dashboard:cozinha")
    return redirect("dashboard:detalhar-pedido", pedido.id)


@login_required
@permission_required("cardapio.change_pedido", raise_exception=True)
def avancar_pedido(request, id):
    pedido = get_object_or_404(Pedido, id=id)
    if request.method == "POST":
        if pedido.pode_avancar:
            pedido.avancar()
            messages.success(request, f"Pedido #{pedido.id}: {pedido.get_status_display()}.")
        else:
            messages.error(request, f"O pedido #{pedido.id} não pode mais avançar.")
    return voltar(request, pedido)


@login_required
@permission_required("cardapio.change_pedido", raise_exception=True)
def cancelar_pedido(request, id):
    pedido = get_object_or_404(Pedido, id=id)
    if request.method == "POST":
        if pedido.pode_ser_cancelado_por(request.user):
            pedido.cancelar()
            messages.success(request, f"Pedido #{pedido.id} cancelado.")
        else:
            messages.error(request, f"O pedido #{pedido.id} não pode mais ser cancelado.")
    return voltar(request, pedido)


# ---------- Produtos ----------

def mais_pedidos():
    """Os 5 produtos com maior quantidade vendida em pedidos entregues"""
    contagem = {}  # {produto: quantidade}
    for item in ItemPedido.objects.filter(pedido__status=Pedido.ENTREGUE):
        contagem[item.produto] = contagem.get(item.produto, 0) + item.quantidade
    # ordena pela quantidade (segundo elemento de cada par), da maior para a menor
    ranking = sorted(contagem.items(), key=lambda par: par[1], reverse=True)
    return ranking[:5]


@login_required
@permission_required("cardapio.change_produto", raise_exception=True)
def listar_produtos(request):
    produtos = Produto.objects.all().order_by("categoria__ordem", "nome")
    paginator = Paginator(produtos, 10)
    numero_da_pagina = request.GET.get("p")
    produtos_paginados = paginator.get_page(numero_da_pagina)
    context = {
        "produtos": produtos_paginados,
        "mais_pedidos": mais_pedidos(),
    }
    return render(request, "dashboard/produtos.html", context)


@login_required
@permission_required("cardapio.add_produto", raise_exception=True)
def criar_produto(request):
    if request.method == "POST":
        form = ProdutoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Produto criado com sucesso!")
            return redirect("dashboard:produtos")
    else:
        form = ProdutoForm()
    return render(request, "dashboard/form_produto.html", {"form": form})


@login_required
@permission_required("cardapio.change_produto", raise_exception=True)
def editar_produto(request, id):
    produto = get_object_or_404(Produto, id=id)
    if request.method == "POST":
        form = ProdutoForm(request.POST, request.FILES, instance=produto)
        if form.is_valid():
            form.save()
            messages.success(request, "Produto atualizado!")
            return redirect("dashboard:produtos")
    else:
        form = ProdutoForm(instance=produto)
    return render(request, "dashboard/form_produto.html", {"form": form, "produto": produto})


@login_required
@permission_required("cardapio.change_produto", raise_exception=True)
def alternar_disponibilidade(request, id):
    produto = get_object_or_404(Produto, id=id)
    if request.method == "POST":
        produto.disponivel = not produto.disponivel
        produto.save()
        if produto.disponivel:
            messages.success(request, f"{produto.nome} está disponível.")
        else:
            messages.warning(request, f"{produto.nome} está indisponível.")
    return redirect("dashboard:produtos")


@login_required
@permission_required("cardapio.delete_produto", raise_exception=True)
def remover_produto(request, id):
    produto = get_object_or_404(Produto, id=id)
    if request.method == "POST":
        # produtos já pedidos não podem ser removidos (on_delete=PROTECT no item)
        if ItemPedido.objects.filter(produto=produto).exists():
            messages.error(request, f"{produto.nome} já foi pedido e não pode ser removido. Marque-o como indisponível.")
        else:
            produto.delete()
            messages.success(request, "Produto removido com sucesso!")
        return redirect("dashboard:produtos")
    context = {
        "objeto": produto,
        "voltar": "dashboard:produtos",
    }
    return render(request, "dashboard/confirmar_remocao.html", context)


# ---------- Categorias ----------

@login_required
@permission_required("cardapio.change_categoria", raise_exception=True)
def listar_categorias(request):
    if request.method == "POST":
        form = CategoriaForm(request.POST)
        if form.is_valid():
            categoria = form.save(commit=False)
            # a nova categoria vai para o fim do cardápio
            categoria.ordem = Categoria.objects.count() + 1
            categoria.save()
            messages.success(request, "Categoria criada com sucesso!")
            return redirect("dashboard:categorias")
    else:
        form = CategoriaForm()
    categorias = Categoria.objects.all()
    return render(request, "dashboard/categorias.html", {"categorias": categorias, "form": form})


@login_required
@permission_required("cardapio.change_categoria", raise_exception=True)
def editar_categoria(request, id):
    categoria = get_object_or_404(Categoria, id=id)
    if request.method == "POST":
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, "Categoria renomeada!")
            return redirect("dashboard:categorias")
    else:
        form = CategoriaForm(instance=categoria)
    return render(request, "dashboard/form_categoria.html", {"form": form, "categoria": categoria})


@login_required
@permission_required("cardapio.change_categoria", raise_exception=True)
def mover_categoria(request, id, direcao):
    categoria = get_object_or_404(Categoria, id=id)
    if request.method == "POST":
        categorias = list(Categoria.objects.all())  # já vêm ordenadas pela ordem
        posicao = categorias.index(categoria)
        if direcao == "subir":
            nova_posicao = posicao - 1
        else:
            nova_posicao = posicao + 1
        if 0 <= nova_posicao < len(categorias):
            # troca a categoria de lugar com a vizinha
            categorias[posicao] = categorias[nova_posicao]
            categorias[nova_posicao] = categoria
            # renumera todas as categorias na nova ordem
            for numero, item in enumerate(categorias, start=1):
                item.ordem = numero
                item.save()
    return redirect("dashboard:categorias")


@login_required
@permission_required("cardapio.delete_categoria", raise_exception=True)
def remover_categoria(request, id):
    categoria = get_object_or_404(Categoria, id=id)
    if request.method == "POST":
        if Produto.objects.filter(categoria=categoria).exists():
            messages.error(request, f"A categoria {categoria.nome} tem produtos e não pode ser removida.")
        else:
            categoria.delete()
            messages.success(request, "Categoria removida com sucesso!")
        return redirect("dashboard:categorias")
    context = {
        "objeto": categoria,
        "voltar": "dashboard:categorias",
    }
    return render(request, "dashboard/confirmar_remocao.html", context)
