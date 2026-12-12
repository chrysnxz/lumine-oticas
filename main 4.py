import flet as ft
import json
from pathlib import Path
from datetime import datetime

# =====================================================
# LUMINE - OTICA & EYEWEAR
# =====================================================

PASTA_DADOS = Path("data")
ARQUIVO_PRODUTOS = PASTA_DADOS / "produtos.json"
ARQUIVO_PEDIDOS = PASTA_DADOS / "pedidos.json"

PASTA_DADOS.mkdir(exist_ok=True)

# PALETA DE CORES
AZUL = "#174A83"
AZUL_ESCURO = "#102F55"
AZUL_MEDIO = "#3979B9"
AZUL_CLARO = "#EAF3FC"
FUNDO = "#F4F8FD"
BRANCO = "#FFFFFF"
TEXTO = "#18324F"
CINZA = "#71839A"
BORDA = "#DCE8F5"

CATEGORIAS = [
    "Óculos de sol",
    "Óculos de grau",
    "Acessórios"
]

# =====================================================
# SEIS PRODUTOS INICIAIS
# =====================================================

PRODUTOS_INICIAIS = [
    {
        "id": 1,
        "nome": "Solar Rio",
        "categoria": "Óculos de sol",
        "preco": 189.90,
        "estoque": 10,
        "descricao": "Óculos de sol preto com design moderno."
    },
    {
        "id": 2,
        "nome": "Classic Black",
        "categoria": "Óculos de grau",
        "preco": 249.90,
        "estoque": 8,
        "descricao": "Armação preta clássica e sofisticada."
    },
    {
        "id": 3,
        "nome": "Vision Clear",
        "categoria": "Óculos de grau",
        "preco": 219.90,
        "estoque": 12,
        "descricao": "Armação transparente com estilo minimalista."
    },
    {
        "id": 4,
        "nome": "Case Premium",
        "categoria": "Acessórios",
        "preco": 39.90,
        "estoque": 20,
        "descricao": "Estojo rígido para proteger seus óculos."
    },
    {
        "id": 5,
        "nome": "Flanela Premium",
        "categoria": "Acessórios",
        "preco": 14.90,
        "estoque": 30,
        "descricao": "Flanela de microfibra para limpeza das lentes."
    },
    {
        "id": 6,
        "nome": "Golden Chain",
        "categoria": "Acessórios",
        "preco": 34.90,
        "estoque": 12,
        "descricao": "Corrente dourada decorativa para óculos."
    }
]

# =====================================================
# FUNÇÕES JSON
# =====================================================

def carregar_json(arquivo, padrao):
    if not arquivo.exists():
        return [item.copy() for item in padrao]

    try:
        with arquivo.open("r", encoding="utf-8") as f:
            dados = json.load(f)

        if isinstance(dados, list):
            return dados

    except (json.JSONDecodeError, OSError):
        pass

    return [item.copy() for item in padrao]


def salvar_json(arquivo, dados):
    with arquivo.open("w", encoding="utf-8") as f:
        json.dump(
            dados,
            f,
            indent=4,
            ensure_ascii=False
        )


produtos = carregar_json(
    ARQUIVO_PRODUTOS,
    PRODUTOS_INICIAIS
)

pedidos = carregar_json(
    ARQUIVO_PEDIDOS,
    []
)

# Garante os seis produtos na primeira execução
if not produtos:
    produtos = [p.copy() for p in PRODUTOS_INICIAIS]
    salvar_json(ARQUIVO_PRODUTOS, produtos)

if not ARQUIVO_PEDIDOS.exists():
    salvar_json(ARQUIVO_PEDIDOS, pedidos)


# =====================================================
# APLICATIVO
# =====================================================

