# Fontes, escopo e rastreabilidade

**Natureza:** proveniência da consolidação documental, não certificação de release.

## Qual estado é descrito

Páginas normativas descrevem o produto ao fim dos planos ativos: triagem RULES/MODEL, perfil, mapas, administração e operação. Requisito futuro não é omitido por estar pendente; também não é apresentado como entregue.

Encerramento técnico E8 exige aceites e rastreabilidade. E9 consolida documentação/artigo, mas esta atualização documental foi solicitada antes da conclusão técnica. Não marca E3–E8 completos, não autoriza novas migrations/deploy e não modifica planos de execução.

Uso com pessoas é portão adicional: finalidade, evidência/revisão clínica por hash, privacidade e operação. Percentuais, flags e smoke sintético não substituem essas decisões.

## Fontes organizacionais consultadas

Caminhos a seguir são identificadores de arquivos no workspace de origem, **não links exigidos pelo site publicado**. Conteúdo necessário foi consolidado nas páginas locais indicadas.

| Fonte de origem | Uso nesta documentação | Referência publicada |
|---|---|---|
| `PLANO_ACAO.md` central | Escopo final E4–E8, fronteiras e bloqueio clínico | [Contexto](../visao-geral/contexto.md), [pendências](../decisoes/pendencias.md) |
| `medis-{front,back,modelos}/PLANO_ACAO.md` | Responsabilidades, contratos E3, recuperação e próximos aceites | [Fluxos](../visao-geral/fluxos-principais.md), [submissões](submissoes.md) |
| `ADRs/ADR-001-INTEGRACAO-MODELOS.md` | Gateway, identidade, privacidade e lifecycle | [ADR-0002](../decisoes/adr-0002-integracao-modelos.md) |
| `CONTRATOS/CONTRATO_MODELOS_V1.md` | APIs públicas/internas, metadata, publicação e erros | [Contratos HTTP](contratos.md), [metadata](../repositorios/medis-modelos/contrato-metadata.md) |
| `medis-modelos/docs/RUNTIME_V1.md` | Supervisor, sandbox, registry e separação técnica/clínica | [Runtime](../repositorios/medis-modelos/runtime.md), [ciclo](../repositorios/medis-modelos/ciclo-de-vida.md) |
| Três `ANALISE_COMPARATIVA_*_EXPANDIDA.md` | Recortes históricos; não lista de pendências atual | Apenas contexto; decisões seguem planos ativos |
| `ANALISE_ALINHAMENTO_MEDIS_DOCS_ESTADO_ESPERADO.md` | Auditoria que motivou correções por página | Conflitos/limites consolidados abaixo |

## Referências de implementação

- Sessão: `medis-back/src/auth/auth.controller.ts`, `auth.constants.ts`, middleware de origem e frontend de autenticação.
- RULES: controller/DTO de doenças, submissões, snapshot e histórico.
- MODEL: controllers/DTOs de configuração, leitura, associação e submissão; `model-service.client.ts`.
- Recuperação: `medis-front/src/utils/submission-recovery.ts`, hook e componentes RULES/MODEL.
- Registry/cache: `medis-modelos/modelos/models.py`, migrations e comandos de publicação/limpeza.
- Metadata/runtime: `metadata_validation.py`, `modelos/runtime/`, Dockerfile/requirements.
- Setup: `.env.example`, manifests e scripts de smoke dos três repositórios.

Baseline de HEAD consultada: front `5a88f96`, back `2de50db`, modelos `b591613`; docs anterior à consolidação `8d66713`. Havia alterações locais, incluindo E3 e desenho runtime: hashes **não identificam todo o checkout analisado**. Fontes organizacionais da raiz não possuem repositório Git próprio neste workspace.

Não converter esses hashes em release funcional conjunta. No aceite final, registrar commits reais, arquivos rastreados, migrations, imagem/digest, hashes de pacotes, dependências externas e comandos/resultados.

## Tratamento das divergências de origem

| Divergência | Tratamento nesta consolidação |
|---|---|
| “Uma inferência” versus lease/tentativas | Garantia de triagem/resultado confirmado único; sem promessa universal de execução física única |
| Exemplos `HIGH_RISK`/faixas com revisão pendente | Exemplos principais sem faixa/mensagem clínica; workflow clínico segue pendente |
| Diretórios separados versus raiz imutável com estados | Documentar desenho e invariantes; segregação física definitiva é P06 |
| Exclusão no backend versus cache/tombstones/backups | Separar escopos e registrar política coordenada P03; não prometer expurgo global |
| Contrato organizacional não cobre toda E3 | Consolidar RULES, consultas MODEL e estados em [submissões](submissoes.md) |
| “Piloto guarda até exclusão” | Não tratar como autorização geral de retenção/piloto; decisão legal permanece aberta |
| Relatos antigos no runtime/comparativos | Preservar recorte; não copiar contagens/status como estado atual |

Esta versão de `medis-docs` é referência central deste repositório e do site gerado; não atesta publicação externa. Documentos organizacionais de origem mantêm proveniência histórica; mudanças futuras de interface devem atualizar consumidores e fonte normativa de forma coordenada, não manter cópias concorrentes.

## O que foi e não foi validado

Consolidação documental verifica geração estrita, links/âncoras/recursos internos e sintaxe dos exemplos JSON por automação local e pipeline configurado. Execução remota do CI não é atestada por testes locais. A CLI estática do serviço de modelos também confirmou o exemplo em modo draft com quatro pendências e sua rejeição em modo publication; não houve carga de artefato.

O draft não inclui artefato ou métricas clínicas. Identificadores de exemplo (ORCID/DOI) e versão/data de release não verificadas foram retirados de `CITATION.cff`; futuros identificadores exigem confirmação, conforme [P10](../decisoes/pendencias.md#p10-identificadores-e-citacao).

Suítes de aplicação, inferência, migrations, banco compartilhado, deploy e avaliação clínica não são executados nem certificados pelo pipeline documental. CI produz artefato para inspeção, não publica serviço nem autoriza release.
