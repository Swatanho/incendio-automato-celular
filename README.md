# Simulador de Propagação de Incêndios Florestais utilizando Autômatos Celulares

Atividade acadêmica da disciplina **Autômatos Celulares** (Curso de Sistemas de Informação). O projeto implementa um autômato celular bidimensional probabilístico em Python para simular e analisar a propagação de incêndios em uma floresta representada por uma grade 50 × 50.

## Visão geral do modelo

Cada célula da grade assume um de três estados discretos (`np.int8`):

| Estado | Código | Cor na visualização | Significado |
|---|---:|---|---|
| Árvore saudável | `0` | Verde (`#2E7D32`) | Árvore não atingida pelo fogo |
| Árvore em chamas | `1` | Laranja-avermelhado (`#FF5722`) | Árvore atualmente incendiada |
| Árvore queimada | `2` | Cinza escuro (`#37474F`) | Árvore cujo fogo já se extinguiu |

### Regras de transição (atualização síncrona + vizinhança de Moore)

A cada geração, todas as células são atualizadas simultaneamente a partir do estado da grade anterior, considerando os **8 vizinhos de Moore** (ortogonais + diagonais) com condição de contorno fixa:

1. **Árvore saudável com pelo menos um vizinho em chamas:** incendeia-se (`1`) com probabilidade configurável `p` (padrão: `70%`).
2. **Árvore em chamas:** transforma-se em árvore queimada (`2`) na geração seguinte.
3. **Árvore queimada:** permanece queimada (`2`) até o fim da simulação.
4. **Árvore saudável sem vizinhos em chamas:** permanece saudável (`0`).

## Estrutura do repositório

```text
.
├── main.py                       # Ponto de entrada interativo (CLI + animação)
├── experimentos.py               # Script reprodutível de experimentos (300 execuções)
├── requirements.txt              # Dependências (NumPy e Matplotlib)
├── src/
│   ├── __init__.py
│   ├── automato.py               # Grade, estados, vizinhança de Moore e transição síncrona
│   └── visualizacao.py           # Animação Matplotlib com métricas e botão "Repetir"
├── tests/
│   ├── test_automato.py          # Testes unitários do núcleo do autômato
│   └── test_visualizacao.py      # Testes da visualização e do botão "Repetir"
├── resultados/                   # Figuras e CSV gerados por experimentos.py
│   ├── evolucao_espacial.png
│   ├── curvas_estados.png
│   ├── impacto_probabilidade.png
│   └── tabela_experimentos.csv
└── Artigos/
    ├── artigo_cientifico.tex     # Artigo científico em LaTeX (modelo Nature Scientific Reports)
    ├── artigo_cientifico.pdf     # Artigo científico compilado em PDF
    └── prompts.md                # Documentação integral dos prompts usados com IA
```

## Requisitos e instalação

- **Python 3.11+**
- **NumPy** (`>=1.26.0`)
- **Matplotlib** (`>=3.8.0`)

Crie e ative o ambiente virtual e instale as dependências:

**Windows (PowerShell):**
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Windows (CMD):**
```cmd
py -3.11 -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
```

## Como executar

### 1. Simulação interativa com visualização animada
```bash
python main.py
```
A janela do Matplotlib exibe a propagação geração a geração, as contagens em tempo real e um botão **Repetir** para reiniciar a animação.

#### Parâmetros opcionais de linha de comando

| Parâmetro | Padrão | Descrição |
|---|---:|---|
| `--linhas` | `50` | Número de linhas da grade |
| `--colunas` | `50` | Número de colunas da grade |
| `--probabilidade` | `0.7` | Probabilidade de propagação entre `0.0` e `1.0` |
| `--foco` | `1` | Tamanho do foco inicial quadrado no centro |
| `--max-geracoes` | `200` | Limite máximo de gerações |
| `--semente` | `None` | Semente aleatória para reproduzir uma execução |
| `--intervalo` | `150` | Intervalo entre quadros na animação (ms) |

Exemplo com probabilidade 50% e semente reprodutível:
```bash
python main.py --probabilidade 0.5 --semente 42
```

### 2. Executar os testes automatizados
```bash
python -m unittest discover -s tests -v
```

### 3. Reproduzir os experimentos e gráficos do artigo
```bash
python experimentos.py
```

## Resultados em destaque

![Evolução espacial do incêndio](resultados/evolucao_espacial.png)

![Impacto da probabilidade de propagação](resultados/impacto_probabilidade.png)

Os experimentos completos (30 execuções por probabilidade entre 10% e 100%) evidenciam uma **transição de fase em torno de `p = 30%`**, detalhada no [artigo científico (PDF)](Artigos/artigo_cientifico.pdf) ([fonte LaTeX](Artigos/artigo_cientifico.tex)) e na tabela [resultados/tabela_experimentos.csv](resultados/tabela_experimentos.csv).

## Documentação acadêmica

- **Artigo científico (modelo Nature *Scientific Reports*):** [PDF](Artigos/artigo_cientifico.pdf) | [LaTeX](Artigos/artigo_cientifico.tex)
- **Registro dos prompts utilizados com IA:** [Artigos/prompts.md](Artigos/prompts.md)