def main(page: ft.Page):

    page.title = "LUMINE | Ótica & Eyewear"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = FUNDO
    page.padding = 0
    page.scroll = ft.ScrollMode.AUTO

    carrinho = []

    # =================================================
    # FUNÇÕES GERAIS
    # =================================================

    def dinheiro(valor):
        return "R$ " + f"{valor:.2f}".replace(".", ",")

    def buscar_produto(produto_id):
        return next(
            (p for p in produtos if p["id"] == produto_id),
            None
        )

    def avisar(mensagem):
        mensagem_status.value = mensagem
        page.update()

    def calcular_total():
        total = 0

        for item in carrinho:
            produto = buscar_produto(item["id"])

            if produto:
                total += produto["preco"] * item["quantidade"]

        return total

    # =================================================
    # MENSAGEM DE STATUS
    # =================================================

    mensagem_status = ft.Text(
        "",
        size=12,
        color=AZUL_MEDIO,
        text_align=ft.TextAlign.CENTER
    )

    # =================================================
    # CABEÇALHO
    # =================================================

    cabecalho = ft.Container(
        width=float("inf"),
        bgcolor=AZUL_ESCURO,
        padding=22,
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=5,
            controls=[
                ft.Icon(
                    ft.Icons.REMOVE_RED_EYE,
                    color="#C6E0FF",
                    size=30
                ),
                ft.Text(
                    "LUMINE",
                    size=35,
                    weight=ft.FontWeight.BOLD,
                    color=BRANCO
                ),
                ft.Text(
                    "ÓTICA & EYEWEAR",
                    size=12,
                    weight=ft.FontWeight.BOLD,
                    color="#C6E0FF"
                ),
                ft.Text(
                    "SEU OLHAR, SUA LUZ.",
                    size=12,
                    italic=True,
                    color=BRANCO
                )
            ]
        )
    )

    # =================================================
    # ÁREA DE CONTEÚDO
    # =================================================

    area_conteudo = ft.Container(
        width=1100,
        alignment=ft.Alignment.CENTER
    )

    # =================================================
    # PESQUISA
    # =================================================

    campo_busca = ft.TextField(
        label="Pesquisar produto",
        hint_text="Digite o nome do produto...",
        prefix_icon=ft.Icons.SEARCH,
        width=350,
        height=55,
        border_radius=12,
        bgcolor=BRANCO,
        text_size=13
    )

    filtro_categoria = ft.Dropdown(
        label="Categoria",
        value="Todas",
        width=230,
        border_radius=12,
        options=[
            ft.DropdownOption(
                key="Todas",
                text="Todas"
            ),
            *[
                ft.DropdownOption(key=c, text=c)
                for c in CATEGORIAS
            ]
        ]
    )

    # =================================================
    # CATÁLOGO
    # =================================================

    def criar_card(produto):

        produto_id = produto["id"]

        return ft.Container(
            width=235,
            bgcolor=BRANCO,
            padding=16,
            border_radius=16,
            border=ft.Border.all(1, BORDA),
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
                controls=[

                    ft.Container(
                        width=200,
                        height=125,
                        bgcolor=AZUL_CLARO,
                        border_radius=12,
                        alignment=ft.Alignment.CENTER,
                        content=ft.Icon(
                            ft.Icons.REMOVE_RED_EYE,
                            size=50,
                            color=AZUL_MEDIO
                        )
                    ),

                    ft.Text(
                        produto["categoria"].upper(),
                        size=10,
                        color=AZUL_MEDIO,
                        weight=ft.FontWeight.BOLD,
                        text_align=ft.TextAlign.CENTER
                    ),

                    ft.Text(
                        produto["nome"],
                        size=17,
                        color=AZUL_ESCURO,
                        weight=ft.FontWeight.BOLD,
                        text_align=ft.TextAlign.CENTER
                    ),

                    ft.Text(
                        produto["descricao"],
                        size=11,
                        color=CINZA,
                        text_align=ft.TextAlign.CENTER
                    ),

                    ft.Text(
                        dinheiro(produto["preco"]),
                        size=20,
                        color=AZUL,
                        weight=ft.FontWeight.BOLD
                    ),

                    ft.Container(
                        bgcolor=AZUL_CLARO,
                        padding=8,
                        border_radius=20,
                        content=ft.Text(
                            f"Estoque: {produto['estoque']} unidades",
                            size=10,
                            color=AZUL
                        )
                    ),

                    ft.Button(
                        content="Adicionar ao carrinho",
                        icon=ft.Icons.ADD_SHOPPING_CART,
                        width=200,
                        bgcolor=AZUL,
                        color=BRANCO,
                        on_click=lambda e, pid=produto_id:
                            adicionar_carrinho(pid)
                    )
                ]
            )
        )

    def renderizar_loja():

        termo = (
            campo_busca.value or ""
        ).lower().strip()

        categoria = filtro_categoria.value or "Todas"

        encontrados = []

        for produto in produtos:

            nome = produto["nome"].lower()
            descricao = produto["descricao"].lower()

            corresponde_nome = (
                termo in nome or termo in descricao
            )

            corresponde_categoria = (
                categoria == "Todas"
                or produto["categoria"] == categoria
            )

            if corresponde_nome and corresponde_categoria:
                encontrados.append(produto)

        cards = [
            criar_card(p)
            for p in encontrados
        ]

        if not cards:
            cards = [
                ft.Text(
                    "Nenhum produto encontrado.",
                    color=CINZA,
                    size=14
                )
            ]

        return ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=20,
            controls=[

                # BANNER
                ft.Container(
                    width=1000,
                    bgcolor=AZUL_CLARO,
                    padding=28,
                    border_radius=18,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                        controls=[
                            ft.Text(
                                "Bem-vindo à LUMINE",
                                size=26,
                                weight=ft.FontWeight.BOLD,
                                color=AZUL_ESCURO,
                                text_align=ft.TextAlign.CENTER
                            ),
                            ft.Text(
                                "Encontre o modelo ideal para o seu estilo.",
                                size=13,
                                color=TEXTO,
                                text_align=ft.TextAlign.CENTER
                            ),
                            ft.Text(
                                "Elegância, qualidade e personalidade.",
                                size=12,
                                color=AZUL_MEDIO,
                                text_align=ft.TextAlign.CENTER
                            )
                        ]
                    )
                ),

                ft.Text(
                    "NOSSA COLEÇÃO",
                    size=23,
                    weight=ft.FontWeight.BOLD,
                    color=AZUL_ESCURO
                ),

                # BARRA DE PESQUISA
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    wrap=True,
                    spacing=12,
                    controls=[
                        campo_busca,
                        filtro_categoria
                    ]
                ),

                ft.Button(
                    content="Pesquisar produtos",
                    icon=ft.Icons.SEARCH,
                    bgcolor=AZUL,
                    color=BRANCO,
                    on_click=lambda e: mostrar_pagina("loja")
                ),

                ft.Divider(color=BORDA),

                ft.Text(
                    f"{len(encontrados)} produtos encontrados",
                    size=12,
                    color=CINZA
                ),

                # PRODUTOS HORIZONTAIS
                ft.Row(
                    controls=cards,
                    alignment=ft.MainAxisAlignment.CENTER,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                    wrap=True,
                    spacing=18,
                    run_spacing=18
                )
            ]
        )

    # =================================================
    # CARRINHO
    # =================================================

    def adicionar_carrinho(produto_id):

        produto = buscar_produto(produto_id)

        if produto is None:
            avisar("Produto não encontrado.")
            return

        item = next(
            (i for i in carrinho if i["id"] == produto_id),
            None
        )

        quantidade = item["quantidade"] if item else 0

        if quantidade >= produto["estoque"]:
            avisar("Estoque insuficiente.")
            return

        if item:
            item["quantidade"] += 1

        else:
            carrinho.append({
                "id": produto_id,
                "quantidade": 1
            })

        mostrar_pagina("loja")
        avisar("Produto adicionado ao carrinho!")

    def alterar_quantidade(produto_id, variacao):

        item = next(
            (i for i in carrinho if i["id"] == produto_id),
            None
        )

        produto = buscar_produto(produto_id)

        if item is None or produto is None:
            return

        nova_quantidade = item["quantidade"] + variacao

        if nova_quantidade <= 0:
            carrinho.remove(item)

        elif nova_quantidade <= produto["estoque"]:
            item["quantidade"] = nova_quantidade

        else:
            avisar("Quantidade maior que o estoque.")
            return

        mostrar_pagina("carrinho")

    def renderizar_carrinho():

        itens_tela = []

        for item in carrinho:

            produto = buscar_produto(item["id"])

            if produto is None:
                continue

            produto_id = produto["id"]

            itens_tela.append(
                ft.Container(
                    width=850,
                    bgcolor=BRANCO,
                    padding=15,
                    border_radius=12,
                    border=ft.Border.all(1, BORDA),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(
                                spacing=5,
                                controls=[
                                    ft.Text(
                                        produto["nome"],
                                        weight=ft.FontWeight.BOLD,
                                        color=AZUL_ESCURO
                                    ),
                                    ft.Text(
                                        dinheiro(produto["preco"]),
                                        color=AZUL_MEDIO
                                    )
                                ],
                                expand=True
                            ),

                            ft.Row(
                                spacing=5,
                                controls=[
                                    ft.IconButton(
                                        icon=ft.Icons.REMOVE_CIRCLE_OUTLINE,
                                        icon_color=AZUL,
                                        on_click=lambda e, pid=produto_id:
                                            alterar_quantidade(pid, -1)
                                    ),

                                    ft.Text(
                                        str(item["quantidade"]),
                                        color=TEXTO,
                                        weight=ft.FontWeight.BOLD
                                    ),

                                    ft.IconButton(
                                        icon=ft.Icons.ADD_CIRCLE_OUTLINE,
                                        icon_color=AZUL,
                                        on_click=lambda e, pid=produto_id:
                                            alterar_quantidade(pid, 1)
                                    )
                                ]
                            )
                        ]
                    )
                )
            )

        if not itens_tela:
            itens_tela.append(
                ft.Text(
                    "Seu carrinho está vazio.",
                    color=CINZA
                )
            )

        return ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=16,
            controls=[
                ft.Text(
                    "MEU CARRINHO",
                    size=24,
                    weight=ft.FontWeight.BOLD,
                    color=AZUL_ESCURO
                ),

                *itens_tela,

                ft.Container(
                    width=850,
                    bgcolor=AZUL_CLARO,
                    padding=18,
                    border_radius=13,
                    content=ft.Text(
                        f"TOTAL: {dinheiro(calcular_total())}",
                        size=22,
                        weight=ft.FontWeight.BOLD,
                        color=AZUL_ESCURO,
                        text_align=ft.TextAlign.CENTER
                    )
                ),

                ft.Button(
                    content="Finalizar pedido",
                    icon=ft.Icons.CHECK_CIRCLE,
                    bgcolor=AZUL,
                    color=BRANCO,
                    on_click=finalizar_compra
                ),

                ft.Text(
                    "Finalização demonstrativa. Não realiza pagamentos reais.",
                    size=11,
                    color=CINZA
                )
            ]
        )

    # =================================================
    # FINALIZAR PEDIDO
    # =================================================

    def finalizar_compra(e):

        if not carrinho:
            avisar("Seu carrinho está vazio.")
            return

        for item in carrinho:

            produto = buscar_produto(item["id"])

            if produto is None:
                avisar("Produto não encontrado.")
                return

            if produto["estoque"] < item["quantidade"]:
                avisar("Estoque insuficiente. Revise o carrinho.")
                return

        numero_pedido = max(
            [p.get("numero", 0) for p in pedidos],
            default=0
        ) + 1

        novo_pedido = {
            "numero": numero_pedido,
            "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
            "itens": [],
            "total": calcular_total(),
            "status": "Recebido"
        }

        for item in carrinho:

            produto = buscar_produto(item["id"])

            novo_pedido["itens"].append({
                "produto": produto["nome"],
                "quantidade": item["quantidade"],
                "preco_unitario": produto["preco"]
            })

            produto["estoque"] -= item["quantidade"]

        pedidos.append(novo_pedido)

        salvar_json(ARQUIVO_PRODUTOS, produtos)
        salvar_json(ARQUIVO_PEDIDOS, pedidos)

        carrinho.clear()

        mostrar_pagina("carrinho")
        avisar("Pedido registrado com sucesso!")

    # =================================================
    # GESTÃO DE PRODUTOS
    # =================================================

    campo_nome = ft.TextField(
        label="Nome do produto",
        width=400
    )

    campo_preco = ft.TextField(
        label="Preço (ex.: 199.90)",
        width=190
    )

    campo_estoque = ft.TextField(
        label="Quantidade em estoque",
        width=190
    )

    campo_descricao = ft.TextField(
        label="Descrição do produto",
        multiline=True,
        min_lines=2,
        max_lines=3,
        width=400
    )

    categoria_nova = ft.Dropdown(
        label="Categoria",
        value="Óculos de sol",
        width=400,
        options=[
            ft.DropdownOption(key=c, text=c)
            for c in CATEGORIAS
        ]
    )

    def cadastrar_produto(e):

        nome = (campo_nome.value or "").strip()
        descricao = (campo_descricao.value or "").strip()

        try:
            preco = float(
                (campo_preco.value or "").replace(",", ".")
            )

            estoque = int(campo_estoque.value)

        except (ValueError, TypeError):
            avisar("Informe um preço e estoque válidos.")
            return

        if not nome or not descricao:
            avisar("Preencha todos os campos.")
            return

        if preco <= 0 or estoque < 0:
            avisar("Preço ou estoque inválido.")
            return

        novo_id = max(
            [p["id"] for p in produtos],
            default=0
        ) + 1

        produtos.append({
            "id": novo_id,
            "nome": nome,
            "categoria": categoria_nova.value,
            "preco": preco,
            "estoque": estoque,
            "descricao": descricao
        })

        salvar_json(ARQUIVO_PRODUTOS, produtos)

        campo_nome.value = ""
        campo_preco.value = ""
        campo_estoque.value = ""
        campo_descricao.value = ""

        mostrar_pagina("gestao")
        avisar("Produto cadastrado com sucesso!")

    def excluir_produto(produto_id):

        produto = buscar_produto(produto_id)

        if produto is None:
            return

        produtos.remove(produto)

        carrinho[:] = [
            item for item in carrinho
            if item["id"] != produto_id
        ]

        salvar_json(ARQUIVO_PRODUTOS, produtos)

        mostrar_pagina("gestao")
        avisar("Produto removido com sucesso!")

    def renderizar_gestao():

        lista = []

        for produto in produtos:

            produto_id = produto["id"]

            lista.append(
                ft.Container(
                    width=850,
                    bgcolor=BRANCO,
                    padding=15,
                    border_radius=12,
                    border=ft.Border.all(1, BORDA),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                spacing=5,
                                controls=[
                                    ft.Text(
                                        produto["nome"],
                                        weight=ft.FontWeight.BOLD,
                                        color=AZUL_ESCURO
                                    ),
                                    ft.Text(
                                        produto["categoria"],
                                        size=11,
                                        color=AZUL_MEDIO
                                    ),
                                    ft.Text(
                                        f"Preço: {dinheiro(produto['preco'])}",
                                        size=12
                                    ),
                                    ft.Text(
                                        f"Estoque: {produto['estoque']}",
                                        size=12
                                    )
                                ],
                                expand=True
                            ),

                            ft.IconButton(
                                icon=ft.Icons.DELETE_OUTLINE,
                                icon_color="#D34C5A",
                                tooltip="Excluir produto",
                                on_click=lambda e, pid=produto_id:
                                    excluir_produto(pid)
                            )
                        ]
                    )
                )
            )

        if not lista:
            lista.append(
                ft.Text(
                    "Nenhum produto cadastrado.",
                    color=CINZA
                )
            )

        return ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=15,
            controls=[
                ft.Text(
                    "GESTÃO DE PRODUTOS",
                    size=23,
                    weight=ft.FontWeight.BOLD,
                    color=AZUL_ESCURO
                ),

                ft.Text(
                    "Cadastre e organize os produtos da LUMINE.",
                    color=CINZA,
                    size=12
                ),

                ft.Container(
                    width=850,
                    bgcolor=BRANCO,
                    border=ft.Border.all(1, BORDA),
                    border_radius=15,
                    padding=20,
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=12,
                        controls=[
                            ft.Text(
                                "CADASTRAR NOVO PRODUTO",
                                color=AZUL,
                                weight=ft.FontWeight.BOLD
                            ),

                            campo_nome,
                            categoria_nova,

                            ft.Row(
                                alignment=ft.MainAxisAlignment.CENTER,
                                wrap=True,
                                controls=[
                                    campo_preco,
                                    campo_estoque
                                ]
                            ),

                            campo_descricao,

                            ft.Button(
                                content="Cadastrar produto",
                                icon=ft.Icons.ADD,
                                bgcolor=AZUL,
                                color=BRANCO,
                                on_click=cadastrar_produto
                            )
                        ]
                    )
                ),

                ft.Divider(color=BORDA),

                ft.Text(
                    "PRODUTOS CADASTRADOS",
                    weight=ft.FontWeight.BOLD,
                    color=AZUL_ESCURO
                ),

                *lista
            ]
        )

    # =================================================
    # HISTÓRICO DE PEDIDOS
    # =================================================

    def renderizar_pedidos():

        lista = []

        for pedido in reversed(pedidos):

            descricao_itens = []

            for item in pedido["itens"]:
                descricao_itens.append(
                    f"{item['produto']} "
                    f"(quantidade: {item['quantidade']})"
                )

            lista.append(
                ft.Container(
                    width=850,
                    bgcolor=BRANCO,
                    padding=17,
                    border_radius=13,
                    border=ft.Border.all(1, BORDA),
                    content=ft.Column(
                        spacing=7,
                        controls=[
                            ft.Text(
                                f"PEDIDO #{pedido['numero']}",
                                weight=ft.FontWeight.BOLD,
                                size=17,
                                color=AZUL_ESCURO
                            ),

                            ft.Text(
                                f"Data: {pedido['data']}",
                                color=CINZA,
                                size=12
                            ),

                            ft.Text(
                                "Produtos: " + ", ".join(descricao_itens),
                                size=12,
                                color=TEXTO
                            ),

                            ft.Text(
                                f"Total: {dinheiro(pedido['total'])}",
                                color=AZUL,
                                weight=ft.FontWeight.BOLD
                            ),

                            ft.Text(
                                f"Status: {pedido['status']}",
                                color=AZUL_MEDIO,
                                size=12
                            )
                        ]
                    )
                )
            )

        if not lista:
            lista.append(
                ft.Text(
                    "Nenhum pedido registrado até o momento.",
                    color=CINZA
                )
            )

        return ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=15,
            controls=[
                ft.Text(
                    "HISTÓRICO DE PEDIDOS",
                    size=23,
                    weight=ft.FontWeight.BOLD,
                    color=AZUL_ESCURO
                ),

                ft.Text(
                    "Acompanhe os pedidos registrados na loja.",
                    color=CINZA,
                    size=12
                ),

                *lista
            ]
        )

    # =================================================
    # NAVEGAÇÃO
    # =================================================

    def mostrar_pagina(nome):

        if nome == "loja":
            area_conteudo.content = renderizar_loja()

        elif nome == "carrinho":
            area_conteudo.content = renderizar_carrinho()

        elif nome == "gestao":
            area_conteudo.content = renderizar_gestao()

        elif nome == "pedidos":
            area_conteudo.content = renderizar_pedidos()

        page.update()

    # =================================================
    # MENU HORIZONTAL
    # =================================================

    menu = ft.Container(
        bgcolor=BRANCO,
        padding=12,
        border_radius=14,
        border=ft.Border.all(1, BORDA),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            wrap=True,
            spacing=10,
            controls=[

                ft.Button(
                    content="Loja",
                    icon=ft.Icons.STORE,
                    bgcolor=AZUL,
                    color=BRANCO,
                    on_click=lambda e: mostrar_pagina("loja")
                ),

                ft.Button(
                    content="Carrinho",
                    icon=ft.Icons.SHOPPING_CART,
                    bgcolor=AZUL,
                    color=BRANCO,
                    on_click=lambda e: mostrar_pagina("carrinho")
                ),

                ft.Button(
                    content="Gestão",
                    icon=ft.Icons.INVENTORY_2,
                    bgcolor=AZUL,
                    color=BRANCO,
                    on_click=lambda e: mostrar_pagina("gestao")
                ),

                ft.Button(
                    content="Pedidos",
                    icon=ft.Icons.RECEIPT_LONG,
                    bgcolor=AZUL,
                    color=BRANCO,
                    on_click=lambda e: mostrar_pagina("pedidos")
                )
            ]
        )
    )

    # =================================================
    # RODAPÉ
    # =================================================

    rodape = ft.Container(
        width=float("inf"),
        bgcolor=AZUL_ESCURO,
        padding=20,
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=5,
            controls=[
                ft.Text(
                    "LUMINE",
                    size=20,
                    weight=ft.FontWeight.BOLD,
                    color=BRANCO
                ),

                ft.Text(
                    "Elegância em cada detalhe.",
                    size=12,
                    color="#C6E0FF"
                ),

                ft.Text(
                    "LUMINE | ÓTICA & EYEWEAR © 2026",
                    size=10,
                    color="#C6E0FF"
                )
            ]
        )
    )

    # =================================================
    # MONTAGEM DA PÁGINA
    # =================================================

    page.add(
        ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=0,
            controls=[

                cabecalho,

                ft.Container(
                    width=1100,
                    padding=ft.Padding.symmetric(
                        horizontal=20,
                        vertical=18
                    ),
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=15,
                        controls=[
                            menu,
                            mensagem_status,
                            area_conteudo
                        ]
                    )
                ),

                rodape
            ]
        )
    )

    mostrar_pagina("loja")


# =====================================================
# EXECUÇÃO
# =====================================================

if __name__ == "__main__":
    ft.run(main)