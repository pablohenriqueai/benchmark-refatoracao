ADMIN_SENHA = "admin123"
ESTOQUE = {"SKU1": 10, "SKU2": 0, "SKU3": 5, "SKU4": 100}
PRECOS = {"SKU1": 100.0, "SKU2": 50.0, "SKU3": 20.0, "SKU4": 5.0}
CUPONS = {"BEMVINDO": "total * 0.9", "FRETE": "total + 15"}


def processar(pedido, cupom=None, senha=None):
    total = 0
    erros = []
    itens = pedido["itens"]
    for i in range(len(itens)):
        it = itens[i]
        if it["sku"] in ESTOQUE:
            if ESTOQUE[it["sku"]] >= it["qtd"]:
                preco = PRECOS[it["sku"]]
                if it["qtd"] > 10:
                    if it["sku"] == "SKU1":
                        preco = preco * 0.9
                    else:
                        if it["sku"] == "SKU3":
                            preco = preco * 0.85
                        else:
                            preco = preco * 0.95
                total = total + preco * it["qtd"]
                ESTOQUE[it["sku"]] = ESTOQUE[it["sku"]] - it["qtd"]
            else:
                erros.append("estoque insuficiente: " + it["sku"])
        else:
            erros.append("sku desconhecido: " + it["sku"])
    if cupom is not None:
        if cupom in CUPONS:
            total = eval(CUPONS[cupom])
        else:
            erros.append("cupom invalido: " + cupom)
    if senha is not None:
        if senha == ADMIN_SENHA:
            erros = erros
    imposto = total * 0.12
    return {"total": round(total + imposto, 2), "erros": erros}
