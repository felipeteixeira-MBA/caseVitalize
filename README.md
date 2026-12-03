# Vitaliza · grupo 06

Projeto do MBA em IA e Dados para Negócios (Módulo 2, Trilha de Tecnologia).

## Sobre o projeto
A Vitaliza é um app brasileiro de assinatura (fictício) para quem treina: registro de treino com GPS, treinos em vídeo e rede social, com plano mensal e anual. Em 30/09/2026, data de corte da base, tinha 14.753 assinantes pagantes, mas o churn mensal subiu de 5,6% em 2025 para 6,6% em 2026 e a empresa não sabe explicar por quê.

Este projeto usa a base da Vitaliza para responder ao que a empresa não consegue sozinha: quem vai sair, em quem vale a pena agir, com qual mensagem e quanto isso rende. O trabalho percorre, ao longo do módulo, um sistema de cinco peças: dados, extração com IA generativa, previsão, decisão de contato e mensagem. Os objetivos vão da análise descritiva (contar e medir a base) e diagnóstica (explicar a subida de 2026) até a clusterização, a previsão de saída nos 60 dias seguintes ao corte, o cálculo do valor do contato dentro do orçamento de CRM de R$ 40.000 por mês e a escrita das mensagens.

Todo o processo segue o CRISP-DM, com as regras do grupo no CLAUDE.md e cada decisão de limpeza registrada no decisoes.md.

## Estrutura
- `CLAUDE.md`: regras do grupo, lidas pelo agente no início de cada sessão
- `decisoes.md`: registro de cada decisão de limpeza
- `docs/`: enunciado e dicionário de dados
- `dados/brutos/`: arquivos originais (só leitura, fora do git)
- `dados/processados/`: tabelas intermediárias (fora do git)
- `notebooks/`, `src/`: código
- `saidas/`: resultados, tabelas e gráficos

## Fluxo
1. Abrir a pasta no Claude Code.
2. Pedir o plano antes de executar; conferir o resultado.
3. Commit antes de cada pedido grande.

## Harness de validação (vindo do `main`)

Três peças trazidas do `main` do repositório, adaptadas a esta estrutura (`dados/brutos/`, `saidas/`):

- `config/parametros.py` — fonte única dos parâmetros do case: corte, fuso, preços, taxas por método, custos/tetos do CRM e a chave de duplicidade funcional de pagamentos.
- `src/reconciliacao_pagamentos.py` — reconciliação financeira validada centavo a centavo contra o slide do professor (set/26: bruto deduplicado R$ 492.571,70; líquido de taxas R$ 436.442,35).
- `src/base_analitica.py` — base do corte: **uma linha por pagante ativo em 30/09/2026 (14.753 × 61)**, integrando os 12 arquivos pelo `user_id`, com a regra oficial de churn (dicionário §11) e sem informação pós-corte. Insumo dos objetivos 3 a 8.

Testes de âncora (rodar após qualquer mudança de regra — eles travam os números de referência do enunciado e do professor):

```
python tests/test_pagamentos.py       # 11 checks financeiros
python tests/test_base_analitica.py   # 16 checks da base e do churn
```

As âncoras batem com as análises deste projeto (14.753 pagantes; churn de abril 8,1% = 1.154/14.237), então harness e exploratória se validam mutuamente.
