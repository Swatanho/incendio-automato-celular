# Documentação dos Prompts Utilizados no Desenvolvimento

Este arquivo registra, em ordem cronológica e de forma integral, todos os prompts fornecidos à inteligência artificial durante o desenvolvimento iterativo do **Simulador de Propagação de Incêndios Florestais utilizando Autômatos Celulares**, incluindo o planejamento em etapas, implementação, depuração, auditoria de código e redação científica.

---

## Prompt 1 — Especificação inicial do projeto e Etapa 1 (Ambiente e estrutura)

```markdown
# Projeto: Simulador de Propagação de Incêndios Florestais utilizando Autômatos Celulares

## 1. Contexto e objetivo

Este projeto é uma atividade acadêmica da disciplina **Autômatos Celulares**, do curso de Sistemas de Informação.

O objetivo é desenvolver um simulador simples de propagação de incêndios florestais utilizando o conceito de autômatos celulares. O programa deverá representar uma floresta em uma grade bidimensional e demonstrar como um incêndio se espalha ao longo do tempo a partir de regras de transição entre células.

A prioridade é desenvolver uma implementação funcional, compreensível e suficientemente fundamentada para uma entrega acadêmica. Não é necessário criar um simulador realista ou um sistema complexo.

## 2. Tecnologias

Utilizar preferencialmente:

- **Python:** linguagem principal.
- **NumPy:** manipulação da grade bidimensional.
- **Matplotlib:** visualização da floresta e da evolução do incêndio.

Evitar bibliotecas e tecnologias adicionais, a menos que sejam realmente necessárias.

## 3. Funcionamento do autômato celular

A floresta será representada por uma grade bidimensional de aproximadamente **50 × 50 células**.

Cada célula poderá assumir um dos três estados:

| Estado | Representação | Significado |
|---|---:|---|
| Árvore saudável | 0 | Árvore que ainda não foi atingida pelo fogo. |
| Árvore em chamas | 1 | Árvore atualmente incendiada. |
| Árvore queimada | 2 | Árvore cujo fogo já se extinguiu. |

### Regras de transição

A cada geração da simulação, todas as células devem ter seus estados atualizados de acordo com as seguintes regras:

1. **Árvore saudável:** se possuir pelo menos uma árvore em chamas em sua vizinhança, poderá pegar fogo.
2. **Árvore em chamas:** transforma-se em árvore queimada na geração seguinte.
3. **Árvore queimada:** permanece queimada durante toda a simulação.
4. **Árvore saudável sem vizinhos em chamas:** permanece saudável.

A propagação do fogo deverá utilizar uma probabilidade configurável. Por exemplo, uma árvore saudável adjacente ao fogo poderá ter 70% de chance de incendiar-se.

A vizinhança utilizada deverá ser a de Moore, considerando as oito células ao redor de cada célula (incluindo diagonais).

A atualização deverá ser **síncrona**: todas as novas condições devem ser calculadas com base no estado da grade anterior, evitando que uma célula atualizada influencie outras células na mesma geração.

## 4. Inicialização e execução

A simulação deverá:

- Criar uma floresta inicialmente composta por árvores saudáveis.
- Iniciar o incêndio em uma célula ou pequena região próxima ao centro da grade.
- Executar as gerações sucessivamente, aplicando as regras de transição.
- Permitir observar visualmente a propagação do incêndio.
- Encerrar quando não houver mais árvores em chamas ou quando atingir um limite máximo de gerações.

## 5. Visualização e resultados

Utilizar Matplotlib para apresentar a grade com cores distintas para cada estado.

A visualização deverá permitir acompanhar a evolução do incêndio ao longo das gerações. Também é interessante apresentar informações simples, como:

- Número de árvores saudáveis.
- Número de árvores em chamas.
- Número de árvores queimadas.
- Geração atual da simulação.

Não é necessário desenvolver interface gráfica elaborada. Uma visualização simples e funcional é suficiente.

## 6. Escopo e restrições

Manter o projeto propositalmente simples.

**Não implementar nesta versão:**

- Simulação de vento, umidade, relevo ou condições climáticas.
- Diferentes espécies de árvores.
- Modelos físicos complexos de combustão.
- Sistemas de salvamento de simulações.
- Funcionalidades que não contribuam diretamente para demonstrar o funcionamento do autômato celular.

Priorizar código organizado, legível e comentado, com separação razoável entre inicialização, atualização das células, execução e visualização.

## 7. Entrega acadêmica

O projeto deverá atender às seguintes exigências da disciplina:

1. **Código-fonte:** disponibilizado em um repositório GitHub.
2. **Artigo científico:** documento entre 2 e 6 páginas, explicando a relevância do projeto, seu objetivo, metodologia, regras do autômato celular e resultados observados. (Faremos isso depois)

O artigo poderá seguir uma estrutura científica simples:

- Resumo.
- Introdução.
- Metodologia.
- Resultados e discussão.
- Conclusão.
- Referências.

## 8. Orientações para o desenvolvimento com IA

Desenvolva o projeto em etapas pequenas e verificáveis, em vez de gerar todo o sistema de uma só vez.

Sugestão de etapas:

1. Preparar o ambiente e a estrutura do projeto.
2. Implementar a grade e os estados das células.
3. Implementar as regras de transição e a vizinhança de Moore.
4. Implementar a propagação probabilística do incêndio.
5. Criar a visualização com Matplotlib.
6. Executar testes e gerar resultados para o artigo.
7. Organizar a documentação e o repositório.

Explique as decisões técnicas e os conceitos utilizados durante o desenvolvimento. Não introduza funcionalidades adicionais sem necessidade. O foco é produzir um projeto pequeno, funcional e que o estudante consiga compreender e explicar.
```

