# Runtime isolado

**Natureza:** arquitetura de execução e baseline técnico; implantação final depende de E7. **Base:** desenho `medis-modelos/docs/RUNTIME_V1.md` e código `modelos/runtime/`, registrados em [fontes](../../referencia/fontes-e-escopo.md).

## Fronteira de execução

```text
NestJS → HTTP privado → Django → IPC privado → supervisor → container por operação
                         │
                   registry/storage
```

- Django valida token/JSON/params, resolve identidade e normaliza resposta; não desserializa pickle.
- Worker de publicação usa o mesmo isolamento para validação executável.
- Supervisor separado resolve referências autorizadas e controla imagem/mounts/recursos.
- Runner carrega artefato apenas dentro da sandbox. Não recebe usuário, doença, localização ou segredos.
- Nenhuma falha autoriza fallback de carga local, execução livre ou retry automático.

## Controles

Linux/cgroup v2 e Docker são baseline da implementação. Sandbox usa usuário não root, rede desabilitada, capabilities removidas, `no-new-privileges`, seccomp, raiz/pacote somente leitura e temporário limitado. Não recebe socket Docker, namespaces/diretórios sensíveis ou ambiente completo do serviço web.

Cliente não escolhe comando, caminho, imagem ou dependências por request. Rejeitar symlinks/traversal e conferir integridade entre staging, publicação e execução. Imagem contém dependências previamente fixadas; não instalar conteúdo de upload.

IPC usa socket Unix privado, verificação de UID do par e resposta estrita. Baseline atual usa socket `0600` e diretório `0700` com mesmo UID entre Django/supervisor; separação operacional de contas/permissões ainda requer desenho. Não conceder Docker ao processo web para contornar isso.

## Orçamento de referência

| Recurso | Inferência | Validação |
|---|---|---|
| Memória | 512 MiB | 512 MiB |
| CPU | 1 CPU | 1 CPU |
| Processos | 64 | 64 |
| Temporário | 16 MiB | 16 MiB |
| Tempo da sandbox, incluindo carga | 5s | 60s |
| Entrada/saída JSON | 64 KiB por direção | 64 KiB por direção |

Supervisor reserva até 8s para inferência incluindo fila/criação/encerramento; cliente NestJS tem timeout 10s. Valores são baseline, precisam de medição em conjunto e não equivalem a SLA. Mudança de prazo/recurso exige compatibilidade, não retirada de isolamento.

## Protocolo e saída não confiável

Protocolo privado versionado usa `VALIDATE`, `PREDICT` e probe `HEALTH`, com identidade do pacote, UUID e digest da imagem. O HTTP público não expõe esse canal.

Supervisor/Django conferem schema, tamanho, operação, IDs, hashes, digest, classes e probabilidades finitas/coerentes. Runner de referência usa um vetor `predict_proba` para derivar classe prevista, sem segunda inferência para compor resposta.

Stdout/stderr do artefato é limitado/descartado; traceback e texto bruto não cruzam a fronteira. Timeout encerra sandbox/descendentes e produz erro controlado. Relatório técnico vincula pacote e imagem, não comprova honestidade do estimador nem validade clínica.

## Liveness e readiness

- `/health`: processo vivo.
- `/ready`: registry não vazio, todos os pacotes publicados íntegros, relatório válido e supervisor/imagem acessíveis.
- Probe IPC/Docker verifica capacidade sem carregar artefato, executar inferência ou criar container.
- Sem publicação ou runtime íntegro: `503 MODEL_NOT_READY`, sem paths/tokens/stack trace.

Não confundir readiness MODEL com indisponibilidade obrigatória de todas as operações RULES/histórico. O gateway precisa distinguir capacidades/dependências; endpoints próprios de saúde devem ser definidos/testados em E7, não presumidos existentes.

## Operação necessária

Supervisionar API, supervisor e worker; agendar limpeza de cache; testar concorrência/reprocessamento obsoleto, backup/restauração e GC seguro. Fixar identidade da imagem e verificar fontes/dependências; imagem local não prova build/treino reproduzíveis.

[Execução local](../../operacao/execucao-local.md) fornece comandos de referência. [Pendências](../../decisoes/pendencias.md) mantêm decisões operacionais e clínicas separadas de entrega técnica.
