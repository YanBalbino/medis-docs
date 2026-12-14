# Ciclo de vida de modelos

**Natureza:** contrato-alvo de gestão técnica, incluindo gateway/UI ADMIN de E6 ainda pendentes. **Base:** ADR/contrato de integração e runtime em [fontes](../../referencia/fontes-e-escopo.md).

## Identidade e estados

Família é slug; versão é pacote imutável. Registry vincula versão, hash do artefato, hash da metadata normalizada, relatório, digest da imagem e datas.

```text
QUARANTINED → VALIDATING → DRAFT → PUBLISHED ⇄ DEACTIVATED
                    └────→ REJECTED
```

| Estado | Regra |
|---|---|
| `QUARANTINED` | Upload recebido, bytes privados, sem inferência disponível |
| `VALIDATING` | Worker processa validação isolada |
| `DRAFT` | Validação técnica concluída; não aparece no catálogo publicado |
| `REJECTED` | Falha de validação; erro sanitizado e política de limpeza |
| `PUBLISHED` | Única versão da família para novas inferências, com integridade/relatório válidos |
| `DEACTIVATED` | Não atende novas inferências; pode ser alvo de rollback controlado |

Revisão clínica é eixo independente do lifecycle técnico. Upload é normalizado para revisão pendente; nenhuma flag submetida aprova clinicamente.

## Jornada administrativa final

1. ADMIN autenticado envia pacote ao **NestJS**, nunca diretamente ao Django.
2. Gateway valida permissão, tamanho/formato e identidade; registra ator verificado.
3. API privada recebe artefato/metadata, calcula hashes e retorna `202` em quarentena.
4. Worker valida em sandbox e persiste relatório ligado à identidade/imagem; UI consulta estado/checks.
5. ADMIN publica explicitamente DRAFT validado; registry troca versão publicada atomicamente.
6. Desativação/rollback exigem confirmação, integridade e preservação da configuração das doenças.
7. Eventos de upload, validação, publicação, desativação, rollback, associação e troca de modo ficam auditáveis sem payload clínico.

Token interno autentica serviço, não ADMIN final. Request ID não é autoria. Transporte/armazenamento da autoria verificada e coordenação entre bancos devem ser fechados em [P05](../../decisoes/pendencias.md#p05-autoria-admin-e-consistencia-entre-servicos), sem introduzir JWT de paciente no Django.

## Publicação, desativação e rollback

- Uma única versão publicada por família, com unicidade persistente.
- Publicação nova preserva anterior; não sobrescrever arquivo/metadata usados em histórico.
- Backend precisa impedir desativação/remoção de associação que deixe doença com referência ativa inválida. Mudança explícita para RULES é decisão ADMIN, não fallback de indisponibilidade.
- Rollback exige alvo `DEACTIVATED`, relatório válido e hashes íntegros; desativa versão atual e restaura alvo em transação no registry.
- Evento identifica alvo, versão substituída, request ID e autoria conforme contrato de auditoria.
- Rollback não aprova revisão clínica nem reescreve snapshots passados.

Atomicidade do registry não é transação distribuída automática com PostgreSQL. Concorrência, falha entre serviços, replay administrativo e recuperação precisam de contrato/testes E6.

## Storage e remoção

Pacotes ficam em raiz privada, com caminhos controlados/imutáveis por identidade/hash. Estado é confiável no banco; presença em um diretório chamado `published` não publica pacote.

Desenho de runtime usa uma raiz imutável e estados persistidos. Referências antigas ilustram áreas físicas separadas; segregação adicional permanece decisão operacional [P06](../../decisoes/pendencias.md#p06-storage-e-banco-do-registry). Requisitos obrigatórios são privacidade, isolamento de acesso, imutabilidade, integridade e transições controladas, não nomes de diretórios.

Versão usada em histórico não sofre delete físico como forma de atualização. Eventual remoção de rascunho nunca usado depende de política segura, sem quebrar referências; não há DELETE administrativo novo definido por esta página. GC de órfãos/rejeitados e backup consistente exigem procedimento próprio.

## Critérios de aceite

Testar negações USER/anônimo, upload inválido, validação falha, versão repetida, concorrência de publicação, desativação em uso, rollback, reinício, falha entre serviços e replay de ação. Conferir eventos/ator e estado dos dois serviços, não apenas sucesso visual.

Rotas estão em [contratos HTTP](../../referencia/contratos.md#5-administracao-de-modelos); isolamento em [runtime](runtime.md). Publicação técnica não autoriza uso com pessoas.