**Resultado resumido:** Criação do ambiente virtual `.venv` (Python 3.11.6), instalação de `numpy` e `matplotlib`, e criação de `requirements.txt`, `.gitignore` e `src/__init__.py`.

---

## Prompt 2 — Etapa 2 (Grade e estados das células)

```text
Avance para a etapa 2
```

**Resultado resumido:** Implementação das constantes de estado (`SAUDAVEL`, `EM_CHAMAS`, `QUEIMADA`), `criar_floresta`, `iniciar_incendio` e `contar_estados` em `src/automato.py`, com verificação em grade 50 × 50.

---

## Prompt 3 — Etapa 3 (Regras de transição e vizinhança de Moore)

```text
Avancemos
```

**Resultado resumido:** Implementação de `VIZINHOS_MOORE`, `possui_vizinho_em_chamas` (com condição de contorno fixa) e atualização síncrona determinística em `atualizar_grade`, verificada em grade 5 × 5 e em testes de borda.

---

## Prompt 4 — Etapa 4 (Propagação probabilística e laço de simulação)

```text
Avancemos
```

**Resultado resumido:** Inclusão da probabilidade configurável com `np.random.default_rng` em `atualizar_grade` e implementação de `executar_simulacao` com critérios de parada (extinção ou limite de gerações) e reprodutibilidade por semente.

---

## Prompt 5 — Etapa 5 (Visualização com Matplotlib)

```text
Avance
```

**Resultado resumido:** Criação de `src/visualizacao.py` com mapa de cores fixo (`ListedColormap`), métricas dinâmicas e animação `FuncAnimation`, além da interface de linha de comando em `main.py`.

---

## Prompt 6 — Dúvida sobre execução no terminal Windows

```text
Dá pra executar pelo cmd ou somente pelo powershell?
```

**Resultado resumido:** Esclarecimento dos comandos equivalentes de execução direta e ativação do `.venv` no CMD (`activate.bat`) e no PowerShell.

---

## Prompt 7 — Melhoria de usabilidade na visualização (botão Repetir)

```text
Antes de avançarmos, pode colocar um botão no matplotlib para repetir a visualização?
```

**Resultado resumido:** Adição do widget nativo `matplotlib.widgets.Button` ("Repetir") na janela de visualização.

---

## Prompt 8 — Relato e correção de bug no botão Repetir

```text
Bug identificado: ao pressionar o botão de repetir, a execução fica travada no frame 1 e o código não continua
```

**Resultado resumido:** Diagnóstico na implementação interna do `TimerBase._on_timer` / `FuncAnimation` (que removia o callback ao encerrar uma sequência finita com `repeat=False`) e correção usando controle explícito de índice de geração com `itertools.count()`, `animacao.pause()` e `animacao.resume()`.

---

## Prompt 9 — Etapa 6 (Testes automatizados e experimentos para o artigo)

```text
Vamos para a etapa 6
```

**Resultado resumido:** Criação da suíte `tests/test_automato.py` (11 testes) e do script `experimentos.py` (300 simulações distribuídas entre *p* = 10% e *p* = 100%), gerando tabela CSV e três figuras de alta resolução em `resultados/`.

---

## Prompt 10 — Auditoria minuciosa do código

```text
Vamos manter a etapa 7 em standby por enquanto. Quero que você faça uma auditoria minuciosa do código.
```

**Resultado resumido:** Revisão linha a linha de todos os módulos e testes sob `python -W error`, identificando 7 pontos de melhoria em validação antecipada (`max_geracoes=0`, `--intervalo <= 0`), tratamento limpo de erros na CLI, caminho absoluto relativo ao arquivo em `experimentos.py`, formatação decimal de probabilidades, acoplamento de constantes de estado e cobertura de testes para a visualização.

---

## Prompt 11 — Aplicação dos ajustes da auditoria

```text
Aplique os ajustes
```

**Resultado resumido:** Aplicação integral dos 7 ajustes em `src/automato.py`, `src/visualizacao.py`, `main.py`, `experimentos.py` e ampliação da suíte para 16 testes unitários (incluindo `tests/test_visualizacao.py` com regressão do botão Repetir).

---

## Prompt 12 — Etapa 7 (Artigo científico, documentação de prompts e repositório)

```text
Vamos para a etapa 7 (Artigo modelo Nature 'Scientific Report' ou Science).

Ponto de Atenção: 
Documentação dos prompts: disponibilizar os textos dos prompts utilizados com inteligência artificial durante o desenvolvimento. Salve em um arquivo prompts.md em uma pasta Artigos.
```

**Resultado resumido:** Redação do artigo científico em formato inspirado na *Nature Scientific Reports* em LaTeX e PDF (`Artigos/artigo_cientifico.tex` e `Artigos/artigo_cientifico.pdf`), criação deste registro de prompts (`Artigos/prompts.md`), elaboração do `README.md` e organização final do repositório Git.
