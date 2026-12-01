# Diagnóstico veterinário

## Objetivo

Representar o exame físico realizado durante uma consulta veterinária, permitindo registrar alterações clínicas, parâmetros vitais, observações e solicitações de exames complementares.

## Estruturas de dados utilizadas

- Árvore N-ária com nós próprios.
- Lista simplesmente encadeada para armazenar os filhos dos nós.
- Lista simplesmente encadeada para armazenar exames complementares.

## Hierarquia do exame físico

A árvore possui 41 nós, incluindo uma raiz, nove categorias e 31 folhas.

As categorias são:

- Estado geral.
- Cabeça.
- Pele e pelagem.
- Sistema respiratório.
- Sistema cardiovascular.
- Região abdominal.
- Sistema locomotor.
- Região geniturinária.
- Sistema linfático.

A hierarquia representa principalmente avaliações clínicas realizadas em cães e gatos durante consultas convencionais.

## Estados de avaliação

Cada estrutura pode apresentar três estados:

- Não avaliado.
- Saudável.
- Alterado.

O estado Não avaliado evita classificar automaticamente uma estrutura como saudável antes de sua avaliação.

Os nós folha possuem códigos únicos de identificação.

## Parâmetros clínicos

O sistema permite registrar peso, temperatura corporal, frequência cardíaca, frequência respiratória e tempo de preenchimento capilar.

Os parâmetros são opcionais e não possuem classificação automática.

## Exames complementares

O veterinário pode solicitar exames laboratoriais, de imagem, cardiológicos, citológicos e outros.

Cada solicitação possui identificação, nome, categoria, justificativa, estado, data de solicitação e resultado.

Os exames são armazenados em uma lista encadeada própria, permitindo crescimento dinâmico.

Exames cancelados permanecem registrados para preservar o histórico.

## Classes e funções envolvidas

- NoArvore
- ArvoreNAria
- ListaEncadeada
- EstruturaAnatomica
- EstadoSaude
- ParametrosClinicos
- ExameComplementar
- TipoExame
- EstadoExame
- ServicoDiagnostico
- Atendimento
- criar_arvore_anatomica()
- adicionar_categoria()

## Justificativa

A árvore N-ária permite representar naturalmente as relações hierárquicas entre categorias e estruturas avaliadas.

Uma árvore binária restringiria a quantidade de filhos diretos, enquanto uma lista simples não representaria diretamente as relações hierárquicas.

A lista encadeada permite armazenar uma quantidade dinâmica de exames complementares, sem capacidade máxima predefinida.

## Percurso

A árvore é percorrida em profundidade, utilizando pré-ordem. Cada nó é visitado antes de seus filhos, permitindo exibir a hierarquia de maneira indentada.

## Complexidades computacionais

Considerando n nós, altura h e e exames:

| Operação | Complexidade |
|---|---|
| Construção da árvore | O(n) |
| Busca anatômica | O(n) |
| Alteração de estado | O(n) |
| Percurso completo | O(n) |
| Exibição indentada | O(n × h) |
| Registro de parâmetros | O(1) |
| Solicitação de exame | O(1) |
| Busca de exame | O(e) |
| Cancelamento de exame | O(e) |
| Registro de resultado | O(e) |
| Armazenamento | O(n + e) |

## Separação de responsabilidades

As estruturas de dados são genéricas e independentes das regras veterinárias.

A definição da hierarquia anatômica, os modelos clínicos e as operações de diagnóstico são organizados em arquivos separados.

Cada atendimento possui uma instância independente do serviço de diagnóstico, evitando interferência entre avaliações de diferentes pacientes ou consultas.