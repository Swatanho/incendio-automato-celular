"""Módulo do autômato celular para simulação de incêndios florestais.

Define os estados das células, a inicialização da floresta, a vizinhança de
Moore e as regras de transição síncronas com propagação probabilística.
"""

import numpy as np

# Estados possíveis de cada célula da grade
SAUDAVEL = 0    # Árvore que ainda não foi atingida pelo fogo
EM_CHAMAS = 1   # Árvore atualmente incendiada
QUEIMADA = 2    # Árvore cujo fogo já se extinguiu

# Deslocamentos relativos das 8 células adjacentes na vizinhança de Moore
# (ortogonais + diagonais)
VIZINHOS_MOORE = (
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1),
)


def criar_floresta(linhas: int = 50, colunas: int = 50) -> np.ndarray:
    """Cria uma grade bidimensional preenchida com árvores saudáveis.

    Args:
        linhas: Quantidade de linhas da grade (padrão: 50).
        colunas: Quantidade de colunas da grade (padrão: 50).

    Returns:
        Matriz NumPy 2D de inteiros (dtype=np.int8) no estado SAUDAVEL.
    """
    if linhas <= 0 or colunas <= 0:
        raise ValueError("As dimensões da grade devem ser maiores que zero.")

    return np.full((linhas, colunas), SAUDAVEL, dtype=np.int8)


def iniciar_incendio(grade: np.ndarray, tamanho_foco: int = 1) -> np.ndarray:
    """Inicia um foco de incêndio no centro da grade.

    Args:
        grade: Grade bidimensional representando a floresta.
        tamanho_foco: Largura/altura da região quadrada incendiada no centro
            (padrão: 1, correspondente a uma única célula central).

    Returns:
        Nova grade com as células centrais definidas como EM_CHAMAS.
    """
    linhas, colunas = grade.shape
    if tamanho_foco <= 0 or tamanho_foco > min(linhas, colunas):
        raise ValueError(
            "tamanho_foco deve ser maior que zero e caber nas dimensões da grade."
        )

    nova_grade = grade.copy()

    centro_linha = linhas // 2
    centro_coluna = colunas // 2
    deslocamento = tamanho_foco // 2

    inicio_linha = centro_linha - deslocamento
    fim_linha = inicio_linha + tamanho_foco
    inicio_coluna = centro_coluna - deslocamento
    fim_coluna = inicio_coluna + tamanho_foco

    nova_grade[inicio_linha:fim_linha, inicio_coluna:fim_coluna] = EM_CHAMAS
    return nova_grade


def contar_estados(grade: np.ndarray) -> dict[str, int]:
    """Conta quantas células existem em cada estado na grade atual.

    Args:
        grade: Grade bidimensional da floresta.

    Returns:
        Dicionário com as contagens de árvores saudáveis, em chamas e queimadas.
    """
    return {
        "saudaveis": int(np.count_nonzero(grade == SAUDAVEL)),
        "em_chamas": int(np.count_nonzero(grade == EM_CHAMAS)),
        "queimadas": int(np.count_nonzero(grade == QUEIMADA)),
    }


def possui_vizinho_em_chamas(grade: np.ndarray, linha: int, coluna: int) -> bool:
    """Verifica se há pelo menos uma célula em chamas na vizinhança de Moore.

    Adota condição de contorno fixa: células fora dos limites da grade são
    desconsideradas (o fogo não atravessa de uma borda para a borda oposta).

    Args:
        grade: Grade bidimensional da floresta no estado atual.
        linha: Índice da linha da célula avaliada.
        coluna: Índice da coluna da célula avaliada.

    Returns:
        True se existir ao menos um vizinho no estado EM_CHAMAS; caso contrário, False.
    """
    linhas, colunas = grade.shape

    for d_linha, d_coluna in VIZINHOS_MOORE:
        viz_linha = linha + d_linha
        viz_coluna = coluna + d_coluna

        if 0 <= viz_linha < linhas and 0 <= viz_coluna < colunas:
            if grade[viz_linha, viz_coluna] == EM_CHAMAS:
                return True

    return False


