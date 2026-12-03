# Heatmaps valem o custo? (Objetivo 5 · imagem) — análise do zero

Gerado por `src/heatmaps_extracao.py` → `src/heatmaps_reconciliacao.py` → `src/heatmaps_valor.py` → `src/heatmaps_grafico.py`, executados em 02/12/2026 sobre os PNGs brutos e o data room local (só leitura; nenhum número reaproveitado de análises externas). Figura-resumo: `heatmaps_valor.png`.

**Resposta em uma linha: a imagem tem sinal (AUC sozinha 0,718), mas não acrescenta nada ao que as tabelas já dizem (Δ AUC −0,006, IC95% [−0,017; +0,005]) — não vale o custo para prever; pode valer, barato, para escolher a mensagem.**

## 1. Amostra e população (linhas antes e depois)

| passo | contagem | observação |
|---|---|---|
| Heatmaps existentes (lote 30/09/2026) | 13.047 | pasta `heatmaps_90d/2026-09-30` do data room |
| Disponíveis neste ambiente | **500** | janela contígua de `user_id` (u_0001651d … u_093a0594); o id é hash, sem relação com comportamento → janela ≈ amostra aleatória de 3,8% |
| Pagantes ativos no corte | 14.753 | regra validada (exclui 60 cortesias) |
| Ativos dentro da janela de ids | 566 | recorte comparável |
| ↳ com imagem | 500 (**88,3%**) | consistente com 13.047/14.753 = 88,4% na base toda ✔ |
| Imagens órfãs (sem pagante ativo) | **0** | toda imagem pertence a um pagante ativo |
| Imagens sem nenhuma tinta | 63 (12,6%) | conferidas visualmente: mapa gerado, trimestre sem rota — categoria real, mantida |
| Entram nos testes de valor | 437 | com tinta e ativos |

## 2. Extração: 10 variáveis por pixel (definidas aqui)

O mapa usa paleta fixa (fundo/ruas, verde = parque, azul = água, amarelo = avenida, laranja→vermelho = rota com intensidade). Cada pixel é classificado por regra de cor; **0,90% dos pixels ficam fora da paleta** (controle de qualidade da regra). Variáveis: `share_tinta` (cobertura), `share_tinta_forte` (repetição), `n_componentes` (rotas distintas), `dispersao`, `elongacao` (traço linear × mancha), `share_tinta_no_verde` (treino em parque), `share_verde_mapa`, `share_agua_mapa`, `px_tinta`, `px_nao_classificado`. Definições formais no docstring de `src/heatmaps_extracao.py`. Custo: **9 ms/imagem**.

## 3. Viés de disponibilidade (por que "ter imagem" não pode virar variável ingênua)

Dentro da janela, com × sem imagem:

| grupo | n | % anual | treinos 90d (mediana) | % com treino outdoor | atividades 3m (mediana) |
|---|---|---|---|---|---|
| Com imagem | 500 | 49,8% | 26 | 100% | 14 |
| Sem imagem | 66 | **90,9%** | 1 | 56,1% | 0 |

Ter imagem é quase sinônimo de treinar ao ar livre — e quem não tem é desproporcionalmente anual e inativo. Qualquer modelo que use "tem imagem" estaria medindo engajamento já tabelado, não visão computacional.

## 4. Redundância: quanto da imagem a tabela já explica

R² de cada variável de pixel regredida nas 17 variáveis tabulares (uso, treinos, plano, social, suporte), n = 437:

| variável de pixel | R² sobre tabular | maior correlação |
|---|---|---|
| share_tinta | **0,370** | ar_livre_ult3m (r = 0,49) |
| share_tinta_no_verde | 0,164 | n_treinos_90d |
| elongacao | 0,108 | ar_livre_ult3m |
| share_tinta_forte | 0,106 | n_treinos_90d |
| dispersao | 0,101 | ar_livre_ult3m |
| n_componentes | 0,083 | ar_livre_ult3m |
| share_verde_mapa / share_agua_mapa | 0,03 | (contexto do bairro, não comportamento) |

A variável mais "forte" da imagem (cobertura de tinta) é em boa parte o contador de treinos ao ar livre desenhado — painel B da figura.

## 5. Ablação: a imagem melhora a previsão de um sinal de risco?

Desfecho: **renovação automática desligada no corte** (reconstruída do log de eventos; 32 positivos / 437; 7,3%). Por que esse desfecho: é o sinal observável mais forte de pré-churn em 30/09, e **não existe desfecho real pós-corte nos dados** — rotular "saiu em 60 dias" exigiria informação depois de 30/09, que o case proíbe. Variáveis de renovação/snapshot ficam fora dos preditores (sem circularidade). Regressão logística, validação cruzada 5-fold estratificada:

| modelo | AUC |
|---|---|
| Só tabular (17 variáveis) | **0,9212** |
| Tabular + pixel (25) | 0,9154 |
| Só pixel (8) | 0,7176 |

**Δ(tabular+pixel − tabular) = −0,0059; IC95% bootstrap (2.000 reamostras, mesmas previsões out-of-fold): [−0,0172; +0,0048] → ganho indistinguível de zero.** A imagem sozinha carrega sinal real (0,718 ≫ 0,5), mas é subconjunto do que a tabela já sabe.

## 6. O ângulo prescritivo (onde a imagem ainda pode pagar)

Dentro dos 32 em risco (renovação desligada), a tinta separa dois perfis: metade com rota **ativa** (tinta ≥ mediana; 12 treinos/90d na mediana) e metade com rota **apagada** (6 treinos/90d). Indicativo (n pequeno), mas aponta o uso correto: não para *pontuar* risco, e sim para *escolher a mensagem* de quem já foi pontuado — o engajado-que-vai-sair (fala-se de valor/preço, mostra-se o mapa dele) versus o desengajado (fala-se de recomeço). Custo dessa aplicação ≈ zero: as variáveis já estarão extraídas.

## 7. Conta de custo × benefício

- Extração: 9 ms/imagem → as 13.047 do lote inteiro ≈ **2 minutos de máquina** (custo computacional desprezível).
- O custo relevante não é CPU: é **engenharia e manutenção** de mais um pipeline no scoring, mais o risco do viés de disponibilidade (seção 3) contaminar o modelo.
- Benefício preditivo medido: **zero** (seção 5).
- Veredito: **não incluir variáveis de imagem no modelo de previsão**; manter a extração como enriquecimento opcional da camada de mensagem (seção 6).

## 8. Limitações e próximos passos

1. Amostra de 500/13.047 (3,8%) — suficiente para o IC reportado; rodar nas 13.047 é trivial (mesmo script) quando o lote completo estiver no ambiente.
2. Desfecho é um *sinal* de risco no corte, não churn realizado — refazer a ablação com rótulo real de saída exigiria o lote de heatmaps de **31/07** (12.426 imagens), cujo desfecho de 60 dias cabe dentro dos dados (até 29/09). É o próximo passo natural se o grupo quiser fechar a questão com churn de verdade.
3. As 63 imagens sem tinta foram mantidas fora dos testes (sem variável definível); tratá-las como flag `imagem_vazia` se a camada de mensagem for implementada.
