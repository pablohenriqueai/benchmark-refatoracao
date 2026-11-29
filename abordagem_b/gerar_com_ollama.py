
import ast
import json
import pathlib
import time
import urllib.request
import urllib.error

RAIZ = pathlib.Path(__file__).resolve().parent.parent
MODELO = "qwen2.5-coder:7b"
URL = "http://localhost:11434/api/generate"

SAIDA = RAIZ / "abordagem_b" / "saida"
LEGADO = RAIZ / "src" / "legado_processador_pedidos.py"

INSTRUCAO_BASE = (
    "Responda somente com codigo Python valido. "
    "Nao escreva explicacoes. "
    "Nao use cercas de markdown. "
)

INSTRUCAO_REFATORACAO = INSTRUCAO_BASE + """
Tarefa: refatore o codigo legado fornecido.

OBJETIVO:
Melhorar a organizacao, legibilidade e modularidade
sem alterar o comportamento original.

REGRAS OBRIGATORIAS:

1. Preserve os valores originais de estoque e precos:
   SKU1: estoque 10, preco 100.0
   SKU2: estoque 0, preco 50.0
   SKU3: estoque 5, preco 20.0
   SKU4: estoque 100, preco 5.0

2. Preserve os cupons BEMVINDO e FRETE.

3. Preserve a taxa de imposto de 12%.

4. Preserve as regras de desconto por quantidade.

5. Preserve as mensagens e regras de validacao de estoque.

6. Preserve a interface da funcao:
   processar(pedido, cupom=None, senha=None)

7. Organize o codigo em funcoes menores.

8. Utilize estoque inicial separado do estoque atual:
   ESTOQUE_INICIAL
   estoque

9. Crie uma funcao resetar_estoque() para restaurar
   o estoque inicial.

10. Nao use eval, exec ou ast.literal_eval para
    calcular expressoes de cupons.

11. Implemente os cupons com operacoes explicitas
    ou funcoes lambda.

12. Nao invente novos valores para constantes.

13. Nao altere as regras de negocio para fazer
    testes passarem.

14. Nao remova funcionalidades do codigo original.

15. Nao inclua explicacoes ou markdown.

IMPORTANTE SOBRE O FORMATO DOS PEDIDOS:

Cada item do pedido possui somente as chaves:
- sku
- qtd

O preço unitário deve ser obtido pela tabela PRECOS
utilizando o SKU.

Nunca acesse it["preco"].

Nunca adicione a chave preco aos itens do pedido.

A função aplicar_descontos deve calcular e retornar
o preço com desconto, sem modificar o pedido original.

Preserve exatamente o formato de entrada do código legado.

CODIGO LEGADO:
"""


def limpar(texto):
    texto = texto.strip()

    if texto.startswith("```"):
        partes = texto.splitlines()

        if partes:
            partes = partes[1:]

        if partes and partes[-1].strip() == "```":
            partes = partes[:-1]

        texto = "\n".join(partes)

    return texto.strip() + "\n"


def consultar(prompt):
    dados = json.dumps({
        "model": MODELO,
        "prompt": prompt,
        "stream": False
    }).encode("utf-8")

    req = urllib.request.Request(
        URL,
        data=dados,
        headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(req, timeout=900) as resposta:
            resultado = json.loads(
                resposta.read().decode("utf-8")
            )

        codigo = resultado.get("response", "")

        if not codigo.strip():
            raise ValueError("O Ollama retornou uma resposta vazia.")

        return codigo

    except urllib.error.URLError as erro:
        raise RuntimeError(
            f"Nao foi possivel conectar ao Ollama: {erro}"
        ) from erro


def validar_sintaxe(codigo):
    try:
        compile(codigo, "gerado", "exec")
        return "sintaxe ok"

    except SyntaxError as erro:
        return (
            f"erro de sintaxe na linha "
            f"{erro.lineno}: {erro.msg}"
        )


def validar_estrutura_refatorado(codigo):
    try:
        arvore = ast.parse(codigo)

    except SyntaxError:
        return "estrutura nao verificada: erro de sintaxe"

    funcoes = {
        no.name
        for no in ast.walk(arvore)
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef))
    }

    if "processar" not in funcoes:
        return "ERRO: funcao processar nao encontrada"

    if "resetar_estoque" not in funcoes:
        return "ERRO: funcao resetar_estoque nao encontrada"

    for no in ast.walk(arvore):
        if isinstance(no, ast.Call):

            if isinstance(no.func, ast.Name):
                if no.func.id in ("eval", "exec"):
                    return (
                        f"ERRO: uso de funcao insegura: "
                        f"{no.func.id}"
                    )

            if (
                isinstance(no.func, ast.Attribute)
                and isinstance(no.func.value, ast.Name)
                and no.func.value.id == "ast"
                and no.func.attr == "literal_eval"
            ):
                return "ERRO: uso incorreto de ast.literal_eval"

    return "estrutura ok"


