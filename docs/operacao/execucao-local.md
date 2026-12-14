# Execução local e verificação

**Natureza:** runbook de referência para desenvolvimento/QA sintético. Não é procedimento autorizado de deploy ou prova de instalação limpa. **Base:** scripts/READMEs e planos listados em [fontes](../referencia/fontes-e-escopo.md).

## 1. Pré-requisitos e limites

- Checkouts irmãos `medis-front`, `medis-back`, `medis-modelos`, `medis-docs`.
- Node/pnpm compatíveis com manifests/lockfiles e Python compatível com requirements (baseline de modelos: Python 3.12).
- PostgreSQL; para smoke, ferramentas `pg_config`, `initdb` e `pg_ctl` acessíveis.
- Para runtime real: Linux/cgroup v2, Docker, imagem local, seccomp e permissões privadas.
- Para browser: dependências Playwright e Chromium no frontend.

Pacotes QA reais e imagem não são obtidos automaticamente de clone limpo. Ausência de artefatos/proveniência impede esse modo de smoke; não baixar/treinar com dados de pessoas para contornar dependência.

!!! warning "Banco e segredos"
    Antes de qualquer comando com banco, confirme host, nome, usuário e descartabilidade/autorização. Não executar seed/reset em banco compartilhado. `prisma/seed-test.ts` apaga dados existentes e não integra setup genérico. Não reutilizar credenciais nem dados clínicos reais no QA.

Comandos desta página são instruções para execução consciente; atualizar documentação não os executa nem autoriza infraestrutura real.

## 2. Preparar dependências e configuração

Em cada checkout Node, instalar a partir do lockfile:

```bash
pnpm install --frozen-lockfile
```

No checkout `medis-modelos`:

```bash
python3 -m venv venv
venv/bin/python -m pip install -r modelos/requirements.txt
```

Criar configuração local a partir de `.env.example` sem sobrescrever `.env` existente; substituir placeholders e conferir [variáveis](variaveis-de-ambiente.md). Injetar ambiente no launcher NestJS; não presumir carregamento automático. Nunca executar `source` em arquivo não confiável.

Backend, após confirmar ambiente:

```bash
pnpm exec prisma generate
```

### Migrations — somente alvo confirmado

Para banco novo, descartável e dedicado, ou aplicação explicitamente autorizada com backup/restauração:

```bash
# No medis-back, com DATABASE_URL já conferida.
pnpm exec prisma migrate status
pnpm exec prisma migrate deploy

# No medis-modelos, com alvo SQLite/settings conferidos.
venv/bin/python manage.py check
venv/bin/python manage.py migrate
```

Não aplicar essas migrations ao banco local existente por conveniência. Migração não cria contas sintéticas automaticamente; não executar seed destrutivo como solução para login.

## 3. Caminho mais controlado: smoke descartável

Com dependências instaladas, na raiz que contém os checkouts:

```bash
bash medis-back/scripts/smoke-model-read.sh
```

Runner prepara bancos/storage temporários, serviços e fixtures sintéticas, testa autenticação/contratos/RULES e encerra recursos próprios. Não usa banco compartilhado nem precisa de modelo real no modo padrão. Ler pré-requisitos/saída do runner antes de executar.

Modo MODEL/browser, **somente com pacotes QA locais e imagem identificados**:

```bash
SMOKE_REAL_MODELS=1 SMOKE_BROWSER=1 \
  bash medis-back/scripts/smoke-model-read.sh
```

Esse modo valida pacotes, inferência, snapshots, replay, recuperação e indisponibilidade conforme specs presentes no checkout. Imprime identidades/relatórios, não é teste clínico, deploy ou treino reproduzido. Não somar testes repetidos como novos cenários.

## 4. Subida manual de referência

Para trabalho interativo, usar alvos dedicados e ambiente já conferido:

1. PostgreSQL/migrations autorizados.
2. Supervisor/runtime, quando for executar MODEL.
3. Django e worker de publicação.
4. NestJS.
5. Next.js.

