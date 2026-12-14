# Documentação do MeDiS

Esta documentação descreve **arquitetura-alvo e regras do produto concluído**, conforme decisões e planos finais dos três repositórios. Não é um inventário de funcionalidades já entregues.

!!! warning "Requisito não é evidência de entrega"
    Perfil self-service, gestão ADMIN completa de artefatos, privacidade dos mapas e operação reproduzível pertencem ao escopo final. Pendências de implementação e decisões humanas continuam explícitas. Publicação técnica de modelo não autoriza uso com pessoas.

## Comece aqui

| Necessidade | Página |
|---|---|
| Entender propósito e limites | [Contexto](visao-geral/contexto.md) |
| Entender serviços e confiança | [Arquitetura geral](visao-geral/arquitetura-geral.md) |
| Acompanhar jornadas e falhas | [Fluxos principais](visao-geral/fluxos-principais.md) |
| Implementar integrações | [Contratos HTTP](referencia/contratos.md) e [submissões/recuperação](referencia/submissoes.md) |
| Preparar modelo compatível | [Metadata V1](repositorios/medis-modelos/contrato-metadata.md) |
| Administrar versões | [Ciclo de vida](repositorios/medis-modelos/ciclo-de-vida.md) |
| Preparar execução segura | [Ambiente](operacao/ambiente.md), [configuração](operacao/variaveis-de-ambiente.md) e [execução local](operacao/execucao-local.md) |
| Saber o que ainda depende de decisão | [Pendências](decisoes/pendencias.md) |
| Ver origem e alcance das afirmações | [Fontes e escopo](referencia/fontes-e-escopo.md) |

## Arquitetura em uma linha

```text
Navegador / medis-front → medis-back → medis-modelos → supervisor → sandbox
                              │              │
                         PostgreSQL    registry + storage privados
```

- Frontend fala com NestJS; nunca com Django.
- Backend controla sessão, autorização, domínio, snapshots e histórico.
- Serviço de modelos autentica serviço e delega execução isolada.
- Resultado exibido é o persistido; falha técnica não provoca fallback clínico.

## Como interpretar as páginas

**Alvo** indica requisito final. **Referência de implementação** localiza código, sem certificar uma release. **Pendente** indica contrato, política ou evidência ainda não fechado. **Histórico** preserva uma decisão ou recorte anterior.

DEVE/NÃO DEVE expressam obrigações; PODE indica opção. Convenções e processo de revisão estão em [governança documental](referencia/convencoes.md).
