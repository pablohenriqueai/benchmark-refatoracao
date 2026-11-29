ESTOQUE_INICIAL = {"SKU1": 10, "SKU2": 0, "SKU3": 5, "SKU4": 100}
ESTOQUE = ESTOQUE_INICIAL.copy()
PRECOS = {"SKU1": 100.0, "SKU2": 50.0, "SKU3": 20.0, "SKU4": 5.0}
CUPONS = {
    "BEMVINDO": lambda total: total * 0.9,
    "FRETE": lambda total: total + 15
}

def aplicar_descontos(sku, qtd, preco):
    if qtd > 10:
        if sku == "SKU1":
            return preco * 0.9
        elif sku == "SKU3":
            return preco * 0.85
        else:
            return preco * 0.95
    return preco

def aplicar_cupom(cupom, total):
    if cupom in CUPONS:
        return CUPONS[cupom](total)
    return total

def processar(pedido, cupom=None, senha=None):
    total = 0
    erros = []
    itens = pedido["itens"]
    for i in range(len(itens)):
        it = itens[i]
        if it["sku"] in ESTOQUE:
            if ESTOQUE[it["sku"]] >= it["qtd"]:
                preco = PRECOS[it["sku"]]
                preco = aplicar_descontos(it["sku"], it["qtd"], preco)
                total += preco * it["qtd"]
                ESTOQUE[it["sku"]] -= it["qtd"]
            else:
                erros.append(f"estoque insuficiente: {it['sku']}")
        else:
            erros.append(f"sku desconhecido: {it['sku']}")
    if cupom is not None:
        total = aplicar_cupom(cupom, total)
    if senha is not None:
        if senha != ADMIN_SENHA:
            erros.append("senha invalida")
    imposto = total * 0.12
    return {"total": round(total + imposto, 2), "erros": erros}

def resetar_estoque():
    global ESTOQUE
    ESTOQUE = ESTOQUE_INICIAL.copy()
