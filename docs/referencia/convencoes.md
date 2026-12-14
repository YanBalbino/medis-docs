# Convenções e governança documental

**Natureza:** política de manutenção da documentação. **Decisões:** [estrutura](../decisoes/adr-0001-estrutura-da-documentacao.md) e [publicação](../decisoes/adr-0003-documentacao-e-build.md).

## Categorias obrigatórias

- **Alvo/requisito:** comportamento esperado, inclusive entrega futura.
- **Decisão aceita:** escolha já estabelecida, com fonte/proveniência.
- **Referência de implementação:** código/configuração do recorte, não garantia eterna ou release comprovada.
- **Pendente:** responsável, impacto e critério de fechamento; não preencher por suposição.
- **Histórico/evidência:** contexto ou teste de uma versão identificada; não se atualiza passado para parecer entrega atual.

Página deve declarar natureza, escopo e referência. DEVE/NÃO DEVE expressam obrigação; PODE indica opção. Evitar “atual” sem recorte e separar requisito de sua evidência de entrega.

## Fonte canônica e compatibilidade

- APIs: [contratos HTTP](contratos.md); intenção/replay: [submissões](submissoes.md).
- Pacote/schema: [metadata V1](../repositorios/medis-modelos/contrato-metadata.md).
- Contexto/proveniência: [fontes](fontes-e-escopo.md); lacunas: [pendências](../decisoes/pendencias.md).
- Outras páginas explicam/referenciam essas fontes, sem copiar contrato completo.
- Não usar caminhos de arquivos fora de `docs/` como links indispensáveis do site. Citar caminho como código ou referência publicada verificável.
- Mudança incompatível em payload, autorização, código, prazo ou semântica exige revisão coordenada backend/modelos/frontend.

## Estrutura sugerida

Propósito → natureza/fonte → responsabilidades/regras → fluxo/contrato → falhas/limites → decisões pendentes → referências/aceite.

Diagramas lógicos devem distinguir fronteiras públicas/privadas e persistência. Árvores de diretório são mapas de manutenção, não exigência de arquitetura imutável. Valores operacionais/versões precisam de indicação de baseline.

## Exemplos seguros

Usar dados sintéticos, UUIDs válidos, JSON completo e probabilidades `0..1`. Marcar hashes ilustrativos e exemplos sem artefato. Não copiar credenciais, dados pessoais, probabilidades clínicas/métricas inventadas ou `APPROVED` para fazer teste passar.

Parâmetro opcional não significa suportado por todos os consumidores. Não confundir enum conhecido com formato executável, percentual de UI com HTTP ou confirmação visual com persistência.

## Checklist de revisão

1. Mudança reflete decisão aceita ou proposta claramente rotulada?
2. Alvo e implementação/evidência permanecem separados?
3. Contrato/schema/consumidores e erros são coerentes, inclusive falhas e ownership?
4. Dados, interpretação clínica e retenção respeitam limites/políticas pendentes?
5. Navegação, links, âncoras, recursos e JSON passam validação?
6. Exemplos não apontam a segredos, banco compartilhado ou execução insegura?
7. Evidência inclui commits/artefatos/comando e limitações, sem inflar conclusão?

Não alterar ADR aceito para apagar justificativa histórica. Nova decisão supersede de forma explícita e preserva identificador de origem. Documentação não aumenta percentual de entrega nem autoriza migração/deploy.

## Build e publicação

Markdown/configuração e automação versionados são fonte de verdade; `site/` é saída gerada, não editada/versionada. Build estrito e validador local rodam no CI e geram artefato para revisão. Não há deploy automático configurado nesta consolidação.

Comandos e dependências ficam no `README.md` da raiz de `medis-docs`. Validação de links local não verifica disponibilidade de páginas externas nem semântica clínica/compatibilidade executável dos exemplos.
