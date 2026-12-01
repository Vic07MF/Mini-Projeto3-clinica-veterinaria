# Integração central do Beli

## Objetivo

Centralizar as operações que envolvem múltiplos serviços, garantindo a continuidade do ciclo de atendimento veterinário.

## Arquitetura

A classe Clinica atua como uma fachada para os serviços de cadastro, atendimento, estoque, prontuário e financeiro.

A interface gráfica utiliza essa classe para executar operações integradas.

## Operações principais

- registrar_chegada(): insere o paciente na fila correspondente.
- indicar_proximo(): identifica o próximo paciente quando existe consultório disponível.
- iniciar_atendimento(): ocupa um consultório e abre o prontuário.
- avaliar_estrutura(): registra avaliações clínicas.
- conceder_alta(): altera o estado do prontuário.
- finalizar_atendimento(): realiza o pagamento, a baixa de estoque e a liberação do consultório.
- indicadores(): reúne informações para o dashboard.

## Regras de negócio

A remoção de tutores e animais com atendimentos ativos é bloqueada.

O prontuário é aberto automaticamente quando o paciente é chamado.

O fechamento exige alta veterinária e validação do estoque.

O consultório é liberado após a conclusão financeira do atendimento.

## Dados demonstrativos

O arquivo dados_demo.py disponibiliza registros fictícios para simulação do sistema, incluindo pacientes, tutores, produtos, lotes e filas de atendimento.

## Limitações

Os dados são armazenados em memória e reinicializados a cada execução.

O sistema utiliza execução sequencial, sem gerenciamento de transações concorrentes.

A classe Clinica centraliza as regras de integração, mas não impede modificações diretas nos objetos por outros componentes Python.