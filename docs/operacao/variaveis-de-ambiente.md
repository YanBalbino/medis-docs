# Variáveis de ambiente

**Natureza:** referência de configuração observada nos `.env.example` e consumidores; requisitos de deploy são alvo E7. **Base:** [fontes](../referencia/fontes-e-escopo.md).

Não versionar `.env`, segredos, bancos ou storage. Valores de exemplo não são credenciais utilizáveis. Copiar arquivo não garante que todo launcher o carregue: NestJS usa `process.env`; Django carrega `.env` pelo settings. Confirmar ambiente efetivamente recebido pelos processos.

## Frontend

| Variável | Regra |
|---|---|
| `NEXT_PUBLIC_API_URL` | Origem pública do NestJS; incorporada no build Next.js; não é segredo |

Nenhuma URL/token Django é `NEXT_PUBLIC_*`. Troca de URL pública requer rebuild quando incorporada ao bundle. Não configurar `NEXT_PUBLIC_ML_API_URL` nem fallback browser → Python.

## Backend

| Variável | Obrigatória/uso | Segredo |
|---|---|---|
| `DATABASE_URL` | PostgreSQL; conferir host/banco antes de migration/seed | Sim, contém credenciais |
| `JWT_SECRET` | Assinatura de sessão, longa/aleatória | Sim |
| `AUTH_COOKIE_SECURE` | `true` para HTTPS; produção força cookie seguro | Não |
| `NODE_ENV` | Modo do processo, influencia segurança do cookie | Não |
| `FRONTEND_ORIGINS` | Origens permitidas, separadas por vírgula; alinhar com política de origem/CSRF | Não |
| `MODEL_SERVICE_URL` | Origem privada HTTP(S), sem credenciais/path/query/hash; necessária ao cliente V1 | Infraestrutura privada |
| `MODEL_SERVICE_TOKEN` | Compartilhado somente com Django, mínimo 32 caracteres, distinto de `JWT_SECRET` | Sim |
| `PREDICTION_API_URL` | Compatibilidade de `/prediction/*`; não substitui cliente V1 | Infraestrutura privada |

Cookie web de referência dura sete dias, é HttpOnly, SameSite=Lax e Secure em produção. Esses valores são baseline, não política universal para qualquer topologia cross-site.

Timeout de inferência do cliente V1 é constante de 10s na referência atual; não existe variável de timeout disponível só porque o contrato menciona possibilidade de configuração.

## Django e runtime

| Variável | Regra/baseline | Segredo |
|---|---|---|
| `DJANGO_ENV` | `development`, `test` ou `production`; não é perfil de bypass clínico | Não |
| `DJANGO_DEBUG` | Padrão falso; proibido verdadeiro em produção | Não |
| `DJANGO_SECRET_KEY` | Obrigatória, mínimo 32 caracteres; diferente do token de serviço | Sim |
| `DJANGO_ALLOWED_HOSTS` | Lista obrigatória; wildcard proibido em produção | Não |
| `DJANGO_SECURE_SSL_REDIRECT` | Padrão verdadeiro em produção; revisar proxy/TLS antes do deploy | Não |
| `DJANGO_LOG_LEVEL` | Padrão `INFO`; nunca habilitar logs de payload/segredos | Não |
| `MODEL_SERVICE_TOKEN` | Mesmo token privado do backend; mínimo 32 caracteres, sem placeholder | Sim |
| `MAX_MODEL_UPLOAD_SIZE_MB` | Inteiro positivo; padrão 200 | Não |
| `MAX_PREDICTION_BODY_SIZE_BYTES` | Inteiro positivo; padrão 65536 | Não |
| `MODEL_RUNTIME_SOCKET` | Caminho absoluto privado; vazio bloqueia inferência/validação | Infraestrutura privada |
| `MODEL_RUNTIME_IMAGE_DIGEST` | ID `sha256` da imagem controlada, igual ao usado pelo supervisor | Não é credencial |
| `MODEL_ARTIFACT_STORAGE_ROOT` | Raiz privada, fora do conteúdo estático; sem symlinks | Infraestrutura privada |
| `MODEL_RUNTIME_SUPERVISOR_UID` | UID esperado; padrão UID Django; não concede permissão por si só | Não |

Supervisor recebe `--socket`, `--storage`, `--image` e ambiente mínimo; não herda segredos web. `DATABASE_URL` do NestJS não configura banco Django; settings atuais fixam SQLite local.

`MEDIS_RUNTIME_TEST_IMAGE`, `MEDIS_QA_CANDIDATES` e `SMOKE_*` são controles de testes, não flags de aprovação/publicação de produção.

## Preparação e revisão

1. Gerar segredos por gerador criptográfico/secret manager; não reutilizar placeholders.
2. Injetar somente variáveis necessárias a cada processo, com acesso restrito.
3. Conferir bundle, respostas, logs e traces sem URL/token internos.
4. Registrar nomes/configuração não secreta e procedimento de rotação, nunca valor de segredo.
5. Ensaiar erro de token interno: gateway deve retornar falha técnica sem expulsar usuário.

Veja [execução local](execucao-local.md), [runtime](../repositorios/medis-modelos/runtime.md) e [privacidade](../seguranca/privacidade.md).