def atualizar_grade(
    grade: np.ndarray,
    probabilidade_propagacao: float = 0.7,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Avança o autômato celular em uma geração de forma síncrona.

    Todos os novos estados são calculados exclusivamente a partir da grade
    anterior e escritos em uma nova matriz, garantindo atualização síncrona.

    Regras de transição:
        1. Árvore saudável com pelo menos um vizinho em chamas -> EM_CHAMAS
           com probabilidade igual a `probabilidade_propagacao`.
        2. Árvore em chamas -> QUEIMADA.
        3. Árvore queimada -> permanece QUEIMADA.
        4. Árvore saudável sem vizinhos em chamas -> permanece SAUDAVEL.

    Args:
        grade: Grade bidimensional da geração atual.
        probabilidade_propagacao: Probabilidade (entre 0.0 e 1.0) de uma árvore
            saudável adjacente ao fogo incendiar-se (padrão: 0.7).
        rng: Gerador de números aleatórios do NumPy (opcional, útil para
            reprodutibilidade em experimentos).

    Returns:
        Nova grade representando a geração seguinte.
    """
    if not 0.0 <= probabilidade_propagacao <= 1.0:
        raise ValueError("probabilidade_propagacao deve estar entre 0.0 e 1.0.")

    if rng is None:
        rng = np.random.default_rng()

    linhas, colunas = grade.shape
    nova_grade = grade.copy()

    for i in range(linhas):
        for j in range(colunas):
            estado_atual = grade[i, j]

            if estado_atual == EM_CHAMAS:
                # Regra 2: árvore em chamas apaga e vira queimada
                nova_grade[i, j] = QUEIMADA
            elif estado_atual == SAUDAVEL:
                # Regras 1 e 4: saudável pode pegar fogo se houver vizinho em chamas
                if possui_vizinho_em_chamas(grade, i, j):
                    if rng.random() < probabilidade_propagacao:
                        nova_grade[i, j] = EM_CHAMAS
            # Regra 3: árvore queimada permanece QUEIMADA (já copiada)

    return nova_grade


def executar_simulacao(
    linhas: int = 50,
    colunas: int = 50,
    probabilidade_propagacao: float = 0.7,
    tamanho_foco: int = 1,
    max_geracoes: int = 200,
    semente: int | None = None,
) -> tuple[list[np.ndarray], list[dict[str, int]]]:
    """Executa a simulação completa até o fogo se extinguir ou atingir o limite.

    Args:
        linhas: Quantidade de linhas da grade (padrão: 50).
        colunas: Quantidade de colunas da grade (padrão: 50).
        probabilidade_propagacao: Probabilidade de contágio por geração (padrão: 0.7).
        tamanho_foco: Tamanho da região quadrada incendiada no centro (padrão: 1).
        max_geracoes: Número máximo de gerações a simular (padrão: 200).
        semente: Semente opcional para tornar a simulação reprodutível.

    Returns:
        Tupla `(historico_grades, historico_metricas)`, onde:
        - `historico_grades`: lista com a grade de cada geração (índice = geração).
        - `historico_metricas`: lista com as contagens de estados em cada geração.
    """
    if not 0.0 <= probabilidade_propagacao <= 1.0:
        raise ValueError("probabilidade_propagacao deve estar entre 0.0 e 1.0.")
    if max_geracoes < 0:
        raise ValueError("max_geracoes deve ser maior ou igual a zero.")

    rng = np.random.default_rng(semente)
    grade_atual = iniciar_incendio(criar_floresta(linhas, colunas), tamanho_foco)

    historico_grades = [grade_atual]
    historico_metricas = [contar_estados(grade_atual)]

    for _ in range(max_geracoes):
        if historico_metricas[-1]["em_chamas"] == 0:
            break

        grade_atual = atualizar_grade(
            grade_atual,
            probabilidade_propagacao=probabilidade_propagacao,
            rng=rng,
        )
        historico_grades.append(grade_atual)
        historico_metricas.append(contar_estados(grade_atual))

    return historico_grades, historico_metricas
