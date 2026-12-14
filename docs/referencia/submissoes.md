# Submissões e recuperação

**Natureza:** contrato-alvo de intenção, persistência e reconciliação RULES/MODEL. **Base:** contrato V1 §4.3 e E3 dos planos em [fontes](fontes-e-escopo.md). Não garante disponibilidade em backend antigo.

## Identidades diferentes

| Identificador | Quem define | Finalidade |
|---|---|---|
| Usuário | Sessão validada no backend | Ownership; nunca vem do body |
| `Idempotency-Key` | Cliente, UUID por intenção explícita | Repetir/reconciliar a mesma intenção; escopo por usuário no contrato de cada modalidade |
| `X-Request-ID` | Backend aceita UUID válido ou gera | Correlação, não chave de cache |
| `X-Inference-Request-ID` | Backend gera/persiste, privado | Cache/reconciliação Django; estável na mesma intenção MODEL |
| ID da triagem | Persistência | Resultado confirmado/histórico |

Não trocar chave enquanto envio estiver incerto, nem gerar outra a cada erro/render/reload. Mesma chave não autoriza mudar doença, respostas/params ou localização. Não assumir unicidade compartilhada entre tabelas RULES e MODEL; são contratos distintos.

## RULES: envio

```http
POST /diseases/triage/:diseaseId
Idempotency-Key: 11111111-1111-4111-8111-111111111111
Content-Type: application/json
```

```json
{
  "answers": [
    {
      "questionId": "22222222-2222-4222-8222-222222222222",
      "answer": false
    }
  ]
}
```

`latitude`, `longitude` e `accuracy` opcionais usam campos de topo neste contrato RULES; não copiar o envelope `location` de MODEL. Coordenadas devem formar par válido. Não enviar `userId`.

Inicial `201`, replay `200`, com corpo persistido:

```json
{
  "id": "33333333-3333-4333-8333-333333333333",
  "diseaseId": "44444444-4444-4444-8444-444444444444",
  "score": 0,
  "result": {
    "content": "Resultado sintético configurado",
    "minPontuation": 0,
    "maxPontuation": 5
  }
}
```

Perguntas/respostas são normalizadas para fingerprint; ordem da lista não cria outra intenção. Triagem, respostas, snapshot e vínculo da chave são atômicos. Replay confirmado precede consulta de regras atuais. Cliente legado sem chave não recebe garantia contra duplicação.

## MODEL: envio

```http
POST /api/v1/models/:slug/predictions
Idempotency-Key: 55555555-5555-4555-8555-555555555555
Content-Type: application/json
```

```json
{
  "diseaseId": "44444444-4444-4444-8444-444444444444",
  "params": {
    "indicador": 0
  },
  "location": {
    "latitude": -5.188,
    "longitude": -37.3444,
    "accuracy": 25,
    "source": "GPS"
  }
}
```

`location` é opcional; se presente, usa par de coordenadas, `accuracy` finita não negativa e `source=GPS | MANUAL`. Referência do DTO limita accuracy a 100.000 metros. Localização permanece no backend e depende da política de uso; não é evidência automática de consentimento.

`params` contém escalares string/número/boolean compatíveis com schema, sem `NaN`/infinito; referência permite 1–100 features, nomes limitados e strings até 256 caracteres. Limites adicionais vêm do schema/runtime.

Resposta `201` inicial ou `200` de replay confirmado:

```json
{
  "id": "66666666-6666-4666-8666-666666666666",
  "requestId": "77777777-7777-4777-8777-777777777777",
  "disease": {
    "id": "44444444-4444-4444-8444-444444444444",
    "name": "Doença de exemplo"
  },
  "model": {
    "slug": "modelo_exemplo",
    "version": "0.1.0-doc.1",
    "hash": "sha256:0000000000000000000000000000000000000000000000000000000000000000"
  },
  "prediction": {
    "taskType": "BINARY_CLASSIFICATION",
    "predictedClass": { "value": 0, "code": "CLASSE_A", "label": "Classe A" },
    "targetClass": { "value": 0, "code": "CLASSE_A", "label": "Classe A" },
    "targetProbability": 0.8,
    "probabilities": [
      { "value": 0, "code": "CLASSE_A", "probability": 0.8 },
      { "value": 1, "code": "CLASSE_B", "probability": 0.2 }
    ]
  },
  "interpretation": {
    "band": null,
    "message": "",
    "disclaimer": "Resultado de pré-triagem. Não substitui avaliação profissional."
  },
  "createdAt": "2026-01-01T12:00:00.000Z"
}
```

