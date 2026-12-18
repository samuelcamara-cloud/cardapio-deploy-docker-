# Cardápio Digital
Material de apoio da disciplina de **Programação de Aplicação Web (PWeb)** do IFRN - Campus São Paulo do Potengi.

Sistema de pedidos de uma lanchonete feito com Django e templates, usado como estudo de caso da disciplina.

## Informações
- Sistema de pedidos de uma lanchonete:
    - O visitante vê o cardápio, separado por categorias, e pode buscar produtos pelo nome;
    - O visitante pode criar uma conta;
    - O cliente logado monta o pedido na sacola, escolhe retirada ou mesa e envia o pedido;
    - O cliente acompanha o preparo (a página atualiza sozinha), cancela pedidos recebidos, avalia pedidos entregues e pode pedir de novo;
    - O administrador acompanha a cozinha, avança e cancela pedidos, consulta o histórico e gerencia produtos e categorias.
- Regras de negócio:
    - O pedido precisa de pelo menos um item e todos os produtos precisam estar disponíveis;
    - O preço do item é copiado do produto no momento do pedido (preço congelado);
    - O cliente só cancela em `recebido`; o administrador cancela em `recebido` ou `em preparo`;
    - Cada cliente tem no máximo 2 pedidos em aberto;
    - A avaliação só pode ser feita uma vez, pelo próprio cliente, em pedidos entregues.

## Implementação
- *Front-end* feito apenas com classes do [Bootstrap 5](https://getbootstrap.com/) e [Bootstrap Icons](https://icons.getbootstrap.com/), sem CSS próprio;
- *Back-end* seguindo os exemplos da documentação do Django e usando apenas FBVs (*Function Based Views*);
- Nomenclatura em português para facilitar a compreensão;
- Pastas de `templates` e `static` na raiz, com sub-pastas para cada *app*;
- 3 *apps*:
    - `cardapio`: models, cardápio, sacola e pedidos do cliente;
    - `contas`: usuário customizado (login pelo e-mail), cadastro e perfil;
    - `dashboard`: telas do administrador (cozinha, pedidos, produtos e categorias).
- Autenticação do Django, com permissões verificadas por `@permission_required`;
- *Forms* com [django-crispy-forms](https://github.com/django-crispy-forms/django-crispy-forms);
- A sacola fica na sessão (`request.session`) e a quantidade de itens aparece em todas as páginas por um *context processor*;
- As telas de acompanhamento do pedido e da cozinha são atualizadas a cada 15 segundos via AJAX (`fetch` + *partials*), em `static/js/atualizar.js`;
- Produtos sem imagem usam a imagem padrão `static/cardapio/placeholder/produto.png`.

## Rodando
- Clone o repositório;
- Dentro da pasta do repositório crie e ative um `venv`:
    - `python -m venv venv`
    - `source venv/bin/activate` (Linux/Mac) ou `venv\Scripts\activate` (Windows)
- Instale as dependências:
    - `pip install -r requirements.txt`
- Inicie o BD:
    - `python manage.py migrate`
- Carregue as *fixtures* (cardápio, usuários e pedidos de exemplo):
    - `python manage.py loaddata cardapio.json pedidos.json`
- Rode o servidor:
    - `python manage.py runserver`
- Acesse http://localhost:8000

### Usuários de teste
Todos com a senha `lanche2026`:

| Perfil | E-mail |
|--------|--------|
| Administrador | `admin@lanchonete.com` |
| Cliente | `maria@email.com` |
| Cliente | `joao@email.com` |

- Para criar outro administrador use `python manage.py createsuperuser`;
- O admin do Django fica em http://localhost:8000/admin/;
- A cozinha mostra só os pedidos do dia, então os pedidos de exemplo de 17/12/2026 só aparecem lá nessa data. Faça novos pedidos com os clientes para testar.

## Telas
| Tela | URL |
|------|-----|
| Cardápio | `/` |
| Detalhe do produto | `/produtos/<id>/` |
| Sacola | `/sacola/` |
| Meus pedidos | `/pedidos/` |
| Acompanhar pedido | `/pedidos/<id>/` |
| Avaliar | `/pedidos/<id>/avaliar/` |
| Cadastro / Login / Perfil | `/contas/cadastro/`, `/contas/login/`, `/contas/perfil/` |
| Alterar senha | `/contas/password_change/` |
| Cozinha | `/dashboard/` |
| Pedidos (admin) | `/dashboard/pedidos/` |
| Produtos (admin) | `/dashboard/produtos/` |
| Categorias (admin) | `/dashboard/categorias/` |

## Contribuições
- O objetivo do sistema é apenas educacional;
- O código tenta ser simples e usar apenas o conteúdo visto na disciplina;
- São bem vindas contribuições no sentido de:
    - Simplificar o código;
    - Atualizar recomendações da documentação;
    - Atualizar as boas práticas.
