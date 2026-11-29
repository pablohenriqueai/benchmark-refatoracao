# Pseudocódigos dos processos

Descreve, em pseudocódigo, como o benchmark é executado. Serve de guia para a implementação e para a apresentação.

## 1. Medição de linha de base (branch `main`)

```
função medir_baseline():
    complexidade ← radon_cc(src/)          # média ciclomática
    cobertura    ← pytest_cov(tests/)      # esperado: 0%
    registrar(metrics/resultados.md, complexidade, cobertura)
```

## 2. Abordagem A (modelo de fronteira)

```
função abordagem_a():
    criar_branch("feat/abordagem-a", a_partir_de="main")
    inicio ← agora()
    prompt ← montar_prompt(CoT, papel="engenheiro sênior", regras=["Clean Code", "SOLID"])
    testes_gerados ← modelo(prompt, pedido="gerar testes unitários e de integração")
    salvar(tests/, testes_gerados)
    registrar_zero_shot(pytest(tests/))    # passa sem edição humana?
    enquanto cobertura < 0.80:
        erros ← listar_falhas_e_alucinacoes()
        registrar(erros)                   # lista livre, sem categorias formais
        corrigir_manualmente(tests/)
        cobertura ← pytest_cov(tests/)
    refatorado ← modelo(prompt, pedido="refatorar src/ mantendo os testes verdes")
    substituir(src/, refatorado)
    validar(pytest(tests/), radon_cc(src/))
    tempo_total ← agora() - inicio
    registrar(metrics/resultados.md, "Abordagem A", tempo_total)
```

## 3. Abordagem B (modelo local via Ollama)

```
função abordagem_b():
    criar_branch("feat/abordagem-b", a_partir_de="main")
    modelo ← "qwen2.5-coder:7b"            # executado localmente
    repetir os mesmos passos da abordagem_a() com `modelo`
    garantir: mesmo legado, mesmos critérios, mesmo protocolo de medição
```

## 4. Pipeline de auditoria

```
função auditar(branch):
    checkout(branch)
    testes   ← pytest(tests/)
    cobertura ← pytest_cov(src/, tests/)
    complexidade ← radon_cc(src/)
    retornar {testes, cobertura, complexidade}
```

## 5. Escolha da versão final e entrega

```
função entregar():
    resultados ← [auditar("feat/abordagem-a"), auditar("feat/abordagem-b")]
    melhor ← maior(cobertura) com menor(complexidade) entre resultados
    merge(melhor → main)
    preencher_matriz(metrics/resultados.md)
    escrever(LEIAME.md, prompts_usados, decisões, passo_a_passo)
    gerar(relatório.pdf)                   # 3 a 5 páginas
```

## 6. Organização do repositório

```
estrutura:
    src/
        legado_processador_pedidos.py       # código original (main)
    tests/
        test_unitarios_pedidos.py
        test_integracao_fluxo.py
    metrics/
        resultados.md
    documentos/
        Arquitetura_e_Especificacoes.pdf
        Pseudocodigos.md
    requirements.txt
    LEIAME.md
```
