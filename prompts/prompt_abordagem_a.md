# Abordagem A: registro

## Prompt de refatoracao usado

Refatore o modulo legado mantendo o comportamento. Remova eval e credenciais fixas. Separe em funcoes pequenas com responsabilidade unica. Valide quantidade: zero ou negativa e erro.

## Prompt de testes usado

Gere testes pytest unitarios e de integracao para o modulo legado, cobrindo descontos, validacao de SKU e estoque, cupons e imposto.

## Resultado zero-shot

- Testes executados: 23
- Aprovados sem edicao na primeira execucao: 22
- Taxa zero-shot: 95,7%

## Erros observados

- Valor esperado errado em test_pedido_grande_com_desconto_padrao: a IA escreveu 1170,4; o correto e 58,52 (5 x 11 x 0,95 x 1,12). Erro de calculo no teste. Corrigido manualmente.

## Tempo

- Geracao e revisao: ___ min
