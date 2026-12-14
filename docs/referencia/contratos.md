# Contratos HTTP do MeDiS

**Natureza:** referência consolidada do contrato-alvo. Não certifica disponibilidade de todas as rotas em qualquer checkout. **Base e compatibilidade:** [fontes](fontes-e-escopo.md).

Esta página é a referência HTTP central no site. [Submissões](submissoes.md) detalha idempotência/recuperação; [metadata](../repositorios/medis-modelos/contrato-metadata.md) define pacote/schema. Não existem APIs frontend → Django.

## Convenções

- JSON UTF-8; datas ISO 8601 UTC; IDs UUID; slugs `snake_case` minúsculo.
- Probabilidades são números finitos `0..1`, não percentuais HTTP.
- Cliente envia somente campos do DTO; identidade vem da sessão.
- API pública significa API do gateway, não acesso anônimo.
- Exemplos são sintéticos/ilustrativos; hashes mostrados não identificam pacote publicável.
- Respostas de sessão/submissão usam `Cache-Control: no-store`.
- `X-Request-ID` UUID válido é aceito ou gerado pelo backend e devolvido para correlação. Não substitui chave idempotente nem UUID interno de inferência.

Portas locais usuais: frontend `3000`, backend `3030`, Django privado `8000`. Endereços são configuração, não URL fixa no bundle. Veja [variáveis](../operacao/variaveis-de-ambiente.md).

## Autenticação e autorização

Frontend usa cookie HttpOnly com `withCredentials`; não injeta bearer JWT de `localStorage`. Backend define papel/ownership. Nenhum `userId` do formulário escolhe dono.

| Operação | Anônimo | USER | ADMIN |
|---|---|---|---|
| Conteúdo público de doença | Sim | Sim | Sim |
| Consultar sessão, configuração/schema ativos | Não | Próprio acesso | Próprio acesso |
| Submeter, consultar submissão e histórico, excluir triagem | Não | Próprios | Próprios |
| Editar perfil/credenciais | Não | Self-service | Self-service, sem atalho |
| Catálogo completo/versões, upload, validação, publicação, rollback | Não | Não | Sim |
| Administrar domínio, associações e modo ativo | Não | Não | Sim |

Geodados têm controles próprios: acesso autenticado não basta para declarar qualquer resolução segura. [Política geo](../regras-negocio/geodados.md) e permissões finais E5 precisam fechamento.

## 1. Sessão e cadastro

| Método e rota | Semântica |
|---|---|
| `POST /auth/register` | Cadastro validado; senha/confirmação; cria USER e retorna projeção segura |
| `POST /auth/login` | Credenciais; define cookie e retorna `{ "user": ... }`, sem token legível no corpo |
| `GET /auth/me` | Sessão própria confirmada pelo backend; sem `:id` |
| `POST /auth/logout` | Limpa cookie; sucesso `204` |

Login:

```json
{
  "email": "usuario@example.com",
  "password": "senha-sintetica-de-exemplo"
}
```

Resposta do login:

```json
{
  "user": {
    "id": "11111111-1111-4111-8111-111111111111",
    "email": "usuario@example.com",
    "name": "Usuário sintético",
    "role": "USER"
  }
}
```

`GET /auth/me` retorna projeção própria com `id`, `email`, `name`, `role` e datas. Nunca senha/hash. Cadastro de referência requer `name`, `email`, `password`, `confirm_password`, `address`, `phone`, `city`, `cpf`, `birthdate`, `number`, `complement`, `cep`, `uf`, `gender`; validar pelo `SignUpDto`. Não adicionar papel ou campos internos ao payload.

