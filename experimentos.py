"""Script de experimentos para gerar dados e gráficos para o artigo científico.

Executa múltiplas rodadas do simulador variando a probabilidade de propagação,
calcula estatísticas agregadas (média e desvio-padrão) e salva figuras e tabela
CSV na pasta `resultados/`.
"""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Backend não interativo para salvar gráficos diretamente

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

from src.automato import executar_simulacao
from src.visualizacao import COR_EM_CHAMAS, COR_QUEIMADA, COR_SAUDAVEL, MAPA_CORES

PASTA_RESULTADOS = Path(__file__).resolve().parent / "resultados"
LINHAS = 50
COLUNAS = 50
TOTAL_ARVORES = LINHAS * COLUNAS
PROBABILIDADES = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
REPETICOES = 30
MAX_GERACOES = 500
SEMENTE_EXEMPLO = 42
PROBABILIDADE_EXEMPLO = 0.7


def gerar_evolucao_espacial(grades: list[np.ndarray], metricas: list[dict[str, int]]) -> None:
    """Salva uma figura com 4 instantes da propagação na grade 50x50."""
    ultima = len(grades) - 1
    instantes = [0, ultima // 3, (2 * ultima) // 3, ultima]

    fig, eixos = plt.subplots(1, 4, figsize=(14, 4))
    fig.suptitle(
        f"Evolução Espacial do Incêndio (Grade {LINHAS}×{COLUNAS}, p = {PROBABILIDADE_EXEMPLO:.0%}, semente = {SEMENTE_EXEMPLO})",
        fontsize=12,
        fontweight="bold",
    )

    for ax, g in zip(eixos, instantes):
        ax.imshow(grades[g], cmap=MAPA_CORES, vmin=0, vmax=2, interpolation="nearest")
        m = metricas[g]
        ax.set_title(
            f"Geração {g}\n"
            f"S:{m['saudaveis']} | C:{m['em_chamas']} | Q:{m['queimadas']}",
            fontsize=9,
        )
        ax.set_xticks([])
        ax.set_yticks([])

    legenda = [
        Patch(facecolor=COR_SAUDAVEL, label="Árvore saudável (S)"),
        Patch(facecolor=COR_EM_CHAMAS, label="Árvore em chamas (C)"),
        Patch(facecolor=COR_QUEIMADA, label="Árvore queimada (Q)"),
    ]
    fig.legend(handles=legenda, loc="lower center", ncol=3, frameon=False, fontsize=10)
    fig.tight_layout(rect=(0, 0.08, 1, 0.92))
    fig.savefig(PASTA_RESULTADOS / "evolucao_espacial.png", dpi=200)
    plt.close(fig)


def gerar_curvas_estados(metricas: list[dict[str, int]]) -> None:
    """Salva o gráfico de evolução temporal das contagens de estados."""
    geracoes = list(range(len(metricas)))
    saudaveis = [m["saudaveis"] for m in metricas]
    em_chamas = [m["em_chamas"] for m in metricas]
    queimadas = [m["queimadas"] for m in metricas]

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.plot(geracoes, saudaveis, label="Árvores saudáveis", color=COR_SAUDAVEL, linewidth=2)
    ax.plot(geracoes, em_chamas, label="Árvores em chamas", color=COR_EM_CHAMAS, linewidth=2)
    ax.plot(geracoes, queimadas, label="Árvores queimadas", color=COR_QUEIMADA, linewidth=2)

    ax.set_title(
        f"Evolução Temporal dos Estados da Floresta (p = {PROBABILIDADE_EXEMPLO:.0%}, semente = {SEMENTE_EXEMPLO})",
        fontsize=11,
        fontweight="bold",
    )
    ax.set_xlabel("Geração")
    ax.set_ylabel("Quantidade de árvores")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend()
    fig.tight_layout()
    fig.savefig(PASTA_RESULTADOS / "curvas_estados.png", dpi=200)
    plt.close(fig)


def executar_bateria_probabilidades() -> list[dict[str, float]]:
    """Executa 30 simulações por probabilidade e retorna estatísticas agregadas."""
    resumo = []

    for prob in PROBABILIDADES:
        pct_queimada = []
        duracoes = []
        picos_chamas = []

        for semente in range(REPETICOES):
            _, metricas = executar_simulacao(
                linhas=LINHAS,
                colunas=COLUNAS,
                probabilidade_propagacao=prob,
                tamanho_foco=1,
                max_geracoes=MAX_GERACOES,
                semente=semente,
            )
            queimadas_final = metricas[-1]["queimadas"]
            pct_queimada.append((queimadas_final / TOTAL_ARVORES) * 100.0)
            duracoes.append(len(metricas) - 1)
            picos_chamas.append(max(m["em_chamas"] for m in metricas))

        resumo.append(
            {
                "probabilidade": prob,
                "area_queimada_media_pct": float(np.mean(pct_queimada)),
                "area_queimada_dp_pct": float(np.std(pct_queimada, ddof=1)),
                "duracao_media_geracoes": float(np.mean(duracoes)),
                "duracao_dp_geracoes": float(np.std(duracoes, ddof=1)),
                "pico_chamas_medio": float(np.mean(picos_chamas)),
                "pico_chamas_dp": float(np.std(picos_chamas, ddof=1)),
            }
        )

    return resumo


def salvar_csv(resumo: list[dict[str, float]]) -> None:
    """Exporta os resultados agregados em formato CSV."""
    caminho = PASTA_RESULTADOS / "tabela_experimentos.csv"
    campos = list(resumo[0].keys())
    with caminho.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=campos)
        escritor.writeheader()
        for linha in resumo:
            escritor.writerow({k: f"{v:.2f}" for k, v in linha.items()})


