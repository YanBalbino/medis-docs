# MeDiS — documentação central

Arquitetura-alvo, regras de negócio, contratos e decisões dos três serviços. Requisito futuro não significa funcionalidade entregue; publicação técnica não equivale a aprovação clínica.

Este repositório contém **a aplicação de documentação em MkDocs**, não o código dos três serviços. Você pode rodar o site sozinho ou consultar abaixo como preparar o MeDiS completo para desenvolvimento.

- [Rodar a documentação](#rodar-a-documentação)
- [Verificar alterações](#verificar-alterações)
- [Rodar o MeDiS completo](#rodar-o-medis-completo)
- [Problemas comuns](#problemas-comuns)
- [Contribuir](#contribuir)

## Rodar a documentação

Pré-requisitos: Python 3.12 (baseline do CI), `pip` e suporte a `venv`. Não precisa de Node.js, PostgreSQL, Docker ou modelos para visualizar a documentação.

Depois de clonar este repositório, abra um terminal na raiz de `medis-docs`:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/mkdocs serve --dev-addr 127.0.0.1:8001
```

Abra **http://127.0.0.1:8001** no navegador. Mantenha o terminal aberto; o site recarrega quando arquivos em `docs/` ou a configuração mudam. Use `Ctrl+C` para encerrar.

A porta 8001 evita conflito com Django local em 8000. Os comandos usam o Python da `.venv`, sem exigir ativação do ambiente. Se `venv` estiver indisponível, instale o suporte correspondente à sua distribuição antes de continuar.

Para iniciar novamente, não precisa reinstalar tudo:

```bash
.venv/bin/mkdocs serve --dev-addr 127.0.0.1:8001
```

## Verificar alterações

```bash
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/mkdocs build --strict
.venv/bin/python scripts/check_docs.py --site-dir site
```

Build estrito falha em páginas fora da navegação, links/âncoras Markdown inválidos e referências ausentes. Verificador adicional checa JSON completo em blocos/arquivos, links/âncoras e recursos referenciados pelo HTML gerado, sem rede. Testes incluem casos negativos para demonstrar detecção de erros.

CI executa os mesmos checks e disponibiliza `medis-docs-site` como artefato. Não faz deploy, não altera branches e não executa testes/migrations/inferência dos serviços.

## Rodar o MeDiS completo

Esta seção é para quem também contribuirá com os serviços. Use somente contas/entradas sintéticas e bancos dedicados de desenvolvimento. Não é um procedimento de produção nem autorização de uso com pessoas.

### 1. Organizar os repositórios

Obtenha os três checkouts com os mantenedores e mantenha esta estrutura, necessária ao runner integrado:

```text
workspace/
  medis-docs/       # este repositório
  medis-front/      # Next.js
  medis-back/       # NestJS + Prisma
  medis-modelos/    # Django + runtime privado
```

Pré-requisitos adicionais:

| Dependência | Uso |
|---|---|
| Node.js 22 e pnpm compatível com os lockfiles | Frontend/backend; Node 22 é o baseline deste guia |
| Python 3.12 e dependências de modelos | Django |
| PostgreSQL e cliente/ferramentas locais | Persistência; smoke também precisa de `pg_config`, `initdb` e `pg_ctl` |
| Linux/cgroup v2 e Docker com seccomp | Somente execução real de modelos isolados |
| Chromium/Playwright | Somente testes de navegador |

### 2. Instalar dependências e preparar arquivos locais

A partir da raiz de `medis-docs`, execute os blocos abaixo. Os parênteses mantêm cada comando no checkout indicado, sem mudar o diretório do terminal principal:

```bash
(cd ../medis-front && pnpm install --frozen-lockfile)
(cd ../medis-back && pnpm install --frozen-lockfile)
(cd ../medis-modelos && python3 -m venv venv && \
  venv/bin/python -m pip install -r modelos/requirements.txt)
```

Copie os exemplos **somente se o arquivo local ainda não existir**:

```bash
(cd ../medis-front && { test -e .env.local || cp .env.example .env.local; })
(cd ../medis-back && { test -e .env || cp .env.example .env; })
(cd ../medis-modelos && { test -e .env || cp .env.example .env; })
```

Edite os arquivos antes de iniciar os serviços:

| Arquivo | Configuração essencial |
|---|---|
| `medis-front/.env.local` | `NEXT_PUBLIC_API_URL=http://localhost:3030` |
| `medis-back/.env` | `DATABASE_URL` do banco dedicado, `JWT_SECRET`, `AUTH_COOKIE_SECURE=false` para HTTP local e `FRONTEND_ORIGINS=http://localhost:3000` |
| `medis-back/.env` | `MODEL_SERVICE_URL=http://127.0.0.1:8000` e `MODEL_SERVICE_TOKEN`; `PREDICTION_API_URL` é apenas compatibilidade legada |
| `medis-modelos/.env` | `DJANGO_ENV=development`, `DJANGO_DEBUG=false`, `DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1`, `DJANGO_SECURE_SSL_REDIRECT=false`, `DJANGO_SECRET_KEY` e o mesmo `MODEL_SERVICE_TOKEN` do backend |

Gere segredos aleatórios distintos para sessão, Django e serviço; substitua todos os placeholders. Para gerar cada valor localmente:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(48))"
```

Token de serviço deve ter ao menos 32 caracteres e ser o único valor compartilhado entre backend e Django; as outras chaves devem ser diferentes. Não compartilhe a saída, não coloque URL/token Django em `NEXT_PUBLIC_*`, não envie JWT de paciente ao Python e não versione `.env`, bancos ou pacotes locais.

Veja a [matriz completa de variáveis](docs/operacao/variaveis-de-ambiente.md) para runtime, socket, imagem e storage.

### 3. Preparar bancos dedicados

> **Atenção:** confirme host, nome do banco, usuário e descartabilidade antes de executar migrations. Não use o banco compartilhado nem execute `db push`, reset ou seed como atalho. `prisma/seed-test.ts` apaga dados existentes.

Providencie um banco PostgreSQL novo de desenvolvimento, configure `DATABASE_URL` e confira também o alvo SQLite/settings do Django. Somente depois dessa confirmação, na raiz de `medis-docs`:

```bash
(cd ../medis-back && pnpm exec prisma generate && \
  pnpm exec prisma migrate status)
```

`migrate status` pode indicar migrations pendentes e retornar código diferente de zero em banco novo. Isso é diagnóstico; não autoriza escolher outro banco ou aplicar mudanças sem conferir o alvo. Após revisão:

```bash
(cd ../medis-back && pnpm exec prisma migrate deploy)
(cd ../medis-modelos && venv/bin/python manage.py check && \
  venv/bin/python manage.py migrate)
```

Migrations não criam automaticamente catálogo clínico nem conta ADMIN. Cadastro pela aplicação cria USER; solicite aos mantenedores o procedimento autorizado de preparação de conteúdo/acesso administrativo. Não há credenciais ADMIN padrão neste guia.

### 4. Iniciar os serviços

Abra terminais separados, partindo da raiz de `medis-docs` em cada um:

```bash
# Terminal 1: serviço privado Django, após configuração e migrations.
cd ../medis-modelos
venv/bin/python manage.py runserver 127.0.0.1:8000
```

```bash
# Terminal 2: backend, carregando explicitamente .env pelo Node.js 22.
cd ../medis-back
node --env-file=.env node_modules/@nestjs/cli/bin/nest.js start --watch
```

O segundo comando inicia o modo watch do NestJS, equivalente ao script de desenvolvimento, com ambiente explícito. Não use `source` em arquivo de configuração não confiável.

```bash
# Terminal 3: frontend; Next.js lê .env.local.
cd ../medis-front
pnpm dev
```

Abra **http://localhost:3000**. Backend usa `http://localhost:3030`; navegador não deve chamar Django. Mantenha `localhost` consistente entre UI, URL pública do backend e origens permitidas para evitar problemas de cookie/CORS.

**Esses processos sozinhos não habilitam MODEL.** Inferência real também exige supervisor, imagem por digest, worker, pacote validado/publicado e associação/configuração da doença. Sem isso, catálogo vazio ou `/ready` com `503 MODEL_NOT_READY` é esperado; não altere flags/revisão para contornar o bloqueio.

Procedimento completo, incluindo supervisor e worker: [execução local](docs/operacao/execucao-local.md), [runtime isolado](docs/repositorios/medis-modelos/runtime.md) e [ciclo de modelos](docs/repositorios/medis-modelos/ciclo-de-vida.md).

Encerre os processos dos seus terminais com `Ctrl+C`. Não apague banco/storage/socket ativo para resolver erro de inicialização.

### 5. Testar a integração em ambiente descartável

Depois de instalar dependências e ferramentas PostgreSQL, este é o caminho mais controlado para verificar a integração sem preparar manualmente usuários/conteúdo em um banco persistente. Na raiz de `medis-docs`:

```bash
(cd .. && bash medis-back/scripts/smoke-model-read.sh)
```

O runner sobe serviços e bancos temporários, usa dados sintéticos e encerra/remove seus próprios recursos ao terminar. **Não deixa uma aplicação aberta para navegação.** O modo padrão não precisa de artefatos reais.

Para modelos reais e navegador, somente com imagem, Chromium e pacotes QA disponibilizados/identificados pelos mantenedores:

```bash
(cd .. && SMOKE_REAL_MODELS=1 SMOKE_BROWSER=1 \
  bash medis-back/scripts/smoke-model-read.sh)
```

Clone limpo não contém automaticamente esses pacotes. Não usar dados de pessoas, treinar modelos ou inventar aprovação para suprir a dependência. Smoke técnico não demonstra validade clínica ou prontidão de produção.

## Problemas comuns

| Problema | Próximo passo |
|---|---|
| `mkdocs` não encontrado | Use `.venv/bin/mkdocs` após instalar `requirements.txt` |
| Porta ocupada no site documental | Escolha outra porta em `--dev-addr`, sem parar processos de terceiros |
| Next.js acusa URL ausente | Configure `.env.local` no frontend e reinicie `pnpm dev` |
| Backend falha ao iniciar | Confira Node.js 22, `.env`, conexão PostgreSQL e URL/token do serviço |
| Login/sessão/CORS não funcionam | Confira hosts, origens permitidas, credenciais e cookie seguro apenas com HTTPS |
| Django responde `/ready` com 503 | Confira pacote publicado, runtime/socket/imagem; processo vivo não implica inferência pronta |
| Triagem teve timeout | Consulte a mesma chave/histórico; não gere chave nova ou retry automático |

Diagnóstico detalhado: [runbook](docs/operacao/execucao-local.md). Dúvidas de política/funcionalidade ainda não fechadas: [pendências](docs/decisoes/pendencias.md).

## Fontes e saída

- `docs/`: conteúdo e exemplo sintético de metadata.
- `mkdocs.yml`: navegação e validação.
- `scripts/`, `tests/`: verificação documental.
- `requirements.txt`: versão direta de MkDocs; não é lock completo de dependências transitivas.
- `site/`: saída local descartável/ignorada; não editar nem versionar. Fonte de verdade é Markdown/configuração.

Para revisar HTML, sempre reconstruir a partir das fontes. Publicação externa exige decisão separada; artefato de CI não autoriza release ou uso com pessoas.

## Contribuir

1. Leia [início](docs/index.md), [fontes e escopo](docs/referencia/fontes-e-escopo.md), [convenções](docs/referencia/convencoes.md) e [pendências](docs/decisoes/pendencias.md).
2. Crie uma branch de trabalho e edite fontes em `docs/`; adicione páginas novas à navegação em `mkdocs.yml`.
3. Visualize alterações no servidor MkDocs e execute os três comandos de [verificação](#verificar-alterações).
4. Abra sua contribuição com resumo, motivo e checks executados. Mudanças de contrato precisam de coordenação com os consumidores afetados.

Mantenha requisitos, implementação, evidências e decisões pendentes distintos. Não crie links indispensáveis para arquivos fora do repositório nem copie contratos concorrentes. Não inclua segredos, dados reais, `.venv/` ou `site/` na contribuição.

Validações locais não verificam disponibilidade de links externos, compatibilidade executável de modelos, validade clínica ou conformidade legal. Exemplo `docs/exemplos/metadata-tecnico-v1.json` é draft sem artefato; não contém aprovação/métricas inventadas. `CITATION.cff` omite identificadores/release não confirmados; citar o commit consultado até haver release verificável.