Edição self-service e senha **não têm novas rotas definidas aqui**: ver [perfil](../regras-negocio/perfil.md) e [P01](../decisoes/pendencias.md#p01-perfil-e-credenciais).

## 2. Conteúdo e configuração ativa

| Método e rota | Acesso/semântica |
|---|---|
| `GET /diseases` | Público; lista resumida |
| `GET /diseases/:id` | Público; conteúdo e relações clínicas |
| `GET /diseases/main` | Compatibilidade; critério de doença principal não é prioridade clínica definida |
| `POST/PATCH/DELETE /diseases[/:id]` | ADMIN; não escolher modo ativo no PATCH genérico |
| `GET /api/v1/diseases/:id/triage-config` | USER/ADMIN; configuração ativa |
| `PUT /api/v1/admin/diseases/:id/triage-config` | ADMIN; escolha explícita de modo |

Representação RULES:

```json
{
  "type": "RULES",
  "model": null
}
```

Request de escolha MODEL:

```json
{
  "type": "MODEL",
  "modelSlug": "modelo_exemplo"
}
```

Leitura MODEL inclui `model.slug`, `model.name` e `model.version`. Backend confirma associação e publicação antes da mudança. Indisponibilidade retorna erro sem alterar configuração/associações. Detalhes em [regras de triagem](../regras-negocio/triagens.md).

## 3. Schema, submissão e recuperação

| Método e rota | Semântica |
|---|---|
| `GET /api/v1/models/:slug/schema?diseaseId=:uuid` | Somente modelo associado e ativo para doença; schema público autorizado |
| `POST /api/v1/models/:slug/predictions` | `Idempotency-Key` UUID obrigatória; executa/persiste ou reconcilia mesma intenção |
| `GET /api/v1/models/:slug/submissions/:key` | Consulta própria somente leitura; não executa Django/schema |
| `POST /diseases/triage/:id` | RULES; novo frontend sempre envia UUID em `Idempotency-Key` |
| `GET /api/v1/rules/submissions/:key` | Consulta RULES própria por chave |

Schemas públicos expõem identificação, features e classes/target necessários ao formulário. Não devem expor paths, tokens, casos de validação ou detalhes administrativos.

Payloads, respostas, códigos e restrições de replay estão em [submissões e recuperação](submissoes.md). Essas consultas foram incorporadas nos planos E3; compatibilidade de deploy exige backend/migrations e consumidor correspondentes, não apenas frontend novo.

## 4. Histórico e exclusão

```http
GET /api/v1/triages?page=1&pageSize=20
GET /api/v1/triages/:id
DELETE /api/v1/triages/:id
```

Lista própria:

```json
{
  "items": [
    {
      "id": "22222222-2222-4222-8222-222222222222",
      "type": "MODEL",
      "disease": {
        "id": "33333333-3333-4333-8333-333333333333",
        "name": "Doença de exemplo"
      },
      "resultSummary": "Classe A",
      "createdAt": "2026-01-01T12:00:00.000Z"
    }
  ],
  "page": 1,
  "pageSize": 20,
  "total": 1
}
```

Detalhe usa discriminador `RULES | MODEL`, `snapshotStatus=AVAILABLE | UNAVAILABLE` e conteúdo efetivamente persistido. MODEL contém identidade e snapshots de params/schema/predição/interpretação; RULES contém snapshot e respostas disponíveis. Não reconstruir informação antiga por configuração atual.

DELETE próprio retorna `204`; inexistente/invisível retorna `404 TRIAGE_NOT_FOUND`. Exclui conteúdo clínico/localização e contribuição futura; tombstone impede ressurreição. Não representa expurgo global instantâneo: [retenção](../seguranca/privacidade.md#retencao-e-exclusao).

## 5. Administração de modelos

Todas as rotas exigem ADMIN no gateway; Django autentica apenas o serviço. **Alvo E6** significa contrato planejado para conclusão, não endpoint/UI já demonstrados.

| Método e rota | Semântica | Alcance |
|---|---|---|
| `GET /api/v1/admin/models` | Catálogo administrativo; alvo inclui famílias/versões | Leitura publicada existe; ampliar ciclo E6 |
| `GET /api/v1/admin/models/:slug` | Família e versões, sem internals | Alvo E6 |
| `POST /api/v1/admin/models/uploads` | Multipart `slug`, `version`, `artifact`, `metadata`; `202 QUARANTINED` | Alvo E6 |
| `GET /api/v1/admin/model-publications/:id` | Estado, checks e relatório normalizado | Alvo E6 |
| `POST /api/v1/admin/models/:slug/versions/:version/publish` | Publicar DRAFT validado; substituir ativa atomicamente | Alvo E6 |
| `POST /api/v1/admin/models/:slug/versions/:version/deactivate` | Impedir novas inferências sem invalidar doença | Alvo E6 |
| `POST /api/v1/admin/models/:slug/versions/:version/rollback` | Restaurar DEACTIVATED íntegra/validada | Alvo E6 |
| `GET /api/v1/admin/diseases/:id/models` | Referências, incluindo indisponíveis/inativas | Associação V1 |
| `PUT /api/v1/admin/diseases/:id/models/:slug` | Associação idempotente de família publicada e schema coerente | Associação V1 |
| `DELETE /api/v1/admin/diseases/:id/models/:slug` | Remover associação não ativa | Associação V1 |

PUT de associação responde `200` com `diseaseId`, `slug`, `associated=true`; DELETE `204`. Associação ativa conflita; sem associação responde `404 MODEL_ASSOCIATION_NOT_FOUND`. GET preserva referências mesmo sem Django disponível, com `diseaseId`, `activeTriageType`, `activeModelSlug`, `items`.

Upload não publica; autoria não pode vir de campo livre do navegador. [Ciclo](../repositorios/medis-modelos/ciclo-de-vida.md) e [P05](../decisoes/pendencias.md#p05-autoria-admin-e-consistencia-entre-servicos) detalham estados e coordenação necessária.

## 6. API interna Django

Backend usa origem privada configurada em `MODEL_SERVICE_URL`:

```http
Authorization: Bearer <MODEL_SERVICE_TOKEN>
X-Request-ID: <uuid-de-correlacao>
```

| Método e rota | Semântica |
|---|---|
| `GET /internal/v1/models` | Versões publicadas, identidade, hash e tipo de tarefa |
| `GET /internal/v1/models/:slug/schema` | Metadata validada/normalizada e identidade da versão |
| `POST /internal/v1/models/:slug/predict` | Params mínimos e inferência/replay |
| `GET /internal/v1/model-publications?slug=:slug&status=:status&limit=50&offset=0` | Listagem paginada: `items`, `total`, `limit`, `offset`, `nextOffset` |
| `POST /internal/v1/model-publications` | Multipart com pacote; `202` após quarentena |
| `GET /internal/v1/model-publications/:id` | Estado/checks e relatório técnico |
| `POST /internal/v1/models/:slug/versions/:version/publish` | Publicação técnica |
| `POST /internal/v1/models/:slug/versions/:version/deactivate` | Desativação técnica |
| `POST /internal/v1/models/:slug/versions/:version/rollback` | Restauração transacional |
| `GET /health` | Liveness, sem dados sensíveis |
| `GET /ready` | Registry/storage/runtime e pacotes publicados prontos |

Inferência também recebe `X-Inference-Request-ID`, UUID privado gerado/persistido pelo backend. Não aceitar valor escolhido pelo browser. Corpo interno:

```json
{
  "params": {
    "indicador": 0
  }
}
```

Não contém doença, usuário ou localização. Resposta interna contém `requestId` de inferência, `model` com slug/versão/hash/taskType, `prediction` com classes/probabilidades e `interpretation` técnica sem faixa/mensagem clínica. Backend confere identidade e projeta resposta pública, não repassa conteúdo arbitrário.

Timeout interno de referência é 10s; implementação do cliente usa constante, não variável de timeout documentada como disponível. Sem retry automático/fallback. Alterar prazo exige coordenação do orçamento supervisor/gateway.

## 7. Erros

Formato das integrações V1:

```json
{
  "requestId": "44444444-4444-4444-8444-444444444444",
  "statusCode": 422,
  "code": "INVALID_MODEL_PARAMS",
  "message": "Parâmetros incompatíveis com o modelo."
}
```

`requestId` e `details` dependem da operação; erros de CRUD/sessão legados podem usar envelope nativo NestJS. Cliente valida status e código esperado; não supor que toda resposta seja V1 ou que qualquer `404` comprove suporte à recuperação.

| HTTP | Códigos/contexto |
|---|---|
| 400 | `INVALID_REQUEST`: formato/chave inválidos |
| 401 / 403 | Sessão ausente/inválida ou permissão insuficiente no gateway |
| 404 | `DISEASE_NOT_FOUND`, `MODEL_NOT_FOUND`, `TRIAGE_NOT_FOUND`, `SUBMISSION_NOT_FOUND`, conforme operação/visibilidade |
| 409 | Configuração/associação ativa inválida, `MODEL_NOT_PUBLISHED`, `IDEMPOTENCY_KEY_REUSED`, `SUBMISSION_IN_PROGRESS`, `SUBMISSION_INDETERMINATE` |
| 410 | `SUBMISSION_DELETED` na consulta de chave excluída |
| 422 | `INVALID_MODEL_PARAMS`, `INVALID_METADATA`, `ARTIFACT_INCOMPATIBLE` |
| 429 | Limite excedido; `Retry-After` orienta espera, não retry automático |
| 503 | `MODEL_SERVICE_UNAVAILABLE` ou `MODEL_NOT_READY`; sem resultado parcial/internals |

Autenticação interna `401/403` é mapeada pelo backend para `503`, auditada sem segredos e não expira sessão do usuário. CORS do gateway deve expor `Retry-After`/`X-Request-ID` quando usados pela UI.

## 8. Domínio e geodados

CRUD de perguntas, sintomas, critérios, usuários e unidades usa bases `/questions`, `/symptoms`, `/criteria`, `/users`, `/health-units`. Escrita administrativa exige ADMIN; acesso self-service não deve ser implementado reaproveitando livremente CRUD de usuário. DTOs definem campos, não payload arbitrário.

Rotas de referência geo: `GET /dashboard/geodata?diseasesIds=...`, `GET /diseases/:id/heatmap`, `GET /diseases/heatmap`. Não publicar payload geo antigo como contrato final de privacidade: campos/granularidade/supressão e permissões precisam de fechamento E5 em [geodados](../regras-negocio/geodados.md).

## 9. Compatibilidade

Rotas `/prediction/*`, `/modelos/*` e histórico legado não são contrato recomendado para consumidores novos. Não remover alias sem inventariar consumidores e migração segura; também não usá-los como fallback em falha V1.

RULES sem chave mantém compatibilidade, **sem garantia idempotente**. Novo frontend sempre envia chave. Remover/renomear campo obrigatório ou mudar semântica exige revisão coordenada; `schemaVersion` desconhecida é rejeitada.
