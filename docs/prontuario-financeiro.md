# Prontuários, pagamentos e consumo

## Objetivo

Gerenciar o ciclo clínico e financeiro do atendimento veterinário, conectando diagnóstico, medicamentos, procedimentos, alta, estoque e pagamento.

## Estruturas de dados utilizadas

- Lista encadeada de prontuários.
- Lista encadeada de medicamentos por prontuário.
- Lista encadeada de procedimentos por prontuário.
- Lista encadeada de pagamentos.
- Lista encadeada de registros de consumo.
- Árvore N-ária de diagnóstico associada ao atendimento.
- Lista de produtos com filas de lotes para consumo FIFO.

## Estados do prontuário

O prontuário possui três estados: Aberto, Alta e Fechado.

Durante o estado Aberto, medicamentos e procedimentos podem ser adicionados, alterados ou removidos.

Após a alta, o prontuário aguarda pagamento. Caso necessário, pode ser reaberto antes do fechamento.

O fechamento exige alta veterinária e registro do pagamento.

## Controle de medicamentos

Cada medicamento é identificado pelo código do produto cadastrado no estoque.

Inclusões repetidas atualizam a quantidade existente no prontuário.

A disponibilidade e o valor são estimados durante a inclusão. A baixa definitiva ocorre no fechamento, respeitando a ordem FIFO dos lotes.

## Pagamentos

São aceitos PIX, cartão e dinheiro. Somente cartão permite parcelamento.

Cada pagamento registra o pagador, prontuário, forma de pagamento, parcelas, valor dos medicamentos, valor dos procedimentos, total e data.


## Histórico de consumo

Cada saída de estoque é associada ao tutor, animal, prontuário, produto, lote, quantidade e valor.

Isso permite rastrear os medicamentos consumidos por paciente.

## Classes envolvidas

- Prontuario
- EstadoProntuario
- MedicamentoProntuario
- Procedimento
- ServicoProntuario
- Pagamento
- FormaPagamento
- ConsumoPaciente
- ServicoFinanceiro
- ServicoEstoque
- ListaEncadeada

## Complexidades computacionais

Considerando r prontuários, m medicamentos, d procedimentos, p produtos, l lotes de um produto, L lotes dos produtos utilizados, f pagamentos e c registros de consumo:

| Operação | Complexidade |
|---|---|
| Abrir ou buscar prontuário | O(r) |
| Adicionar medicamento | O(r + m + p + l) |
| Remover medicamento | O(r + m) |
| Adicionar procedimento | O(r) |
| Remover procedimento | O(r + d) |
| Calcular total | O(m + d) |
| Conceder alta | O(r) |
| Fechar prontuário | O(r + mp + L + m + d) |
| Buscar pagamento | O(f) |
| Calcular receita | O(f) |
| Consultar histórico de consumo | O(c) |

##  Decisões técnicas

O sistema utiliza armazenamento em memória e execução sequencial.

A baixa definitiva ocorre no fechamento do prontuário, evitando retirar medicamentos posteriormente removidos.

A disponibilidade é validada antes de iniciar as baixas. Não existe gerenciamento de transações concorrentes ou persistência em banco de dados.

Os valores monetários utilizam Decimal.