def gerar_grafico_impacto_probabilidade(resumo: list[dict[str, float]]) -> None:
    """Salva o gráfico comparativo de área queimada e duração por probabilidade."""
    probs = [r["probabilidade"] * 100 for r in resumo]
    area_media = [r["area_queimada_media_pct"] for r in resumo]
    area_dp = [r["area_queimada_dp_pct"] for r in resumo]
    duracao_media = [r["duracao_media_geracoes"] for r in resumo]
    duracao_dp = [r["duracao_dp_geracoes"] for r in resumo]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
    fig.suptitle(
        f"Impacto da Probabilidade de Propagação ({REPETICOES} execuções por cenário, grade {LINHAS}×{COLUNAS})",
        fontsize=12,
        fontweight="bold",
    )

    ax1.errorbar(
        probs,
        area_media,
        yerr=area_dp,
        fmt="-o",
        color=COR_EM_CHAMAS,
        capsize=4,
        linewidth=2,
    )
    ax1.set_title("Área Queimada Média (%)")
    ax1.set_xlabel("Probabilidade de propagação (%)")
    ax1.set_ylabel("Floresta queimada (%)")
    ax1.set_ylim(-5, 108)
    ax1.grid(True, linestyle="--", alpha=0.4)

    ax2.errorbar(
        probs,
        duracao_media,
        yerr=duracao_dp,
        fmt="-s",
        color=COR_QUEIMADA,
        capsize=4,
        linewidth=2,
    )
    ax2.set_title("Duração Média do Incêndio (Gerações)")
    ax2.set_xlabel("Probabilidade de propagação (%)")
    ax2.set_ylabel("Gerações até a extinção")
    ax2.grid(True, linestyle="--", alpha=0.4)

    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(PASTA_RESULTADOS / "impacto_probabilidade.png", dpi=200)
    plt.close(fig)


def main() -> None:
    """Executa os experimentos e salva tabelas e figuras em `resultados/`."""
    PASTA_RESULTADOS.mkdir(exist_ok=True)

    # 1. Estudo de caso detalhado (p = 70%, semente = 42)
    grades_ex, metricas_ex = executar_simulacao(
        linhas=LINHAS,
        colunas=COLUNAS,
        probabilidade_propagacao=PROBABILIDADE_EXEMPLO,
        tamanho_foco=1,
        max_geracoes=MAX_GERACOES,
        semente=SEMENTE_EXEMPLO,
    )
    gerar_evolucao_espacial(grades_ex, metricas_ex)
    gerar_curvas_estados(metricas_ex)

    # 2. Análise estatística variando a probabilidade de propagação
    resumo = executar_bateria_probabilidades()
    salvar_csv(resumo)
    gerar_grafico_impacto_probabilidade(resumo)

    print(f"Experimentos concluídos ({REPETICOES} execuções por probabilidade):")
    print(f"{'Prob.':>6} | {'Queimada (%)':>16} | {'Duração (ger.)':>16} | {'Pico chamas':>15}")
    print("-" * 62)
    for r in resumo:
        print(
            f"{r['probabilidade']:>5.0%}  | "
            f"{r['area_queimada_media_pct']:>6.1f} ± {r['area_queimada_dp_pct']:<6.1f} | "
            f"{r['duracao_media_geracoes']:>6.1f} ± {r['duracao_dp_geracoes']:<6.1f} | "
            f"{r['pico_chamas_medio']:>6.1f} ± {r['pico_chamas_dp']:<5.1f}"
        )


if __name__ == "__main__":
    main()
