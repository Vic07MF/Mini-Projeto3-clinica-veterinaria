# Beli — Sistema de Gestão Veterinária

**Cuidado em cada atendimento.**

Projeto acadêmico da disciplina de Estrutura de Dados do curso de Inteligência Artificial da Fatec Rio Claro.

link explicativo: https://youtu.be/Ti89gD0tHFk?si=JLxiuOd9jxXLLfSs

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white) ![Interface](https://img.shields.io/badge/Interface-CustomTkinter-174E47) ![Testes](https://img.shields.io/badge/Testes-147_aprovados-398B80)

## Sobre o projeto

O Beli é um sistema desktop de gestão veterinária que integra o cadastro de pacientes, a organização dos atendimentos, o diagnóstico clínico, o controle de estoque, os prontuários e os pagamentos. Seu nome surgiu da união dos nomes Bella e Lili, minhas cachorras, que inspiraram a identidade do projeto.

O objetivo acadêmico é demonstrar a aplicação de estruturas de dados implementadas manualmente, associando suas propriedades e complexidades computacionais às necessidades de um sistema realista.

## Funcionalidades

| Módulo | Funcionalidades |
|---|---|
| Dashboard | Indicadores de atendimento, estoque e financeiro |
| Tutores e animais | Cadastro, busca e remoção; associação de animais aos tutores |
| Atendimento | Registro de chegada, queixa e prioridade; filas normais e emergenciais |
| Consultórios | Controle de ocupação e indicação do próximo paciente |
| Diagnóstico | Árvore anatômica N-ária, estados de saúde, parâmetros clínicos, observações e exames |
| Estoque | Produtos, lotes FIFO, validade, perdas, ajustes e alertas de quantidade mínima |
| Prontuários | Registro de medicamentos, procedimentos, diagnóstico e alta |
| Financeiro | Pagamentos por PIX, dinheiro ou cartão, com parcelamento no cartão |
| Histórico | Consulta de atendimentos, pagamentos, consumos, perdas e ajustes |

## Tecnologias

- Python: linguagem principal.
- CustomTkinter e Tkinter/ttk: interface gráfica desktop.
- `decimal` e `datetime`: valores monetários e datas.
- `unittest`: testes automatizados.
- Git e GitHub: versionamento incremental e integração por pull requests.

## Instalação e execução

Pré-requisitos: Python 3 com Tkinter e Git instalados.

```powershell
git clone https://github.com/Vic07MF/Mini-Projeto3-clinica-veterinaria.git
cd Mini-Projeto3-clinica-veterinaria
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Para iniciar com dados demonstrativos:

```powershell
python main.py --demo
```

Para iniciar sem dados demonstrativos:

```powershell
python main.py
```

## Arquitetura

```text
Mini-Projeto3-clinica-veterinaria/
├── estruturas/     # Implementações genéricas das estruturas de dados
├── modelos/        # Entidades e estados do domínio veterinário
├── servicos/       # Regras de negócio e integração
├── interface/      # Telas, componentes e tema visual
├── tests/          # Testes unitários e de integração
├── docs/           # Documentação técnica
├── main.py         # Ponto de entrada
└── requirements.txt
```

A interface utiliza os serviços, que manipulam os modelos e as estruturas de dados. A classe `Clinica`, em `servicos/clinica.py`, coordena os módulos. As estruturas genéricas não dependem das regras veterinárias nem da interface.

## Estruturas de dados próprias

| Estrutura | Classe | Aplicação |
|---|---|---|
| Lista simplesmente encadeada | `ListaEncadeada` | Tutores, animais, produtos, prontuários e históricos |
| Fila encadeada FIFO | `Fila` | Atendimento e lotes de estoque |
| Árvore N-ária | `ArvoreNAria`, `NoArvore` | Hierarquia anatômica do diagnóstico |

As listas e filas utilizam nós encadeados, com referências ao início e ao fim. A árvore admite múltiplos filhos por nó, armazenados em listas encadeadas próprias. Não é uma árvore binária de busca: sua organização representa relações anatômicas, não uma ordenação por chave.

## Combinações de estruturas de dados

### 1. Fila + Fila — prioridade de atendimento

**Classes:** `Fila`, `ServicoAtendimento`.

**Métodos:** `registrar_chegada()`, `proximo_animal()`, `chamar_proximo()`.

O serviço mantém uma fila normal e uma fila emergencial. A próxima chamada consulta primeiro a fila emergencial; quando vazia, consulta a normal. A ordem FIFO é preservada dentro de cada categoria.

**Justificativa:** permite selecionar a prioridade em O(1), sem percorrer todos os pacientes. Uma única fila FIFO não priorizaria emergências; uma fila única reorganizada exigiria busca ou inserção especial, potencialmente linear. Uma limitação da política é a possibilidade de espera prolongada dos pacientes normais quando chegam muitas emergências.

### 2. Lista + Fila — produtos e lotes

**Classes:** `ListaEncadeada`, `Fila`, `Produto`, `Lote`, `ServicoEstoque`.

**Métodos:** `cadastrar_produto()`, `buscar_produto()`, `adicionar_lote()`, `_inserir_lote_ordenado()`, `consumir_produto()`, `descartar_vencidos()`.

Os produtos são mantidos em uma lista encadeada. Cada produto possui uma fila própria de lotes, organizada pela data de compra, do mais antigo ao mais recente. O consumo utiliza os lotes válidos mais antigos primeiro; lotes vencidos são descartados e registrados como perdas.

**Justificativa:** a lista permite localizar produtos e a fila expressa a política FIFO de cada produto. Uma fila única de todos os lotes misturaria produtos e dificultaria a busca e o consumo seletivo. Uma lista única poderia reproduzir a política, mas exigiria controles adicionais para manter a ordem e identificar os lotes de cada produto. A inserção retroativa por data exige reconstrução da fila e não é O(1).

### 3. Lista + Lista — tutores e animais

**Classes:** `ListaEncadeada`, `Tutor`, `Animal`, `ServicoCadastro`.

**Métodos:** `cadastrar_tutor()`, `buscar_tutor()`, `cadastrar_animal()`, `buscar_animal()`, `remover_tutor()`, `remover_animal()`.

Uma lista principal armazena tutores; cada tutor possui uma lista dinâmica de seus animais. A busca por animal utiliza o CPF do tutor e o nome do paciente.

**Justificativa:** representa diretamente a relação um-para-muitos, sem impor quantidade fixa de animais. Uma lista plana de animais com dados repetidos dos tutores geraria redundância e dificultaria alterações cadastrais; uma lista plana heterogênea exigiria filtragem e controle manual das associações.

## Diagnóstico com árvore N-ária

A árvore anatômica contém 41 nós, dos quais 31 são folhas. A raiz representa o animal, seguida de categorias anatômicas e estruturas específicas. As folhas possuem códigos identificadores. Cada estrutura pode ser marcada como não avaliada, saudável ou alterada.

A travessia em pré-ordem visita o nó antes dos filhos, permitindo apresentar a hierarquia com indentação. Cada atendimento possui seu próprio diagnóstico, evitando o compartilhamento indevido de estados entre pacientes.

## Análise de complexidade — Big O

As complexidades abaixo consideram o pior caso, operações de comparação de tamanho limitado e desconsideram o custo de renderização gráfica.

| Estrutura | Operação | Tempo |
|---|---|---|
| Lista encadeada | `inserir()` no fim | O(1) |
| Lista encadeada | `buscar()`, `remover()`, percorrer | O(n) |
| Lista encadeada | tamanho, verificar se vazia | O(1) |
| Fila | `enfileirar()`, `desenfileirar()`, `consultar()` | O(1) |
| Fila | percorrer | O(n) |
| Árvore N-ária | `adicionar_filho()` | O(1) |
| Árvore N-ária | `pre_ordem()`, `buscar()` | O(n) para a hierarquia de profundidade limitada do Beli |

Na implementação recursiva com `yield from`, a propagação dos valores pelos níveis pode atingir O(nh) em uma árvore genérica, sendo h sua altura. A pilha de recursão utiliza O(h) de espaço auxiliar. O armazenamento das estruturas é O(n).

### Operações dos serviços

| Operação | Tempo |
|---|---|
| Buscar ou cadastrar tutor | O(t) |
| Buscar, cadastrar ou remover animal | O(t + a) |
| Consultar próximo paciente nas filas | O(1) |
| Registrar chegada, incluindo verificação de duplicidade | O(t + a + f + c) |
| Chamar próximo paciente, incluindo busca de consultório livre | O(c) |
| Buscar ou cadastrar produto | O(p) |
| Inserir lote em ordem cronológica | O(p + l) |
| Calcular valor ou consumir produto | O(p + l) |
| Ajustar inventário de um lote | O(p + l) |
| Descartar vencidos ou consultar alertas de todos os produtos | O(p + L) |
| Buscar prontuário | O(r) |
| Adicionar medicamento ao prontuário | O(r + m + p + l) |
| Calcular total de um prontuário | O(m + d) |
| Fechar prontuário no serviço financeiro | O(r + mp + Lm + m + d) |
| Buscar pagamento ou calcular receita total | O(q) |
| Filtrar registros de consumo | O(k) |

Legenda: t = tutores; a = animais do tutor; f = pacientes nas filas; c = consultórios; p = produtos; l = lotes do produto; L = lotes de todos os produtos; r = prontuários; m = medicamentos do prontuário; d = procedimentos; Lm = soma dos lotes dos produtos envolvidos no fechamento; q = pagamentos; k = registros de consumo.

A seleção entre as duas filas é constante, mas iniciar um atendimento completo envolve outras buscas. Analogamente, retirar um lote da fila é constante, mas localizar o produto e processar vários lotes não é. A reconstrução de uma fila de lotes utiliza O(l) de espaço auxiliar.

## Fluxo integrado

1. Cadastrar tutor e animal.
2. Registrar chegada e prioridade.
3. Selecionar o próximo paciente quando houver consultório livre.
4. Iniciar atendimento e abrir prontuário.
5. Registrar diagnóstico, exames, medicamentos e procedimentos.
6. Conceder alta veterinária.
7. Conferir valores e registrar pagamento.
8. Efetuar baixa dos medicamentos por FIFO, registrar consumo, fechar prontuário e liberar consultório.

Os medicamentos registrados antes do fechamento possuem valores estimados. A baixa definitiva ocorre no fechamento, após nova verificação de disponibilidade, para evitar descontos indevidos quando itens são removidos de um prontuário ainda aberto. Não há reserva exclusiva de estoque durante o atendimento.

## Testes automatizados

```powershell
python -m unittest discover -s tests -v
```

| Módulo | Testes |
|---|---:|
| Lista encadeada | 8 |
| Fila | 7 |
| Árvore N-ária | 8 |
| Cadastro | 10 |
| Atendimento | 10 |
| Diagnóstico | 30 |
| Estoque | 29 |
| Prontuário e financeiro | 29 |
| Integração da clínica | 16 |
| **Total** | **147** |

Na execução registrada durante a validação, os 147 testes passaram. Eles cobrem operações básicas, casos inválidos, prioridade, FIFO, perdas, pagamentos e integração. A interface gráfica também é submetida a testes manuais; os testes automatizados não equivalem a cobertura integral das telas.

## Documentação técnica

- [Combinações de estruturas de dados](docs/combinacoes.md)
- [Diagnóstico veterinário](docs/diagnostico.md)
- [Controle de estoque](docs/estoque.md)
- [Prontuários, pagamentos e consumo](docs/prontuario-financeiro.md)
- [Integração central](docs/integracao.md)

## Limitações e escopo

- Os dados são armazenados em memória e não persistem após o encerramento.
- O sistema é um protótipo acadêmico, sem autenticação, controle de acesso ou suporte multiusuário.
- Os pagamentos são registros internos, sem integração com instituições financeiras.
- A árvore de diagnóstico organiza avaliações registradas pelo usuário; não realiza diagnóstico clínico automático.
- Não há garantia transacional de banco de dados nem reserva de estoque concorrente.

**Victória Maiorino Fornel** — Inteligência Artificial, Fatec Rio Claro.

Projeto acadêmico de Estrutura de Dados — 2026.
