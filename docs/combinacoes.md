# Combinações de estruturas de dados

## 1. Lista + Lista: Tutores e animais

### Classes envolvidas

- ListaEncadeada
- Tutor
- Animal
- ServicoCadastro

### Métodos envolvidos

- cadastrar_tutor()
- cadastrar_animal()
- buscar_tutor()
- buscar_animal()
- remover_tutor()
- remover_animal()

### Justificativa

A lista externa armazena os tutores cadastrados, enquanto cada tutor possui uma lista encadeada própria de animais. Essa composição representa diretamente a relação de um tutor para vários animais, permitindo crescimento dinâmico.

### Desvantagem de utilizar uma única estrutura

Uma lista única contendo todos os animais e tutores dificultaria a organização das relações, poderia gerar repetição de informações dos tutores e exigiria percorrer registros de animais pertencentes a outros responsáveis.

### Complexidade

Considerando t tutores e a animais do tutor localizado, a busca de um animal possui complexidade temporal O(t + a).

## 2. Fila + Fila: Atendimento prioritário

### Classes envolvidas

- Fila
- Atendimento
- Consultorio
- ServicoAtendimento

### Métodos envolvidos

- registrar_chegada()
- proximo_animal()
- chamar_proximo()
- liberar_consultorio()

### Justificativa

A utilização de duas filas FIFO independentes permite priorizar emergências sem comprometer a ordem de chegada dentro de cada categoria.

O sistema consulta inicialmente a fila emergencial e, caso esteja vazia, utiliza a fila normal.

### Desvantagem de utilizar uma única estrutura

Uma única fila FIFO convencional não permitiria priorizar emergências sem modificar seu comportamento. Seria necessário percorrer ou reorganizar seus elementos para localizar atendimentos prioritários.

### Complexidade

A seleção do próximo animal possui complexidade temporal O(1), pois basta verificar a disponibilidade da fila emergencial e consultar o início da fila correspondente.

A chamada completa possui complexidade O(c), considerando c consultórios, devido à busca por um consultório disponível.

## Combinação 3: Lista + Fila

### Aplicação

Controle de estoque com múltiplos lotes por produto.

### Estruturas utilizadas

Uma lista simplesmente encadeada armazena os produtos cadastrados. Cada produto contém uma fila de lotes organizada cronologicamente pela data de compra.

### Classes envolvidas

- ListaEncadeada
- Fila
- Produto
- Lote
- ServicoEstoque

### Métodos envolvidos

- cadastrar_produto()
- buscar_produto()
- adicionar_lote()
- _inserir_lote_ordenado()
- consumir_produto()
- calcular_valor_consumo()
- descartar_vencidos()
- ajustar_inventario()

### Justificativa

A lista permite armazenar dinamicamente os produtos e localizar um produto específico pelo seu código.

A fila permite consumir os lotes respeitando o comportamento FIFO, retirando primeiro as unidades adquiridas há mais tempo.

A combinação separa o gerenciamento dos produtos do gerenciamento de seus lotes.

### Desvantagem de utilizar uma única estrutura

Uma única fila global misturaria lotes de produtos diferentes, dificultando a retirada de um medicamento específico sem interferir nos demais.

Uma lista única contendo todos os lotes exigiria localizar repetidamente os lotes correspondentes ao produto e controlar manualmente a ordem de consumo.

A combinação Lista + Fila representa melhor as responsabilidades de cada estrutura.

### Complexidade computacional

Considerando p produtos e l lotes do produto selecionado:

- Busca do produto: O(p).
- Consumo completo: O(p + l).
- Inserção cronológica de lote: O(p + l).
- Consulta ao primeiro lote de uma fila: O(1).
- Retirada do primeiro lote da fila: O(1).