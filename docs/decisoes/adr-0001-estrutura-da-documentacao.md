# ADR-0001 — Estrutura da Documentação

- **Status**: Aceito
- **Data**: 2026-07-03

## Contexto

Projeto MeDiS envolve múltiplos repositórios e múltiplas stacks. Conhecimento arquitetural não pode depender apenas de READMEs locais ou memória de mantenedores.

## Decisão

Adotar documentação central em `medis-docs` com organização inicial por:

- visão geral do sistema
- repositórios
- operação
- referência
- decisões arquiteturais/documentais

## Consequências

### Positivas
- visão transversal do ecossistema
- onboarding mais simples
- base para evolução incremental
- menor risco de conhecimento tácito

### Negativas
- exige disciplina de atualização
- pode divergir do código se não houver revisão contínua

## Desdobramentos

A decisão de organização permanece aceita; data/contexto acima são o registro original, não evidência de entrega das aplicações.

- [ADR-0002 — Gateway e ciclo de modelos](adr-0002-integracao-modelos.md) consolida a decisão organizacional de integração, preservando sua proveniência.
- [ADR-0003 — Documentação-alvo e build](adr-0003-documentacao-e-build.md) define fonte canônica, categorias e geração verificável.
- [Contratos HTTP](../referencia/contratos.md), [metadata V1](../repositorios/medis-modelos/contrato-metadata.md) e [configuração](../operacao/variaveis-de-ambiente.md) detalham referências publicadas.
- [Pendências](pendencias.md) mantêm escolhas não encerradas sem convertê-las em decisões aceitas.
