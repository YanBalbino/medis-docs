# Sobre esta documentação

**Natureza:** contexto documental.

`medis-docs` reúne conhecimento transversal do MeDiS para desenvolvimento, manutenção, revisão de arquitetura e preparação operacional. Público principal: mantenedores, autores de modelos e responsáveis pelo produto, privacidade e avaliação clínica.

## Repositórios

| Repositório | Responsabilidade |
|---|---|
| `medis-front` | Experiência web em Next.js |
| `medis-back` | API de negócio em NestJS e persistência PostgreSQL |
| `medis-modelos` | Serviço privado Django, registry e execução isolada |
| `medis-docs` | Arquitetura-alvo, regras, contratos e decisões |

A documentação não substitui orientação clínica, parecer jurídico, auditoria de segurança ou validação operacional. Exemplos usam dados sintéticos e não demonstram desempenho preditivo.

## Contribuição

Mudanças de comportamento devem atualizar contrato e consumidores de forma coordenada. Não copiar resultados antigos como evidência de versão nova nem transformar proposta em decisão aceita.

Consulte [convenções](referencia/convencoes.md), [fontes](referencia/fontes-e-escopo.md) e [decisões pendentes](decisoes/pendencias.md). Instruções de build e verificação estão no `README.md` do repositório documental.
