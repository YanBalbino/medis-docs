# ADR-0002 — Gateway e ciclo de modelos

- **Status:** consolidação de decisões já aceitas; pendências preservadas.
- **Escopo:** `medis-front`, `medis-back`, `medis-modelos`.
- **Proveniência:** `ADRs/ADR-001-INTEGRACAO-MODELOS.md` organizacional, contrato V1 e direção dos planos ativos. Não confundir com ADR-0001 de estrutura documental.
- **Rastreabilidade:** [fontes e divergências](../referencia/fontes-e-escopo.md).

## Contexto

A arquitetura intermediária permitia browser → Django e predição separada para exibição/persistência. Isso fragmentava autorização, expunha serviço/artefatos e podia divergir resultado exibido do histórico. Pickle não confiável executa código; identidade de família sem versão/hash não basta para rastrear resultado.

Este contexto é histórico, não descrição da release atual.

## Decisão consolidada

1. Navegador usa somente gateway NestJS. Django privado, sem CORS de navegador.
2. JWT web em cookie HttpOnly; token opaco de serviço distinto de segredos de usuário/Django. JWT assimétrico/mTLS ficam como evolução não obrigatória.
3. Backend aplica USER/ADMIN e ownership; modelo recebe params mínimos e IDs técnicos, não paciente/localização.
4. Cada doença tem uma configuração ativa RULES ou MODEL associado/publicado; mudança para regras é explícita, nunca fallback de indisponibilidade.
5. Mesma intenção/chave e payload não duplicam triagem confirmada. Reconciliação pode ter tentativas cercadas; não se promete execução física universalmente única.
6. Backend persiste antes de responder sucesso; frontend exibe esse resultado. Histórico usa snapshots, não configuração atual.
7. Pacotes têm versões imutáveis/hashes/relatórios no registry; publicação troca ativa atomicamente, desativação/rollback preservam histórico.
8. Upload ADMIN é requisito e passa por gateway, quarentena e validação assíncrona; nunca via API Python pública.
9. Validação e inferência pickle ficam em sandbox por supervisor separado; não retornar carga ao processo HTTP.
10. Publicação técnica é independente de revisão clínica; faixas/mensagens permanecem bloqueadas sem workflow confiável.
11. Dados MeDiS não alimentam treinamento/recalibração; exclusão e retenção cobrem múltiplos componentes, sem promessa de anonimização automática.

## Alternativas rejeitadas

- Browser chamar Django, inclusive como fallback.
- Compartilhar `JWT_SECRET`/repassar JWT de paciente ao serviço de modelos.
- Identificar target por índice convencional.
- Sobrescrever/apagar versão usada para atualizar modelo.
- Carregar pickle no web depois de validação isolada.
- Confundir flags do upload ou smoke técnico com aprovação clínica.

## Consequências

Autorização e consistência se centralizam no backend, ao custo de gateway, contratos, migrations e coordenação entre serviços. Runtime isolado e publicação em etapas exigem operação própria. Histórico fica interpretável sem metadata atual, mas reprodução bit a bit depende de evidência adicional.

Não impor instalações separadas QA/produção nem protocolo de identificação de ambiente para desenvolver a V1. Testes restritos usam dados sintéticos; liberação com pessoas continua separada.

Storage físico/motor definitivo, autoria administrativa, retenção, revisão clínica e operação mantêm [pendências explícitas](pendencias.md). Esta consolidação não decide esses itens nem declara implementação completa.

## Contratos relacionados

[Arquitetura](../visao-geral/arquitetura-geral.md), [HTTP](../referencia/contratos.md), [submissões](../referencia/submissoes.md), [metadata](../repositorios/medis-modelos/contrato-metadata.md), [runtime](../repositorios/medis-modelos/runtime.md) e [privacidade](../seguranca/privacidade.md).