Hash zerado e resultados são ilustrações, não artefato real/métricas. Target pode ser nulo em contrato de saída que o permita; quando declarado, deve corresponder a classe real. Backend persiste e valida antes de responder sucesso.

## Consultas somente leitura

```http
GET /api/v1/rules/submissions/:key
GET /api/v1/models/:slug/submissions/:key
```

Dono é a sessão. MODEL também verifica slug da reserva. Consulta não busca schema ativo, não executa Django e não cria/retoma inferência.

| Resposta da consulta | Significado | Conduta segura |
|---|---|---|
| `200` | Resultado confirmado | Exibir resultado persistido, sem POST |
| `404 SUBMISSION_NOT_FOUND` | Nenhum resultado visível confirmado | Pode haver transação em voo; preservar chave, não iniciar intenção nova automaticamente |
| `409 SUBMISSION_IN_PROGRESS` | MODEL em processamento | Consultar/esperar; reenvio só explícito com payload original e contrato reconhecido |
| `409 SUBMISSION_INDETERMINATE` | Estado/snapshot sem reconciliação segura | Manter bloqueio e acesso a consulta/histórico; não inventar inferência |
| `410 SUBMISSION_DELETED` | Chave foi excluída | Não ressuscitar; nova intenção somente por confirmação explícita |
| `429` | Limite de tráfego | Preservar intenção e prazo `Retry-After` |
| `401/403` | Sessão/permissão | Revalidar acesso sem apagar intenção de outra identidade |
| Timeout/5xx/erro não reconhecido | Não houve confirmação segura | Não concluir ausência de triagem nem gerar chave nova |

Ausente/outro dono/outro slug não devem vazar conteúdo. Erros do POST podem diferir da consulta: chave excluída em POST MODEL conflita, não é autorização para recriar. Chave/payload divergentes retornam `409 IDEMPOTENCY_KEY_REUSED`.

## Máquina de recuperação no frontend

1. Clique de envio congela payload e chave; payload original permanece somente em RAM.
2. Marcador por usuário/doença/modalidade/modelo guarda apenas chave e prazo de espera em `sessionStorage` — nunca respostas, localização ou resultado.
3. Reload/mount consulta chave antes de depender do formulário/schema atual. Não faz POST.
4. Resultado confirmado dispensa reenvio. Sem confirmação, manter chave e consulta/histórico.
5. Reenvio exige clique, payload original ainda em RAM e código tipado que comprove contrato: `SUBMISSION_NOT_FOUND` ou `SUBMISSION_IN_PROGRESS`.
6. `404` genérico/HTML de backend antigo não autoriza fallback ou replay.
7. `Retry-After` aceita segundos ou HTTP-date; respeitar prazo inclusive zero. Término do prazo habilita ação, não dispara requisição.
8. Storage inválido/indisponível ou estado incerto sem payload após reload falha fechado: não libera chave nova automaticamente.
9. Respostas tardias de outro usuário/escopo são descartadas; nova intenção só após ação explícita segura.

Garantia do marcador limita-se à aba/sessão. Fechar aba, limpar storage ou trocar sessão pode perder continuidade; não prometer retomada universal. Referência de timeout da UI: POST 15s, consulta 10s; não confundir com timeout interno de inferência 10s.

## Reconciliação interna MODEL

- Backend reserva intenção antes de executar e reusa UUID interno nas tentativas explícitas.
- Django persiste resposta por UUID e fingerprint técnico, sem receber identidade/localização.
- Janela V1: lease de 60s, até três tentativas cercadas; somente tentativa vigente persiste resultado.
- Resposta em cache permanece por 24h. Após expiração, não reexecutar cegamente; retornar estado indeterminado/expirado conforme mapeamento.
- Agendar `prune_inference_responses` ao menos de hora em hora para remover corpos expirados; janela não substitui política de exclusão/retenção.
- Sem retry automático no backend; mudança de versão/contexto que impossibilite reconciliar não vira resultado novo silenciosamente.

**Garantia:** no máximo uma triagem/resultado confirmado para usuário/chave compatível. Não prometer execução física exatamente uma vez sob crash/lease expirada nem unicidade de efeitos externos como geocodificação.

## Critérios de teste

Cobrir concorrência, payload divergente, falha de transação, socket perdido após commit, reload, 429, ownership, schema/mode alterados, exclusão e restart. Conferir contagens/IDs/snapshots reais; sucesso visual isolado não prova persistência. Testes só com dados sintéticos e bancos descartáveis/autorizados.
