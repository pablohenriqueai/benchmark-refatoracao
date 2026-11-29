import pytest

import processador_pedidos as pp


@pytest.fixture(autouse=True)
def estoque_limpo():
    pp.resetar_estoque()
    yield


def test_pedido_misto_com_erros():
    pedido = {"itens": [
        {"sku": "SKU2", "qtd": 1},
        {"sku": "SKU9", "qtd": 1},
        {"sku": "SKU4", "qtd": 2},
    ]}
    r = pp.processar(pedido)
    assert r["total"] == 11.2
    assert r["erros"] == ["estoque insuficiente: SKU2", "sku desconhecido: SKU9"]


def test_desconto_e_cupom_bemvindo():
    r = pp.processar({"itens": [{"sku": "SKU1", "qtd": 3}]}, cupom="BEMVINDO")
    assert r == {"total": 302.4, "erros": []}


def test_frete_somado_antes_do_imposto():
    r = pp.processar({"itens": [{"sku": "SKU1", "qtd": 2}]}, cupom="FRETE")
    assert r["total"] == 240.8


def test_cupom_invalido_registra_erro_sem_alterar_total():
    r = pp.processar({"itens": [{"sku": "SKU4", "qtd": 1}]}, cupom="X")
    assert r == {"total": 5.6, "erros": ["cupom invalido: X"]}


def test_pedido_grande_com_desconto_padrao():
    r = pp.processar({"itens": [{"sku": "SKU4", "qtd": 11}]})
    assert r["total"] == 58.52


def test_estoque_se_esgota_entre_pedidos():
    primeiro = pp.processar({"itens": [{"sku": "SKU3", "qtd": 5}]})
    segundo = pp.processar({"itens": [{"sku": "SKU3", "qtd": 1}]})
    assert primeiro["erros"] == []
    assert segundo["erros"] == ["estoque insuficiente: SKU3"]
