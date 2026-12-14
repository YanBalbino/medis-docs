# `medis-back` — estrutura e fronteiras

**Natureza:** mapa de implementação, com responsabilidades-alvo. **Base:** [fontes](../../referencia/fontes-e-escopo.md).

| Área | Responsabilidade |
|---|---|
| `src/auth/` | Sessão, projeção de usuário, guardas e papéis |
| `src/users/` | Administração de usuários; self-service deve ter contrato próprio |
| `src/diseases/`, `questions/`, `symptoms/`, `criteria/` | Conteúdo, regras, respostas e configuração clínica |
| `src/triage/` | Snapshots RULES, histórico unificado e exclusão |
| `src/prediction/` | Cliente privado, schema, configuração ativa, associação e submissão MODEL |
| `src/dashboard/`, `geocoding/` | Agregações/geocodificação sujeitas a precisão e privacidade |
| `src/health-units/` | Unidades e situação cadastral |
| `src/rate-limit/` | Quotas de login/predição/tráfego |
| `prisma/` | Schema, migrations e seeds controlados |
| `scripts/`, `test/` | Suítes descartáveis, smoke e HTTP |

## Persistência e legado

Entidades de referência incluem `RulesTriage`, `ModelTriage`, vínculos de modelos e submissões idempotentes. `PredictionModelTriage` e rotas `/prediction/*` pertencem ao legado; não descrevem sozinhas o caminho MODEL V1.

`ModelTriage` guarda identidade/snapshots; submissão controla chave/estado/tombstone. Registry e binários de modelo pertencem ao serviço privado, não à tabela clínica ou diretório público.

Histórico une tipos sem reconstruir snapshot antigo por relações atuais. Banco é fronteira de persistência, não integração direta entre NestJS/Django.

## Mudanças seguras

Evoluir com migrations aditivas quando cabível e testar cadeia desde vazio/backfill em PostgreSQL descartável. Não editar migrations antigas aplicadas, executar seed destrutivo ou migrar banco compartilhado como consequência de atualizar documentação.

Inventariar consumidores antes de remover legado. Detalhes em [contratos](../../referencia/contratos.md) e [execução](../../operacao/execucao-local.md).