def gerar_prompt_testes(legado, refatorado):
    instrucoes = """
Tarefa: gere testes automatizados unitarios e de integracao
utilizando pytest.

OS TESTES DEVEM TESTAR O MODULO REFATORADO GERADO.

REGRA FUNDAMENTAL:

O modulo que sera testado e refatorado_gerado.py.

A primeira importacao obrigatoria deve ser:

import pytest
import refatorado_gerado as modulo

UTILIZE SEMPRE:

modulo.processar(...)
modulo.resetar_estoque()

PROIBICOES:

1. Nao copie a funcao processar para o arquivo de testes.
2. Nao redefina as constantes ESTOQUE, PRECOS ou CUPONS.
3. Nao crie uma segunda implementacao do programa.
4. Nao utilize your_module ou nomes ficticios.
5. Nao use exec ou eval.
6. Nao altere o codigo refatorado.
7. Nao altere os valores esperados para esconder erros.

ISOLAMENTO:

Crie uma fixture pytest com autouse=True.

Antes de cada teste, execute:

modulo.resetar_estoque()

Depois de cada teste, restaure novamente o estoque.

ESTOQUE ORIGINAL:

SKU1: 10 unidades
SKU2: 0 unidades
SKU3: 5 unidades
SKU4: 100 unidades

PRECOS:

SKU1: 100.00
SKU2: 50.00
SKU3: 20.00
SKU4: 5.00

REGRAS DOS DESCONTOS:

Quantidade maior que 10:
SKU1: desconto de 10%
SKU3: desconto de 15%
Outros SKUs: desconto de 5%

ATENCAO:

SKU1 nao pode vender 15 unidades porque possui apenas
10 unidades em estoque.

SKU3 nao pode vender 15 unidades porque possui apenas
5 unidades em estoque.

SKU2 nao pode vender quantidade positiva porque possui
estoque inicial igual a zero.

SKU4 pode vender 15 unidades e recebe desconto de 5%.

RESULTADOS ESPERADOS:

1. SKU1 com quantidade 1:
   total = 112.00
   erros = []

2. SKU1 com quantidade 5:
   total = 560.00
   erros = []

3. SKU1 com quantidade 15:
   total = 0.00
   erro = estoque insuficiente: SKU1

4. SKU3 com quantidade 15:
   total = 0.00
   erro = estoque insuficiente: SKU3

5. SKU2 com quantidade 2:
   total = 0.00
   erro = estoque insuficiente: SKU2

6. SKU4 com quantidade 15:
   subtotal = 71.25
   total com imposto = 79.80
   erros = []

7. SKU1 com quantidade 1 e cupom BEMVINDO:
   total = 100.80
   erros = []

8. SKU1 com quantidade 1 e cupom FRETE:
   total = 128.80
   erros = []

9. SKU1 com quantidade 1 e cupom desconhecido:
   total = 112.00
   erro = cupom invalido: DESCONHECIDO

10. SKU1 com quantidade 5 e SKU2 com quantidade 2:
    total = 560.00
    erro = estoque insuficiente: SKU2

Os testes devem utilizar pytest.approx() quando
necessario para comparar valores decimais.

Gere testes unitarios e de integracao.

Inclua verificacoes do estoque apos o processamento,
utilizando os elementos do modulo importado.

Responda somente com codigo Python valido.

CODIGO LEGADO PARA REFERENCIA:
"""

    return (
        INSTRUCAO_BASE
        + instrucoes
        + "\n"
        + legado
        + "\n\nCODIGO REFATORADO QUE DEVE SER TESTADO:\n\n"
        + refatorado
    )