No checkout `medis-modelos`, construir imagem sem pacotes/segredos de usuário:

```bash
docker build -f runtime/Dockerfile -t medis-model-runtime:dev .
IMAGE_ID="$(docker image inspect medis-model-runtime:dev --format '{{.Id}}')"
install -d -m 700 .runtime/ipc .runtime/packages
env -i PATH=/usr/bin:/bin "$PWD/venv/bin/python" -m modelos.runtime.supervisor \
  --socket "$PWD/.runtime/ipc/runtime.sock" \
  --storage "$PWD/.runtime/packages" --image "$IMAGE_ID"
```

Em outro terminal, configurar Django com esse mesmo digest, socket absoluto e storage. Não passar segredos ao supervisor. Se houver socket antigo, confirmar que processo terminou antes de qualquer remoção; não apagar socket ativo nem abrir permissões para contornar falha.

Processos Django, em terminais/serviços separados:

```bash
venv/bin/python manage.py runserver 127.0.0.1:8000
venv/bin/python manage.py process_model_publications
```

Limpeza, em agendamento supervisionado ao menos horário:

```bash
venv/bin/python manage.py prune_inference_responses
```

Comando isolado não comprova agendamento persistente. Não publicar drafts/candidatos por edição manual. Guia de pacote: [metadata](../repositorios/medis-modelos/contrato-metadata.md) e [ciclo](../repositorios/medis-modelos/ciclo-de-vida.md).

Em `medis-back`, com ambiente carregado:

```bash
pnpm dev
```

Em `medis-front`, `NEXT_PUBLIC_API_URL` deve apontar ao NestJS, nunca Django:

```bash
pnpm dev
```

Runserver/Next dev não são servidores de produção. Sem modelo ativo/runtime pronto, catálogo vazio ou `/ready=503 MODEL_NOT_READY` é esperado; não falsificar flags/revisão para obter 200.

## 5. Saúde e diagnóstico

```bash
curl --fail http://127.0.0.1:8000/health
curl --fail http://127.0.0.1:8000/ready
```

| Sintoma | Verificar | Não fazer |
|---|---|---|
| Readiness 503 sem publicação | Registry e pacote validado/disponível | Editar JSON para publicar |
| Socket/imagem inválidos | Processo, UID/permissão, digest e Docker | Carregar pickle no Django |
| Backend 503 de integração | URL/token/rede/runtime, logs sanitizados | Expor token ou expirar sessão do paciente |
| POST timeout após envio | Consulta da chave/histórico | Criar chave nova ou retry automático |
| 429 | `Retry-After` e intenção preservada | Limpar marcador/payload para recomeçar |
| Mapa sem localização/erro | Precisão, política, cobertura e estado da camada | Inventar coordenada ou confundir erro com vazio |

Credenciais internas não devem aparecer em linha de comando compartilhada/log. Não fazer `curl` de publicação com segredo real salvo em histórico de shell.

## 6. Checks de aplicação

Referência, não executados pela revisão documental:

```bash
# medis-front
pnpm lint
pnpm typecheck
pnpm test
pnpm build
pnpm test:e2e
pnpm test:e2e:production

# medis-back
pnpm lint
pnpm test --runInBand
pnpm test:e2e --runInBand
pnpm build
bash scripts/test-model-submission-db.sh

# medis-modelos: settings de teste, sem banco compartilhado
DJANGO_SETTINGS_MODULE=prediction_models.test_settings \
  venv/bin/python manage.py test modelos
```

Testes Docker/QA de modelos são opt-in; padrão com skips não equivale à suíte completa. Testes frontend HTTP-controlados não provam RBAC real; smoke/browser integrado e testes DB têm escopos distintos.

Antes de deploy real, fechar [E7/pendências operacionais](../decisoes/pendencias.md#p07-operacao-e-reprodutibilidade), registrar commits/pacotes/imagem e ensaiar backup/restauração. Uso com pessoas mantém portão clínico/privacidade independente.
