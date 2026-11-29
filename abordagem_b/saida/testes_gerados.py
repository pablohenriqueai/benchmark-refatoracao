import pytest
import refatorado_gerado as modulo

@pytest.fixture(autouse=True)
def setup_teardown():
    modulo.resetar_estoque()
    yield
    modulo.resetar_estoque()

def test_processar_sku1_quantidade_1():
    pedido = {"itens": [{"sku": "SKU1", "qtd": 1}]}
    resultado = modulo.processar(pedido)
    assert resultado["total"] == pytest.approx(112.00)
    assert resultado["erros"] == []

def test_processar_sku1_quantidade_5():
    pedido = {"itens": [{"sku": "SKU1", "qtd": 5}]}
    resultado = modulo.processar(pedido)
    assert resultado["total"] == pytest.approx(560.00)
    assert resultado["erros"] == []

def test_processar_sku1_quantidade_15():
    pedido = {"itens": [{"sku": "SKU1", "qtd": 15}]}
    resultado = modulo.processar(pedido)
    assert resultado["total"] == pytest.approx(0.00)
    assert resultado["erros"] == ["estoque insuficiente: SKU1"]

def test_processar_sku3_quantidade_15():
    pedido = {"itens": [{"sku": "SKU3", "qtd": 15}]}
    resultado = modulo.processar(pedido)
    assert resultado["total"] == pytest.approx(0.00)
    assert resultado["erros"] == ["estoque insuficiente: SKU3"]

def test_processar_sku2_quantidade_2():
    pedido = {"itens": [{"sku": "SKU2", "qtd": 2}]}
    resultado = modulo.processar(pedido)
    assert resultado["total"] == pytest.approx(0.00)
    assert resultado["erros"] == ["estoque insuficiente: SKU2"]

def test_processar_sku4_quantidade_15():
    pedido = {"itens": [{"sku": "SKU4", "qtd": 15}]}
    resultado = modulo.processar(pedido)
    assert resultado["total"] == pytest.approx(79.80)
    assert resultado["erros"] == []

def test_processar_sku1_quantidade_1_cupom_bemvindo():
    pedido = {"itens": [{"sku": "SKU1", "qtd": 1}]}
    resultado = modulo.processar(pedido, cupom="BEMVINDO")
    assert resultado["total"] == pytest.approx(100.80)
    assert resultado["erros"] == []

def test_processar_sku1_quantidade_1_cupom_frete():
    pedido = {"itens": [{"sku": "SKU1", "qtd": 1}]}
    resultado = modulo.processar(pedido, cupom="FRETE")
    assert resultado["total"] == pytest.approx(128.80)
    assert resultado["erros"] == []

def test_processar_sku1_quantidade_1_cupom_desconhecido():
    pedido = {"itens": [{"sku": "SKU1", "qtd": 1}]}
    resultado = modulo.processar(pedido, cupom="DESCONHECIDO")
    assert resultado["total"] == pytest.approx(112.00)
    assert resultado["erros"] == ["cupom invalido: DESCONHECIDO"]

def test_processar_sku1_quantidade_5_sku2_quantidade_2():
    pedido = {"itens": [{"sku": "SKU1", "qtd": 5}, {"sku": "SKU2", "qtd": 2}]}
    resultado = modulo.processar(pedido)
    assert resultado["total"] == pytest.approx(560.00)
    assert resultado["erros"] == ["estoque insuficiente: SKU2"]
