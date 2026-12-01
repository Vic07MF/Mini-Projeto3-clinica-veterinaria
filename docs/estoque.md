# Controle de estoque

## Objetivo

Gerenciar medicamentos, vacinas e materiais veterinários, incluindo compras, lotes, fornecedores, preços, validade, consumo e ajustes de inventário.

## Estruturas de dados

O estoque utiliza uma lista simplesmente encadeada de produtos. Cada produto possui uma fila encadeada de lotes.

Os registros de consumo, perda e ajuste também são armazenados em listas encadeadas próprias.

## Organização dos lotes

Os lotes são mantidos em ordem cronológica de compra.

Quando um lote é cadastrado retroativamente, uma fila auxiliar permite posicioná-lo corretamente sem utilizar estruturas nativas de ordenação.

## Consumo FIFO

A saída de produtos respeita a ordem de compra dos lotes, consumindo primeiro o mais antigo.

Quando a quantidade solicitada supera o saldo de um lote, o consumo continua no próximo.

Antes da baixa, o sistema verifica a disponibilidade total de unidades válidas.

## Validade e perdas

Lotes vencidos são descartados e registrados como perdas financeiras, considerando o preço de compra.

Todos os lotes são verificados, pois a ordem de validade pode ser diferente da ordem de compra.

## Ajuste de inventário

O sistema permite corrigir a quantidade de um lote mediante justificativa.

As correções são registradas no histórico de ajustes. Reduções também são contabilizadas como perdas.

## Estoque mínimo

Cada produto possui uma quantidade mínima configurável.

O alerta é emitido quando a quantidade de unidades válidas fica abaixo desse limite.

## Valores financeiros

Os preços são armazenados utilizando Decimal, evitando imprecisões comuns de números de ponto flutuante.

O preço de venda é definido por lote, permitindo calcular o valor real das unidades consumidas.

## Classes envolvidas

- ListaEncadeada
- Fila
- Produto
- Lote
- CategoriaProduto
- RegistroPerda
- RegistroConsumo
- RegistroAjuste
- ServicoEstoque

## Complexidades

Considerando p produtos, l lotes de um produto e L lotes de todo o estoque:

| Operação | Complexidade |
|---|---|
| Busca de produto | O(p) |
| Cadastro de produto | O(p) |
| Inserção de lote | O(p + l) |
| Busca de lote | O(p + l) |
| Consumo FIFO | O(p + l) |
| Ajuste de inventário | O(p + l) |
| Descarte geral de vencidos | O(p + L) |
| Listagem de alertas | O(p + L) |
| Total de produtos | O(1) |

A reorganização de lotes utiliza uma fila auxiliar com espaço O(l).

## Integração com o prontuário

O serviço disponibiliza operações separadas para simulação do valor e baixa efetiva do estoque, permitindo validar os medicamentos antes do fechamento do prontuário.