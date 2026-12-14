# Ambiente e dependências

**Natureza:** topologia operacional-alvo; instalação final ainda depende de E7. **Base:** [fontes](../referencia/fontes-e-escopo.md).

## Matriz de dependências

| Componente/capacidade | Depende de | Persistência |
|---|---|---|
| Frontend | NestJS acessível e configuração de build | Estado/cache cliente mínimo; sem credencial legível |
| Sessão, conteúdo, RULES e histórico | NestJS + PostgreSQL | Banco transacional |
| Schema/novas triagens MODEL | Backend + Django + registry/storage + supervisor/imagem | Triagem no backend; cache técnico no Django |
| Consulta de submissão confirmada | Backend + PostgreSQL | Não depende de schema/Django ativos |
| Publicação | API privada + worker + runtime + pacote íntegro | Registry, relatório e storage |
| Mapas | Backend + dados/localização permitidos e política geo | Agregações controladas |
| Geocodificação opcional | Backend + provedor autorizado | Política de cache/minimização própria |

Ausência de modelo publicado torna readiness MODEL negativa; não significa que todo histórico/RULES dependa de inferência. Ainda é necessário definir/testar health/readiness próprios do gateway por capacidade; não inventar endpoints existentes.

## Rede e processos

- Portas locais usuais: Next.js `3000`, NestJS `3030`, Django `8000` em loopback/rede privada.
- Somente gateway de negócio é acessível pelo browser; origens/cookies/TLS são configurados juntos.
- API Django não habilita CORS público nem recebe JWT de usuário.
- API, worker e supervisor são processos supervisionados; Docker só é usado pelo supervisor, não pelo processo HTTP.
- Socket/runtime/storage são privados. UID/permissões e acesso ao daemon precisam de desenho de deploy, sem expor socket Docker ao web/container de inferência.

Desenvolvimento conjunto da V1 não obriga instalações distintas QA/produção nem endpoint de identificação de ambiente. Isso não autoriza testar com dados reais ou dispensar isolamento.

## Persistência e recuperação

Backend usa PostgreSQL; Django usa SQLite no checkout e storage privado. Motor definitivo do registry, escala e segregação física ainda são [P06](../decisoes/pendencias.md#p06-storage-e-banco-do-registry).

Backup/restauração deve preservar consistência entre registry, metadata, artefato e relatórios, além do banco clínico. Reaplicar exclusões quando necessário e verificar hashes antes de ativar/restaurar pacote. Não afirmar restauração comprovada sem ensaio no alvo.

## Portão operacional E7

Antes de deploy com pessoas, verificar:

- TLS/rede, hosts/proxy, segredos/rotação e configuração `check --deploy`.
- Migrations revisadas/autorizadas, backup e plano de restauração.
- Supervisor/imagem por digest, worker, limpeza horária de cache, GC seguro e retenção.
- Logs/auditoria sanitizados, alertas e capacidade de retirar/desativar versão.
- Restart/falhas/concorrência, quotas e limites no número real de instâncias.
- Manifest de commits/imagem/pacotes/dependências; pacotes externos identificados não equivalem a treino/build reproduzíveis.

Comandos de desenvolvimento e smoke: [execução local](execucao-local.md). Configuração: [variáveis](variaveis-de-ambiente.md). Decisões humanas não fechadas: [pendências](../decisoes/pendencias.md).
