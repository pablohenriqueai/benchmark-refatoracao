ESTOQUE_INICIAL = {"SKU1": 10, "SKU2": 0, "SKU3": 5, "SKU4": 100}
PRECOS = {"SKU1": 100.0, "SKU2": 50.0, "SKU3": 20.0, "SKU4": 5.0}
TAXA_IMPOSTO = 0.12
LIMITE_DESCONTO_QUANTIDADE = 10
DESCONTO_POR_SKU = {"SKU1": 0.10, "SKU3": 0.15}
DESCONTO_PADRAO = 0.05
CUPONS = {
    "BEMVINDO": lambda total: total * 0.9,
    "FRETE": lambda total: total + 15,
}

estoque = dict(ESTOQUE_INICIAL)


def resetar_estoque():
    estoque.clear()
    estoque.update(ESTOQUE_INICIAL)


def desconto_por_quantidade(sku, quantidade):
    if quantidade <= LIMITE_DESCONTO_QUANTIDADE:
        return 0.0
    return DESCONTO_POR_SKU.get(sku, DESCONTO_PADRAO)


def preco_unitario(sku, quantidade):
    return PRECOS[sku] * (1 - desconto_por_quantidade(sku, quantidade))


def validar_item(item):
    sku, quantidade = item["sku"], item["qtd"]
    if sku not in PRECOS:
        return f"sku desconhecido: {sku}"
    if quantidade <= 0:
        return f"quantidade invalida: {sku}"
    if estoque[sku] < quantidade:
        return f"estoque insuficiente: {sku}"
    return None


def subtotal_itens(itens):
    subtotal = 0.0
    erros = []
    for item in itens:
        erro = validar_item(item)
        if erro:
            erros.append(erro)
            continue
        sku, quantidade = item["sku"], item["qtd"]
        subtotal += preco_unitario(sku, quantidade) * quantidade
        estoque[sku] -= quantidade
    return subtotal, erros


def aplicar_cupom(total, cupom):
    if cupom is None:
        return total, None
    if cupom in CUPONS:
        return CUPONS[cupom](total), None
    return total, f"cupom invalido: {cupom}"


def processar(pedido, cupom=None):
    subtotal, erros = subtotal_itens(pedido["itens"])
    total, erro_cupom = aplicar_cupom(subtotal, cupom)
    if erro_cupom:
        erros.append(erro_cupom)
    return {"total": round(total * (1 + TAXA_IMPOSTO), 2), "erros": erros}
