"""Módulo de visualização da simulação com Matplotlib.

Responsável por exibir a grade bidimensional da floresta com cores distintas
para cada estado e animar a propagação do incêndio ao longo das gerações,
acompanhada das métricas básicas da simulação.
"""

from itertools import count

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from matplotlib.widgets import Button

from src.automato import EM_CHAMAS, QUEIMADA, SAUDAVEL

# Mapa de cores fixo para os três estados do autômato celular:
# 0 = Árvore saudável (verde), 1 = Em chamas (laranja/vermelho), 2 = Queimada (cinza escuro)
COR_SAUDAVEL = "#2E7D32"
COR_EM_CHAMAS = "#FF5722"
COR_QUEIMADA = "#37474F"
MAPA_CORES = ListedColormap([COR_SAUDAVEL, COR_EM_CHAMAS, COR_QUEIMADA])


def _formatar_texto_metricas(
    geracao: int,
    total_geracoes: int,
    metricas: dict[str, int],
    probabilidade_propagacao: float,
) -> str:
    """Formata o resumo textual exibido acima da grade."""
    return (
        f"Geração: {geracao}/{total_geracoes}   |   "
        f"Probabilidade: {probabilidade_propagacao * 100:.4g}%\n"
        f"Saudáveis: {metricas['saudaveis']}   |   "
        f"Em chamas: {metricas['em_chamas']}   |   "
        f"Queimadas: {metricas['queimadas']}"
    )


def criar_animacao(
    historico_grades: list[np.ndarray],
    historico_metricas: list[dict[str, int]],
    probabilidade_propagacao: float = 0.7,
    intervalo_ms: int = 150,
) -> tuple[plt.Figure, FuncAnimation]:
    """Cria a figura e a animação Matplotlib da evolução do incêndio.

    Args:
        historico_grades: Lista de grades 2D (uma por geração).
        historico_metricas: Lista de dicionários com contagens por geração.
        probabilidade_propagacao: Probabilidade utilizada na simulação.
        intervalo_ms: Tempo entre quadros da animação em milissegundos.

    Returns:
        Tupla `(fig, animacao)` pronta para exibição com `plt.show()`.
    """
    if not historico_grades or len(historico_grades) != len(historico_metricas):
        raise ValueError(
            "historico_grades e historico_metricas devem ter o mesmo tamanho e não podem ser vazios."
        )
    if intervalo_ms <= 0:
        raise ValueError("intervalo_ms deve ser maior que zero.")

    total_geracoes = len(historico_grades) - 1

    fig, ax = plt.subplots(figsize=(7, 7))
    fig.suptitle(
        "Simulador de Propagação de Incêndios Florestais (Autômato Celular)",
        fontsize=12,
        fontweight="bold",
    )

    # vmin e vmax fixos garantem que cada estado mantenha sempre a mesma cor,
    # mesmo quando algum estado ainda não existe na grade (ex.: geração 0).
    imagem = ax.imshow(
        historico_grades[0],
        cmap=MAPA_CORES,
        vmin=SAUDAVEL,
        vmax=QUEIMADA,
        interpolation="nearest",
    )

    ax.set_xticks([])
    ax.set_yticks([])

    titulo_metricas = ax.set_title(
        _formatar_texto_metricas(
            0, total_geracoes, historico_metricas[0], probabilidade_propagacao
        ),
        fontsize=10,
        pad=10,
    )

    legenda = [
        Patch(facecolor=COR_SAUDAVEL, label=f"Árvore saudável ({SAUDAVEL})"),
        Patch(facecolor=COR_EM_CHAMAS, label=f"Árvore em chamas ({EM_CHAMAS})"),
        Patch(facecolor=COR_QUEIMADA, label=f"Árvore queimada ({QUEIMADA})"),
    ]
    ax.legend(
        handles=legenda,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.02),
        ncol=3,
        frameon=False,
        fontsize=9,
    )

    estado = {"geracao": 0}

    def atualizar_quadro(_frame: int):
        geracao = estado["geracao"]
        imagem.set_data(historico_grades[geracao])
        titulo_metricas.set_text(
            _formatar_texto_metricas(
                geracao,
                total_geracoes,
                historico_metricas[geracao],
                probabilidade_propagacao,
            )
        )
        if geracao < total_geracoes:
            estado["geracao"] += 1
        else:
            # Pausa no último quadro mantendo o callback do timer ativo,
            # permitindo reiniciar posteriormente pelo botão "Repetir".
            animacao.pause()
        return imagem, titulo_metricas

    animacao = FuncAnimation(
        fig,
        atualizar_quadro,
        frames=count(),
        interval=intervalo_ms,
        blit=False,
        cache_frame_data=False,
    )

    fig.tight_layout(rect=(0, 0.10, 1, 0.94))

    # Botão simples para reiniciar a animação a partir da geração 0
    eixo_botao = fig.add_axes([0.40, 0.02, 0.20, 0.05])
    botao_repetir = Button(eixo_botao, "Repetir")

    def repetir(_event) -> None:
        animacao.pause()
        estado["geracao"] = 0
        atualizar_quadro(0)
        fig.canvas.draw_idle()
        if total_geracoes > 0:
            animacao.resume()

    botao_repetir.on_clicked(repetir)
    # Mantém referência ao widget para evitar coleta de lixo pelo Python
    fig._botao_repetir = botao_repetir

    return fig, animacao


def exibir_simulacao(
    historico_grades: list[np.ndarray],
    historico_metricas: list[dict[str, int]],
    probabilidade_propagacao: float = 0.7,
    intervalo_ms: int = 150,
) -> None:
    """Exibe a janela interativa do Matplotlib com a animação do incêndio."""
    _, animacao = criar_animacao(
        historico_grades=historico_grades,
        historico_metricas=historico_metricas,
        probabilidade_propagacao=probabilidade_propagacao,
        intervalo_ms=intervalo_ms,
    )
    # Mantém a referência da animação ativa enquanto a janela estiver aberta
    _ = animacao
    plt.show()
