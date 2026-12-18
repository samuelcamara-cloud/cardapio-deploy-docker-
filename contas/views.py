from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CadastroForm, PerfilForm


def cadastro(request):
    if request.method == "POST":
        form = CadastroForm(request.POST)
        if form.is_valid():
            usuario = form.save(commit=False)
            # o e-mail também é usado como username
            usuario.username = usuario.email
            usuario.save()
            messages.success(request, "Conta criada com sucesso! Faça login para pedir.")
            return redirect("login")
    else:
        form = CadastroForm()
    return render(request, "registration/cadastro.html", {"form": form})


@login_required
def perfil(request):
    if request.method == "POST":
        form = PerfilForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Perfil atualizado!")
            return redirect("perfil")
    else:
        form = PerfilForm(instance=request.user)
    return render(request, "registration/perfil.html", {"form": form})
