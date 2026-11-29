import pytest

import processador_pedidos as pp


@pytest.fixture(autouse=True)
def estoque_limpo():
    pp.resetar_estoque()
    yield


def test_sem_desconto_ate_dez_unidades():
    assert pp.desconto_por_quantidade("SKU4", 10) == 0.0


def test_desconto_sku1_acima_de_dez_unidades():
    assert pp.desconto_por_quantidade("SKU1", 11) == 0.10


def test_desconto_sku3_acima_de_dez_unidades():
    assert pp.desconto_por_quantidade("SKU3", 11) == 0.15


def test_desconto_padrao_para_outros_skus():
    assert pp.desconto_por_quantidade("SKU4", 11) == 0.05


def test_preco_unitario_com_desconto():
    assert pp.preco_unitario("SKU1", 11) == pytest.approx(90.0)


@pytest.mark.parametrize(
    "item, erro",
    [
        ({"sku": "SKU9", "qtd": 1}, "sku desconhecido: SKU9"),
        ({"sku": "SKU4", "qtd": 0}, "quantidade invalida: SKU4"),
        ({"sku": "SKU4", "qtd": -1}, "quantidade invalida: SKU4"),
        ({"sku": "SKU2", "qtd": 1}, "estoque insuficiente: SKU2"),
    ],
)
def test_validar_item_gera_erro(item, erro):
    assert pp.validar_item(item) == erro


def test_validar_item_valido_no_limite_do_estoque():
    assert pp.validar_item({"sku": "SKU3", "qtd": 5}) is None


def test_aplicar_cupom_ausente():
    assert pp.aplicar_cupom(100.0, None) == (100.0, None)


def test_aplicar_cupom_bemvindo():
    assert pp.aplicar_cupom(100.0, "BEMVINDO") == (90.0, None)


def test_aplicar_cupom_frete():
    assert pp.aplicar_cupom(100.0, "FRETE") == (115.0, None)


def test_aplicar_cupom_invalido():
    assert pp.aplicar_cupom(100.0, "XYZ") == (100.0, "cupom invalido: XYZ")


def test_imposto_e_arredondamento():
    r = pp.processar({"itens": [{"sku": "SKU4", "qtd": 1}]})
    assert r["total"] == 5.6


def test_processar_atualiza_estoque():
    pp.processar({"itens": [{"sku": "SKU1", "qtd": 2}]})
    assert pp.estoque["SKU1"] == 8


def test_processar_nao_altera_estoque_com_erro():
    pp.processar({"itens": [{"sku": "SKU2", "qtd": 1}]})
    assert pp.estoque["SKU2"] == 0
