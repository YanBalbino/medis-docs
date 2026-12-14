# `medis-modelos` — estrutura e fronteiras

**Natureza:** mapa de implementação. **Base:** [fontes](../../referencia/fontes-e-escopo.md).

```text
prediction_models/       configuração, middleware e URLs Django
modelos/
  runtime/               protocolo, registry, staging, supervisor e runner
  management/commands/   worker e limpeza de cache
  migrations/            persistência de publicação/inferência
  tests/                 contratos, runtime e integração Docker
scripts/                 validação estática, staging e ferramentas de autoria
runtime/                 Dockerfile e dependências da imagem controlada
manage.py                comandos Django
```

| Fronteira | Referências |
|---|---|
| Validação sem executar artefato | `modelos/metadata_validation.py`, `scripts/validate_metadata.py` |
| Persistência | `modelos/models.py`, migrations |
| Pacotes/publicações | `modelos/runtime/packages.py`, `publications.py`, `registry.py` |
| Execução isolada | `protocol.py`, `client.py`, `transport.py`, `supervisor.py`, `sandbox.py`, `worker.py` em `modelos/runtime/` |
| Operação | Comandos `process_model_publications`, `prune_inference_responses` |

Worker/runner de sandbox e comando worker de publicações são responsabilidades distintas, mesmo quando nomes de arquivos se aproximam.

Diretórios históricos `covid_predicao_*` e serviços legados não constituem fonte do catálogo ativo. `.runtime/` guarda estado/pacotes locais privados; não é fonte versionada, diretório estático público ou evidência de release reproduzível.

SQLite é persistência atual do Django; PostgreSQL é do NestJS. Não tratar presença de banco local como permissão para consultá-lo, apagá-lo ou migrá-lo.

Veja [ambiente](../../operacao/ambiente.md) e [runtime](runtime.md).
