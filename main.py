"""Ponto de entrada do simulador de propagação de incêndios florestais."""

import argparse

from src.automato import executar_simulacao
from src.visualizacao import exibir_simulacao


def criar_parser() -> argparse.ArgumentParser:
    """Cria o analisador de parâmetros opcionais de linha de comando."""
    parser = argparse.ArgumentParser(
        description="Simulador de propagação de incêndios florestais com autômatos celulares."
    )
    parser.add_argument(
        "--linhas", type=int, default=50, help="Número de linhas da grade (padrão: 50)."
    )
    parser.add_argument(
        "--colunas", type=int, default=50, help="Número de colunas da grade (padrão: 50)."
    )
    parser.add_argument(
        "--probabilidade",
        type=float,
        default=0.7,
        help="Probabilidade de propagação do fogo entre 0.0 e 1.0 (padrão: 0.7).",
    )
    parser.add_argument(
        "--foco",
        type=int,
        default=1,
        help="Tamanho do foco inicial quadrado no centro (padrão: 1).",
    )
    parser.add_argument(
        "--max-geracoes",
        type=int,
        default=200,
        help="Limite máximo de gerações da simulação (padrão: 200).",
    )
    parser.add_argument(
        "--semente",
        type=int,
        default=None,
        help="Semente aleatória opcional para reproduzir uma simulação específica.",
    )
    parser.add_argument(
        "--intervalo",
        type=int,
        default=150,
        help="Intervalo entre gerações na animação, em milissegundos (padrão: 150).",
    )
    return parser


def main() -> None:
    """Executa a simulação e exibe a visualização animada."""
    parser = criar_parser()
    args = parser.parse_args()

    if args.intervalo <= 0:
        parser.error("--intervalo deve ser maior que zero.")

    try:
        historico_grades, historico_metricas = executar_simulacao(
            linhas=args.linhas,
            colunas=args.colunas,
            probabilidade_propagacao=args.probabilidade,
            tamanho_foco=args.foco,
            max_geracoes=args.max_geracoes,
            semente=args.semente,
        )
    except ValueError as erro:
        parser.error(str(erro))

    ultima_geracao = len(historico_metricas) - 1
    metricas_finais = historico_metricas[-1]
    print(
        f"Simulação encerrada na geração {ultima_geracao} "
        f"(probabilidade={args.probabilidade * 100:.4g}%)."
    )
    print(
        f"Resultado final -> Saudáveis: {metricas_finais['saudaveis']} | "
        f"Em chamas: {metricas_finais['em_chamas']} | "
        f"Queimadas: {metricas_finais['queimadas']}"
    )

    exibir_simulacao(
        historico_grades=historico_grades,
        historico_metricas=historico_metricas,
        probabilidade_propagacao=args.probabilidade,
        intervalo_ms=args.intervalo,
    )


if __name__ == "__main__":
    main()
