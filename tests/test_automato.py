"""Testes unitários para o núcleo do autômato celular de incêndios florestais."""

import unittest

import numpy as np

from src.automato import (
    EM_CHAMAS,
    QUEIMADA,
    SAUDAVEL,
    atualizar_grade,
    contar_estados,
    criar_floresta,
    executar_simulacao,
    iniciar_incendio,
    possui_vizinho_em_chamas,
)


class TestAutomatoIncendio(unittest.TestCase):
    """Valida a inicialização, vizinhança de Moore, sincronia e regras."""

    def test_criar_floresta_dimensoes_e_estado_inicial(self):
        grade = criar_floresta(50, 50)
        self.assertEqual(grade.shape, (50, 50))
        self.assertEqual(grade.dtype, np.int8)
        self.assertEqual(
            contar_estados(grade),
            {"saudaveis": 2500, "em_chamas": 0, "queimadas": 0},
        )

    def test_criar_floresta_dimensoes_invalidas(self):
        with self.assertRaises(ValueError):
            criar_floresta(0, 50)
        with self.assertRaises(ValueError):
            criar_floresta(50, -1)

    def test_iniciar_incendio_central_nao_altera_original(self):
        floresta = criar_floresta(50, 50)
        com_fogo = iniciar_incendio(floresta, tamanho_foco=1)

        self.assertEqual(floresta[25, 25], SAUDAVEL)
        self.assertEqual(com_fogo[25, 25], EM_CHAMAS)
        self.assertEqual(
            contar_estados(com_fogo),
            {"saudaveis": 2499, "em_chamas": 1, "queimadas": 0},
        )

    def test_iniciar_incendio_regiao_3x3(self):
        floresta = criar_floresta(50, 50)
        com_fogo = iniciar_incendio(floresta, tamanho_foco=3)
        self.assertEqual(
            contar_estados(com_fogo),
            {"saudaveis": 2491, "em_chamas": 9, "queimadas": 0},
        )

    def test_iniciar_incendio_foco_invalido(self):
        floresta = criar_floresta(10, 10)
        with self.assertRaises(ValueError):
            iniciar_incendio(floresta, tamanho_foco=0)
        with self.assertRaises(ValueError):
            iniciar_incendio(floresta, tamanho_foco=11)

    def test_vizinhanca_de_moore_inclui_diagonais_e_respeita_bordas(self):
        grade = criar_floresta(5, 5)
        grade[2, 2] = EM_CHAMAS

        # Todas as 8 células ao redor de (2, 2), incluindo diagonais, detectam fogo
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if di == 0 and dj == 0:
                    continue
                self.assertTrue(possui_vizinho_em_chamas(grade, 2 + di, 2 + dj))

        # Células fora da vizinhança de Moore não detectam fogo
        self.assertFalse(possui_vizinho_em_chamas(grade, 0, 0))
        self.assertFalse(possui_vizinho_em_chamas(grade, 4, 4))

        # Condição de contorno fixa: fogo no canto (0, 0) não alcança o canto oposto (4, 4)
        canto = criar_floresta(5, 5)
        canto[0, 0] = EM_CHAMAS
        self.assertTrue(possui_vizinho_em_chamas(canto, 1, 1))
        self.assertFalse(possui_vizinho_em_chamas(canto, 4, 4))
        self.assertFalse(possui_vizinho_em_chamas(canto, 0, 4))

    def test_atualizacao_sincrona_e_regras_deterministicas(self):
        # Com p=1.0 em uma grade 5x5 e foco no centro (2, 2):
        # G0: 1 em chamas -> G1: 8 em chamas, 1 queimada -> G2: 16 em chamas, 9 queimadas -> G3: 25 queimadas
        g0 = iniciar_incendio(criar_floresta(5, 5), tamanho_foco=1)
        g1 = atualizar_grade(g0, probabilidade_propagacao=1.0, rng=np.random.default_rng(0))
        g2 = atualizar_grade(g1, probabilidade_propagacao=1.0, rng=np.random.default_rng(0))
        g3 = atualizar_grade(g2, probabilidade_propagacao=1.0, rng=np.random.default_rng(0))

        self.assertEqual(g1[2, 2], QUEIMADA)
        self.assertEqual(contar_estados(g1), {"saudaveis": 16, "em_chamas": 8, "queimadas": 1})
        self.assertEqual(contar_estados(g2), {"saudaveis": 0, "em_chamas": 16, "queimadas": 9})
        self.assertEqual(contar_estados(g3), {"saudaveis": 0, "em_chamas": 0, "queimadas": 25})

    def test_arvore_queimada_permanece_queimada(self):
        grade = criar_floresta(3, 3)
        grade[1, 1] = QUEIMADA
        grade[1, 2] = EM_CHAMAS
        proxima = atualizar_grade(grade, probabilidade_propagacao=1.0, rng=np.random.default_rng(0))
        self.assertEqual(proxima[1, 1], QUEIMADA)

    def test_probabilidade_zero_extingue_imediatamente(self):
        _, metricas = executar_simulacao(
            linhas=20, colunas=20, probabilidade_propagacao=0.0, semente=42
        )
        self.assertEqual(len(metricas), 2)
        self.assertEqual(metricas[-1], {"saudaveis": 399, "em_chamas": 0, "queimadas": 1})

    def test_probabilidade_invalida_lanca_erro(self):
        grade = criar_floresta(5, 5)
        with self.assertRaises(ValueError):
            atualizar_grade(grade, probabilidade_propagacao=-0.1)
        with self.assertRaises(ValueError):
            atualizar_grade(grade, probabilidade_propagacao=1.1)

    def test_reprodutibilidade_com_mesma_semente(self):
        grades_a, metricas_a = executar_simulacao(probabilidade_propagacao=0.7, semente=123)
        grades_b, metricas_b = executar_simulacao(probabilidade_propagacao=0.7, semente=123)

        self.assertEqual(metricas_a, metricas_b)
        self.assertEqual(len(grades_a), len(grades_b))
        self.assertTrue(np.array_equal(grades_a[-1], grades_b[-1]))

    def test_limite_maximo_de_geracoes(self):
        grades, metricas = executar_simulacao(
            linhas=50,
            colunas=50,
            probabilidade_propagacao=1.0,
            max_geracoes=5,
            semente=42,
        )
        # Geração 0 + 5 atualizações = 6 registros
        self.assertEqual(len(grades), 6)
        self.assertGreater(metricas[-1]["em_chamas"], 0)

    def test_executar_simulacao_max_geracoes_zero_e_validacoes(self):
        grades, metricas = executar_simulacao(
            linhas=10, colunas=10, probabilidade_propagacao=0.7, max_geracoes=0
        )
        self.assertEqual(len(grades), 1)
        self.assertEqual(metricas[0], {"saudaveis": 99, "em_chamas": 1, "queimadas": 0})

        with self.assertRaises(ValueError):
            executar_simulacao(max_geracoes=-1)
        with self.assertRaises(ValueError):
            executar_simulacao(probabilidade_propagacao=1.5, max_geracoes=0)


if __name__ == "__main__":
    unittest.main()
