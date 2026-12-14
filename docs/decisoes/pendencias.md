# Decisões e aceites pendentes

**Natureza:** registro de lacunas do alvo, não cronograma de execução nem autorização para avançar etapas.

Responsáveis abaixo são funções necessárias; pessoas/aprovadores precisam ser designados pelo responsável do projeto. Não foram inventadas aprovações, prazos legais, thresholds ou novos papéis de API.

## P01 — Perfil e credenciais

- **Responsáveis:** backend + frontend; produto aprova campos/política de sessão.
- **Falta:** contrato self-service, campos editáveis, reautenticação, mudança de e-mail/senha e efeitos sobre sessões.
- **Fechamento:** contrato e testes USER A/B/ADMIN + browser real, sem CRUD ADMIN como atalho.
- **Impacto:** E4; [requisitos de perfil](../regras-negocio/perfil.md). Não define novos endpoints por suposição.

## P02 — Geodados e supressão

- **Responsáveis:** backend + frontend, produto e responsável de privacidade.
- **Falta:** unidade de contagem, granularidade, janela, precisão/origem, papéis autorizados, limiar mínimo, proteção contra inferência por filtros e tratamento de unidade inativa.
- **Fechamento:** contrato comum RULES/MODEL e testes de ausência/exclusão/precisão/supressão/erro-vazio.
- **Impacto:** E5; [regras geo](../regras-negocio/geodados.md). Não fixar k, grade ou fallback municipal sem decisão.

## P03 — Retenção, exclusão e base aplicável

- **Responsáveis:** responsável do projeto/privacidade, áreas competentes e mantenedores dos serviços.
- **Falta:** finalidade/base aplicável/consentimento quando necessário, aviso, prazos para triagens/cache/hashes/tombstones/auditoria/backups e propagação de exclusão.
- **Fechamento:** política aprovada e controles/testes, incluindo restauração sem ressuscitar dados excluídos.
- **Impacto:** E7 e uso com pessoas; [matriz de dados](../seguranca/privacidade.md#retencao-e-exclusao). Cache 24h não resolve automaticamente obrigação legal.

## P04 — Revisão clínica e liberação

- **Responsáveis:** responsável clínico/científico designado, produto e privacidade/operação.
- **Falta:** finalidade, semântica de features/target, avaliação por versão/hash, métricas/calibração/subgrupos, limiares/mensagens se aplicáveis, workflow confiável e retirada/incidente.
- **Fechamento:** evidências/revisões registradas e decisão explícita de uso com pessoas; nunca flag submetida pelo autor.
- **Impacto:** portão humano independente de E8. Até lá, publicação técnica restrita e sem faixas/mensagens clínicas; não criar ambientes/headers de bypass.

## P05 — Autoria ADMIN e consistência entre serviços

- **Responsáveis:** modelos → backend → frontend.
- **Falta:** representação/transporte de autoria verificada, auditoria, replay administrativo e coordenação de desativação/publicação com configuração das doenças.
- **Fechamento:** gateway e UI E6 com negações, concorrência, falha entre bancos/serviços, rollback e autoria demonstrados.
- **Impacto:** ciclo ADMIN completo. Request ID não é ator; atomicidade no registry não é transação distribuída. Não repassar JWT de paciente para suprir autoria.

## P06 — Storage e banco do registry

- **Responsáveis:** modelos + operação, com backend para recuperação integrada.
- **Falta:** motor operacional, backup/GC/retenção, permissões e necessidade de segregação física adicional entre estados.
- **Fechamento:** desenho operacional aprovado e teste consistente de backup/restauração, integridade e acesso.
- **Impacto:** E7. SQLite é escolha do checkout, não exigência final; PostgreSQL compartilhado também não é decisão aceita. Raiz privada imutável/estados no banco é desenho existente; áreas separadas de referências anteriores não são prova de segregação física entregue.

## P07 — Operação e reprodutibilidade

- **Responsáveis:** mantenedores dos três serviços + operação.
- **Falta:** alvo de deploy, TLS/proxy/rede, segredos/rotação, UID/socket/Docker, worker supervisionado, limpeza/GC, health por capacidade, observabilidade e limites no número real de instâncias.
- **Fechamento:** instalação isolada verificável, manifests de commits/pacotes/imagem, restart/falhas, backup/restauração e dependências externas explicitadas.
- **Impacto:** E7/E8. Candidatos/imagem locais e XLSX ausente não demonstram treino ou clone limpo reproduzíveis. Não alterar infraestrutura/banco compartilhado sem autorização própria.

## P08 — Versionamento de questionário e faixas RULES

- **Responsáveis:** backend + produto/responsável pelo conteúdo clínico.
- **Falta:** se haverá versionamento explícito de questionário/intenção antes do commit e política completa de lacunas/sobreposições/edições concorrentes.
- **Fechamento:** decisão/contrato e regressões. Snapshot confirmado permanece estável independentemente dessa decisão.
- **Impacto:** não prometer que chave congela regras antes de persistir. Geocodificação externa também não ganha garantia de execução única.

## P09 — Compatibilidade e migração de consumidores

- **Responsáveis:** backend + frontend + modelos.
- **Falta:** inventário e prazo seguro de remoção de `/prediction/*`, `/modelos/*` e histórico legado; versionamento das fontes e lotes locais ainda pendentes.
- **Fechamento:** consumidores migrados, contratos/testes e commits reais registrados; migrations aplicadas somente em alvo autorizado.
- **Impacto:** não usar alias como fallback em erro V1 nem declarar checkout local como release conjunta.

## P10 — Identificadores e citação

- **Responsável:** autor/responsável científico do repositório.
- **Falta:** ORCID e DOI reais, se existentes, além de versão/data de release efetivamente publicada.
- **Fechamento:** confirmar identificadores e vincular citação a release/commit verificável. Placeholders foram removidos de `CITATION.cff`, sem substituição por números inventados.
- **Impacto:** proveniência científica; não bloqueia geração do site nem implica publicação já realizada.

## Como fechar um item

Registrar decisão/ator, fonte de evidência, contrato afetado, commits e testes do lote; atualizar páginas canônicas e planos com autorização. Se depende de pessoa/dado/infraestrutura indisponível, manter bloqueio explícito. Build documental aprovado não fecha pendências de produto, privacidade, operação ou clínica.