def validar_estrutura_testes(codigo):
    try:
        arvore = ast.parse(codigo)

    except SyntaxError:
        return "estrutura nao verificada: erro de sintaxe"

    importacao_correta = False

    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            for alias in no.names:
                if (
                    alias.name == "refatorado_gerado"
                    and alias.asname == "modulo"
                ):
                    importacao_correta = True

    if not importacao_correta:
        return "ERRO: falta importar refatorado_gerado como modulo"

    for no in ast.walk(arvore):
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if no.name == "processar":
                return "ERRO: testes duplicaram a funcao processar"

    return "importacao e estrutura ok"


def main():
    print("Iniciando geracao da Abordagem B...")
    print(f"Modelo: {MODELO}")

    if not LEGADO.exists():
        raise FileNotFoundError(
            f"Arquivo legado nao encontrado: {LEGADO}"
        )

    SAIDA.mkdir(parents=True, exist_ok=True)

    legado = LEGADO.read_text(encoding="utf-8")

    resultados = []

    # ETAPA 1: GERAR CODIGO REFATORADO

    print("\nGerando codigo refatorado...")

    inicio = time.time()

    prompt_refatoracao = (
        INSTRUCAO_REFATORACAO
        + "\n"
        + legado
    )

    codigo_refatorado = limpar(
        consultar(prompt_refatoracao)
    )

    tempo_refatoracao = time.time() - inicio

    caminho_refatorado = SAIDA / "refatorado_gerado.py"

    caminho_refatorado.write_text(
        codigo_refatorado,
        encoding="utf-8"
    )

    sintaxe_refatorado = validar_sintaxe(
        codigo_refatorado
    )

    estrutura_refatorado = validar_estrutura_refatorado(
        codigo_refatorado
    )

    resultados.append(
        f"refatorado_gerado.py | "
        f"{sintaxe_refatorado} | "
        f"{estrutura_refatorado} | "
        f"{tempo_refatoracao:.0f} s"
    )

    print(resultados[-1])

    if sintaxe_refatorado != "sintaxe ok":
        raise RuntimeError(
            "O codigo refatorado possui erro de sintaxe. "
            "A geracao dos testes foi interrompida."
        )

    # ETAPA 2: GERAR TESTES PARA O MODULO REFATORADO

    print("\nGerando testes para o modulo refatorado...")

    inicio = time.time()

    prompt_testes = gerar_prompt_testes(
        legado,
        codigo_refatorado
    )

    codigo_testes = limpar(
        consultar(prompt_testes)
    )

    tempo_testes = time.time() - inicio

    caminho_testes = SAIDA / "testes_gerados.py"

    caminho_testes.write_text(
        codigo_testes,
        encoding="utf-8"
    )

    sintaxe_testes = validar_sintaxe(
        codigo_testes
    )

    estrutura_testes = validar_estrutura_testes(
        codigo_testes
    )

    resultados.append(
        f"testes_gerados.py | "
        f"{sintaxe_testes} | "
        f"{estrutura_testes} | "
        f"{tempo_testes:.0f} s"
    )

    print(resultados[-1])

    # ETAPA 3: GERAR RELATORIO

    relatorio = (
        "RELATORIO DE GERACAO - ABORDAGEM B\n"
        "===================================\n\n"
        + "\n".join(resultados)
        + "\n"
    )

    caminho_relatorio = SAIDA / "relatorio_geracao.txt"

    caminho_relatorio.write_text(
        relatorio,
        encoding="utf-8"
    )

    print("\nRelatorio de geracao:")
    print(relatorio)

    print("Arquivos salvos em:")
    print(SAIDA)


if __name__ == "__main__":
    main()
