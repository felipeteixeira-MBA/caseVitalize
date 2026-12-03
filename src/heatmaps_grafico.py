# -*- coding: utf-8 -*-
"""Figura-resumo do teste de valor dos heatmaps (Objetivo 5) — grupo 06.

Painel A: AUC dos três modelos da ablação (o Δ é a resposta do objetivo).
Painel B: a redundância vista no dado cru — cobertura de tinta × treinos
ao ar livre no trimestre (a imagem repete o que a tabela já mede).

Uso: python src/heatmaps_grafico.py  →  saidas/heatmaps_valor.png
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

AZUL, LARANJA = "#257de0", "#f47230"
TINTA_TEXTO, TEXTO_2 = "#191919", "#666666"

auc = pd.read_csv("dados/processados/heatmaps_ablacao_auc.csv")
pix = pd.read_parquet("dados/processados/heatmaps_pixel_vars.parquet")
base = pd.read_csv("saidas/base_analitica_corte.csv")
df = base.merge(pix, on="user_id", how="inner")
df = df[df.px_tinta > 0]

fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.2), dpi=150)
fig.patch.set_facecolor("white")

# ---- Painel A: ablação -------------------------------------------------
nomes = {"tabular": "Só tabular", "tabular+pixel": "Tabular\n+ pixel", "pixel": "Só pixel"}
ordem = ["tabular", "tabular+pixel", "pixel"]
vals = [float(auc.set_index("modelo").loc[m, "auc"]) for m in ordem]
pos = np.arange(3)
for p, v in zip(pos, vals):
    a.plot([p, p], [0.5, v], color=AZUL, lw=1.6, alpha=0.6, zorder=1)
a.scatter(pos, vals, s=110, color=AZUL, zorder=3)
for p, v in zip(pos, vals):
    a.text(p, v + 0.022, f"{v:.3f}", ha="center", fontsize=10,
           color=TINTA_TEXTO, fontweight="bold")
a.set_xticks(pos, [nomes[m] for m in ordem], fontsize=9.5, color=TINTA_TEXTO)
a.set_xlim(-0.6, 2.6)
a.set_ylim(0.47, 1.02)
a.set_yticks([0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
a.axhline(0.5, color=TEXTO_2, lw=0.8, ls=":")
a.text(-0.52, 0.513, "aleatório (0,5)", fontsize=8, color=TEXTO_2, ha="left")
a.set_title("A · AUC — prever renovação desligada no corte\n"
            "Δ(tabular+pixel − tabular) = −0,006 · IC95% [−0,017; +0,005]",
            fontsize=10, color=TINTA_TEXTO, loc="left")
a.set_ylabel("AUC (validação cruzada 5-fold)", fontsize=9, color=TEXTO_2)
a.spines[["top", "right"]].set_visible(False)
a.tick_params(colors=TEXTO_2, labelsize=9)

# ---- Painel B: redundância ---------------------------------------------
x = df.ar_livre_ult3m.clip(upper=df.ar_livre_ult3m.quantile(0.99))
y = df.share_tinta
r = np.corrcoef(x, y)[0, 1]
b.scatter(x, y, s=14, alpha=0.45, color=AZUL, edgecolors="none")
coef = np.polyfit(x, y, 1)
xs = np.linspace(x.min(), x.max(), 50)
b.plot(xs, np.polyval(coef, xs), color=LARANJA, lw=2)
b.set_title(f"B · A tinta repete a tabela — r = {r:.2f} (n = {len(df)})",
            fontsize=10, color=TINTA_TEXTO, loc="left")
b.set_xlabel("Treinos ao ar livre em jul–set/26 (uso_mensal)", fontsize=9, color=TEXTO_2)
b.set_ylabel("Cobertura de tinta no heatmap", fontsize=9, color=TEXTO_2)
b.spines[["top", "right"]].set_visible(False)
b.tick_params(colors=TEXTO_2, labelsize=9)

fig.suptitle("Heatmaps: sinal existe, ganho incremental não (amostra de 500 imagens, corte 30/09/2026)",
             fontsize=11.5, color=TINTA_TEXTO, x=0.01, ha="left", fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.93])
out = Path("saidas/heatmaps_valor.png")
fig.savefig(out, bbox_inches="tight", facecolor="white")
print(f"Salvo em {out}")
