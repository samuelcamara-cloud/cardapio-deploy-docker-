def sacola(request):
    """Disponibiliza a quantidade de itens da sacola em todos os templates"""
    sacola = request.session.get("sacola", {})
    quantidade = 0
    for qtd in sacola.values():
        quantidade += qtd
    return {"itens_na_sacola": quantidade}
