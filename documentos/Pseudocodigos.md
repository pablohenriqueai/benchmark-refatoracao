# Pseudocodigos dos processos

Descreve, em pseudocodigo, como o benchmark e executado, na mesma ordem do guia de execucao.

## 1. Linha de base (legado)

```
funcao linha_de_base():
    complexidade <- radon cc -s -a src/legado_processador_pedidos.py
    cobertura <- 0%                       # nao existem testes para o legado
    bandit <- bandit -r src/legado_processador_pedidos.py
    registrar(metrics/dados.csv, legado)
```

## 2. Abordagem A (refatoracao revisada)

```
funcao abordagem_a():
    refatorado <- src/processador_pedidos.py
    testes <- tests/test_unitarios_pedidos.py + tests/test_integracao_fluxo.py
    resultado <- pytest tests/
    zero_shot <- aprovados_na_primeira_execucao / total_de_testes
    cobertura <- pytest --cov=src tests/
    complexidade <- radon cc -s -a src/processador_pedidos.py
    bandit <- bandit -r src/processador_pedidos.py
    registrar(metrics/dados.csv, abordagem_a)
```

## 3. Abordagem B (modelo local via Ollama)

```
funcao abordagem_b():
    iniciar_tempo()
    para cada tarefa em [refatoracao, testes]:
        bruto <- consultar_ollama(modelo="qwen2.5-coder:7b", prompt=instrucao + legado)
        codigo <- limpar_cercas(bruto)
        salvar(abordagem_b/saida/, codigo)
        validar_sintaxe(codigo)           # registra erro de sintaxe, se houver
    relatorio <- abordagem_b/saida/relatorio_geracao.txt
    radon cc -s -a abordagem_b/saida/refatorado_gerado.py
    bandit abordagem_b/saida/refatorado_gerado.py
    pytest abordagem_b/saida/testes_gerados.py   # se nao importar, registrar "nao executou"
    registrar_erros(prompts/prompt_abordagem_b.md)
    parar_tempo()
```

## 4. Registro e graficos

```
funcao fechar_resultados():
    preencher(metrics/dados.csv)          # valores medidos, sem estimativas
    python ferramentas/graficos.py        # gera imagens/*.png na paleta do projeto
    preencher(prompts/prompt_abordagem_a.md, prompts/prompt_abordagem_b.md)
```

## 5. Organizacao do repositorio

```
estrutura:
    src/
        legado_processador_pedidos.py     # codigo original com debitos (linha de base)
        processador_pedidos.py            # refatoracao revisada (Abordagem A)
    tests/
        conftest.py
        test_unitarios_pedidos.py
        test_integracao_fluxo.py
    abordagem_b/
        gerar_com_ollama.py               # gera a saida da Abordagem B
        saida/                            # codigo gerado pelo modelo local
    ferramentas/
        graficos.py                       # gera os graficos a partir de metrics/dados.csv
    metrics/
        dados.csv                         # unica fonte dos numeros do relatorio
    imagens/                              # graficos gerados (paleta do projeto)
    prompts/
        prompt_abordagem_a.md
        prompt_abordagem_b.md
    documentos/
        Arquitetura_e_Especificacoes.pdf
        Pseudocodigos.md
        Guia_de_Execucao.pdf
    requirements.txt
    LEIAME.md
```
