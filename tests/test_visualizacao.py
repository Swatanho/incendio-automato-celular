"""Testes unitários para o módulo de visualização com Matplotlib."""

import unittest

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from src.automato import executar_simulacao
from src.visualizacao import _formatar_texto_metricas, criar_animacao


class TestVisualizacao(unittest.TestCase):
    """Valida validações, formatação e o botão Repetir da animação."""

    def tearDown(self):
        plt.close("all")

    def test_formatar_texto_metricas_preserva_probabilidade_decimal(self):
        metricas = {"saudaveis": 2499, "em_chamas": 1, "queimadas": 0}
        texto_inteiro = _formatar_texto_metricas(0, 10, metricas, 0.7)
        texto_decimal = _formatar_texto_metricas(0, 10, metricas, 0.275)

        self.assertIn("Probabilidade: 70%", texto_inteiro)
        self.assertIn("Probabilidade: 27.5%", texto_decimal)

    def test_criar_animacao_valida_entradas(self):
        grades, metricas = executar_simulacao(
            linhas=5, colunas=5, probabilidade_propagacao=1.0, semente=0
        )

        with self.assertRaises(ValueError):
            criar_animacao([], [])
        with self.assertRaises(ValueError):
            criar_animacao(grades, metricas[:-1])
        with self.assertRaises(ValueError):
            criar_animacao(grades, metricas, intervalo_ms=0)
        with self.assertRaises(ValueError):
            criar_animacao(grades, metricas, intervalo_ms=-50)

    def test_botao_repetir_reinicia_e_completa_animacao(self):
        grades, metricas = executar_simulacao(
            linhas=8, colunas=8, probabilidade_propagacao=1.0, semente=42
        )
        total = len(grades) - 1

        fig, anim = criar_animacao(grades, metricas, probabilidade_propagacao=1.0)
        anim._start()
        self.assertIn(f"Geração: 0/{total}", fig.axes[0].get_title())

        # Avança até o fim da primeira execução
        for _ in range(total):
            anim.event_source._on_timer()
        self.assertIn(f"Geração: {total}/{total}", fig.axes[0].get_title())
        self.assertEqual(len(anim.event_source.callbacks), 1)

        # Clica em "Repetir" após concluir e verifica se avança até o fim novamente
        fig._botao_repetir._observers.process("clicked", None)
        self.assertIn(f"Geração: 0/{total}", fig.axes[0].get_title())

        for geracao_esperada in range(1, total + 1):
            anim.event_source._on_timer()
            self.assertIn(f"Geração: {geracao_esperada}/{total}", fig.axes[0].get_title())

        # Clica em "Repetir" no meio da animação e verifica reinício limpo
        fig._botao_repetir._observers.process("clicked", None)
        anim.event_source._on_timer()
        fig._botao_repetir._observers.process("clicked", None)
        self.assertIn(f"Geração: 0/{total}", fig.axes[0].get_title())

        for _ in range(total):
            anim.event_source._on_timer()
        self.assertIn(f"Geração: {total}/{total}", fig.axes[0].get_title())


if __name__ == "__main__":
    unittest.main()
