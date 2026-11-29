<p align="center">
  <img src="imagensread/banner.png" alt="Benchmark de Refatoração com IA" width="100%">
</p>

<p align="center">
  <b>Comparação de duas abordagens de IA para refatorar um código legado e gerar testes automatizados</b><br>
  <sub>Avaliação N2 · Tecnologias Emergentes · Proposta 2 · SENAI Fatesg · Prof. Allan Braga</sub>
</p>

---

## Sumário

1. [Visão geral](#1-visão-geral)
2. [Resultados](#2-resultados)
3. [Arquitetura](#3-arquitetura)
4. [Pré-requisitos](#4-pré-requisitos)
5. [Como executar (Windows, cmd)](#5-como-executar-windows-cmd)
6. [Estrutura do projeto](#6-estrutura-do-projeto)
7. [Decisões de projeto](#7-decisões-de-projeto)
8. [Análise crítica](#8-análise-crítica)
9. [Pendências antes da entrega](#9-pendências-antes-da-entrega)
10. [Documentação complementar](#10-documentação-complementar)

---

## 1. Visão geral

> **Pergunta do projeto:** quanto um código gerado por IA pode ser confiado sem revisão humana, e o que a revisão precisa conferir?

O código legado (`src/legado_processador_pedidos.py`) foi escrito com três problemas intencionais:

| Problema | Onde aparece |
|---|---|
| Credencial fixa | `ADMIN_SENHA = "admin123"` |
| Execução de texto como código | cupons avaliados com `eval` |
| Complexidade alta e sem testes | condições aninhadas e cobertura de 0% |

Duas abordagens refatoram esse código e geram testes:

- **Abordagem A:** o Claude gera o código e os testes. Eu reviso e corrijo o que estiver errado.
- **Abordagem B:** o modelo local `qwen2.5-coder:7b`, via Ollama, gera o código e os testes, sem correção manual do código gerado.

As duas são medidas pelas mesmas ferramentas: **radon** (complexidade), **pytest-cov** (cobertura), **pytest** (testes sem ajuste) e **bandit** (segurança).

<p align="center">
  <img src="imagensread/fluxo_abordagens.png" alt="Processo das duas abordagens" width="92%">
</p>

---

## 2. Resultados

<p align="center">
  <img src="imagensread/cards_resultados.png" alt="Cards com os principais resultados" width="100%">
</p>

| Métrica | Legado | Abordagem A | Abordagem B |
|---|:-:|:-:|:-:|
| Complexidade média por função (radon) | 11 | **2,29** | 3,5 |
| Cobertura de linhas (pytest-cov) | 0% | **100%** | 87% |
| Testes passando sem ajuste | n/a | **95,7%** (22 de 23) | 90% (9 de 10) |
| Issues de segurança (bandit) | 1 | **0** | **0** |
| Credencial fixa e `eval` no código | sim | não | não |
| Tempo total cronometrado | n/a | `[preencher]` min | `[preencher]` min |

<p align="center">
  <img src="imagensread/painel_metricas.png" alt="Painel com as quatro métricas comparadas" width="92%">
</p>

**Leitura dos resultados**

- A Abordagem A teve melhor desempenho em todas as métricas de qualidade. O único erro restante foi um valor esperado escrito errado por mim, corrigido e registrado.
- A Abordagem B eliminou os problemas de segurança, mas exigiu três rodadas e uma correção de prompt. Na rodada final, faltou o tratamento do cupom inválido, e um teste falhou por causa disso.
- A diferença de complexidade entre as duas é pequena. A função principal da B tem complexidade B (7).

---

## 3. Arquitetura

<p align="center">
  <img src="imagensread/diagrama_arquitetura.png" alt="Arquitetura do benchmark" width="100%">
</p>

- O **código legado** é a entrada das duas abordagens.
- Cada abordagem gera um **código refatorado** e uma **suíte de testes**.
- Os testes rodam sobre o código refatorado e são a referência de correção.
- As medições vão para `metrics/dados.csv`, e `ferramentas/graficos.py` gera os gráficos na paleta do projeto.

Os pseudocódigos de cada processo estão em [`documentos/Pseudocodigos.md`](documentos/Pseudocodigos.md).

---

## 4. Pré-requisitos

| Item | Versão ou detalhe |
|---|---|
| Sistema | Windows 10 ou 11 |
| Python | 3.12 (testado com 3.12.10) |
| Ollama | instalado e em execução (apenas para a Abordagem B) |
| Modelo | `qwen2.5-coder:7b` |

Para baixar o modelo, rode no cmd:

```cmd
ollama pull qwen2.5-coder:7b
```

---

## 5. Como executar (Windows, cmd)

> Todos os comandos são para o **cmd**, a partir da **pasta raiz do projeto** (a pasta que contém `src`, `tests` e `abordagem_b`).

**5.1 Criar e ativar o ambiente virtual**

```cmd
python -m venv .venv
.venv\Scripts\activate
```

**5.2 Instalar as dependências**

```cmd
python -m pip install -r requirements.txt
```

**5.3 Rodar os testes da Abordagem A**

```cmd
python -m pytest -v
```

Resultado esperado: `23 passed`.

**5.4 Medir cobertura**

```cmd
python -m pytest --cov=processador_pedidos --cov-report=term-missing
```

Resultado esperado: cobertura de 100% em `processador_pedidos.py`.

**5.5 Medir complexidade e segurança**

```cmd
radon cc -s -a src\processador_pedidos.py
radon cc -s -a src\legado_processador_pedidos.py
bandit -r src
```

**5.6 Gerar o código da Abordagem B**

Com o Ollama em execução:

```cmd
python abordagem_b\gerar_com_ollama.py
```

Os arquivos são gravados em `abordagem_b\saida\`: `refatorado_gerado.py`, `testes_gerados.py` e `relatorio_geracao.txt`.

**5.7 Testar o código gerado pela Abordagem B**

```cmd
python -m pytest abordagem_b\saida\testes_gerados.py -v --cov=refatorado_gerado --cov-report=term-missing
```

**5.8 Gerar os gráficos**

Depois de atualizar `metrics\dados.csv`:

```cmd
python ferramentas\graficos.py
```

<p align="center">
  <img src="imagensread/rodadas_b.png" alt="Rodadas da Abordagem B" width="100%">
</p>

---

## 6. Estrutura do projeto

```
Benchmark_de_Refatoracao/
├── src/                              código legado e código refatorado (A)
│   ├── legado_processador_pedidos.py
│   └── processador_pedidos.py
├── tests/                            testes da Abordagem A
│   ├── conftest.py
│   ├── test_unitarios_pedidos.py     17 testes unitários
│   └── test_integracao_fluxo.py      6 testes de integração
├── abordagem_b/                      Abordagem B
│   ├── gerar_com_ollama.py
│   └── saida/                        código e testes gerados
├── prompts/                          prompts e registro de erros
├── metrics/
│   └── dados.csv                     medições das duas abordagens
├── ferramentas/
│   └── graficos.py                   gera os gráficos a partir do CSV
├── imagensread/                          gráficos e diagramas
├── documentos/
│   ├── Guia_de_Execucao.pdf
│   ├── Pseudocodigos.md
│   ├── Arquitetura_e_Especificacoes.pdf
│   └── Relatorio_Tecnico_N2_Benchmark.pdf
├── requirements.txt
└── .gitignore
```

---

## 7. Decisões de projeto

| Decisão | Motivo |
|---|---|
| **Modelo local de 7B** | Roda em computador comum e é especializado em código. |
| **Validação antes dos testes** | O script confere sintaxe e estrutura (`processar`, `resetar_estoque`, ausência de `eval`). Evita rodar código que nem compila. |
| **Regras explícitas no prompt** | Cada erro encontrado virou uma regra. Ex.: a proibição de `it["preco"]` resolveu o KeyError da rodada 2. |
| **Valores esperados conferidos à mão** | Um erro da Abordagem A foi meu (1170,40 em vez de 58,52). Isso mostra que um teste também pode estar errado. |
| **Sem comentários no código Python** | Os nomes descrevem o que o código faz, e comentários desatualizados ficam fora. |
| **Constantes separadas do estado** | `ESTOQUE_INICIAL` guarda os valores originais. `resetar_estoque()` restaura a cópia `estoque` antes de cada teste. |

---

## 8. Análise crítica

### Erros observados

| Abordagem | Erro | Como foi detectado | Resolução |
|:-:|---|---|---|
| A | Valor esperado errado (1170,40 em vez de 58,52) | pytest | teste corrigido e registrado |
| B | Acesso a `it["preco"]`, campo inexistente (10 de 11 testes com KeyError) | pytest | regra explícita no prompt |
| B | Nomes de módulo inexistentes (`your_module`) | importação dos testes | regra explícita no prompt |
| B | Cercas de markdown no arquivo (SyntaxError) | validação de sintaxe | remoção automática |
| B | Tratamento do cupom inválido ausente | teste falhou | **não resolvido** nesta rodada |

### Segurança

Os dois problemas do legado (credencial fixa e `eval`) foram removidos pelas duas abordagens. Na Abordagem B, o ramo do parâmetro `senha` também foi removido. No legado, esse ramo não tinha efeito, então o comportamento testado não muda. Ainda assim, remover código sem aviso é um risco, e a mudança precisa ser registrada.

### Cobertura

A Abordagem A tem 100% de cobertura. A B tem 87%. As linhas 12, 14, 39 e 43-44 do código gerado não são executadas pelos testes gerados. A suspeita é o caminho de erro do cupom, mas isso precisa ser conferido linha a linha.

### Confiabilidade dos testes

Um teste que passa não prova que o código está certo. Ele prova que o código concorda com o valor esperado. Por isso, os valores esperados foram conferidos à mão.

---

## 9. Pendências antes da entrega

- [ ] Preencher os tempos totais de cada abordagem na tabela de resultados.
- [ ] Reconfirmar a complexidade (11) e as issues do bandit (1) do legado com os comandos da seção 5.5.
- [ ] Trocar as imagens antigas da pasta `imagensread/` pelas seis atuais.
- [ ] Mover `Relatorio_Tecnico_N2_Benchmark.pdf` para a pasta `documentos/`.
- [ ] Remover o arquivo `diagnostico.txt` da raiz do projeto.
- [ ] Trocar `LEIAME.md` por este `README.md`.

### Limitações conhecidas

- O código legado é pequeno e tem regras simples. Um sistema real teria mais dependências.
- A Abordagem B foi medida em uma única máquina e com um único modelo.
- O repositório tem uma branch principal (`main`). A branch com o código original e o Pull Request pedidos pelo guia não foram criados, porque o projeto ainda não é um repositório Git.

---

## 10. Documentação complementar

| Documento | Conteúdo |
|---|---|
| [`documentos/Guia_de_Execucao.pdf`](documentos/Guia_de_Execucao.pdf) | Passo a passo com cada comando em ordem e o que ele faz |
| [`documentos/Pseudocodigos.md`](documentos/Pseudocodigos.md) | Pseudocódigos dos processos das duas abordagens |
| [`documentos/Relatorio_Tecnico_N2_Benchmark.pdf`](documentos/Relatorio_Tecnico_N2_Benchmark.pdf) | Relatório técnico com análise, trade-offs e conclusões |
| [`prompts/`](prompts/) | Prompts usados e registro de erros de cada abordagem |

---

<p align="center"><sub>Universo Pablo Henrique · Benchmark de Refatoração · Paleta Aplicação</sub></p>
