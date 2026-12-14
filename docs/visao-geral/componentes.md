# Componentes do ecossistema

**Natureza:** responsabilidades-alvo. **Base:** [arquitetura](arquitetura-geral.md).

| Componente | Responsabilidade | Não deve fazer |
|---|---|---|
| `medis-front` | UI Next.js, sessão consultada no servidor, formulários, recuperação, histórico, perfil, mapas e ADMIN | Chamar Django; escolher dono/versão/hash; recalcular resultado; guardar JWT em storage |
| `medis-back` | Sessão, RBAC, ownership, regras, gateway, snapshots, intenções, histórico e agregações | Repassar PII ao modelo; repetir inferência automaticamente; inventar fallback clínico/geográfico |
| API Django | Token de serviço, catálogo/schema publicados, params, registry e respostas normalizadas | Autorizar paciente; carregar pickle; aceitar flags de upload como publicação/aprovação |
| Worker de publicação | Consumir validações persistidas e registrar relatório técnico | Confundir sucesso técnico com aprovação clínica |
| Supervisor | IPC privado, referências controladas, criação/encerramento de sandbox | Receber segredos web; aceitar comandos/caminhos arbitrários do cliente |
| Sandbox | Carregar artefato e validar/inferir sob limites | Acessar rede, segredos, registry ou escrita no pacote |
| PostgreSQL | Domínio e histórico do backend | Servir binários de modelo ou funcionar como interface direta de integração Django |
| Registry e storage | Estados duráveis, identidades/hashes, relatórios e pacotes imutáveis | Descobrir publicação por simples presença de diretório/flag JSON |
| `medis-docs` | Requisitos, contratos, decisões e runbooks | Declarar release/validação clínica com base em planejamento |

Worker, supervisor e sandbox são componentes de execução de `medis-modelos`, não novos repositórios. Geocodificação é dependência externa opcional do backend, sujeita a finalidade e privacidade.

## Fronteiras de validação

Frontend valida experiência; backend valida negócio e autorização; Django valida protocolo/params; supervisor valida referências/recursos; runner valida compatibilidade do artefato. Resposta atravessa validação de saída em sentido inverso.

Falhar em uma fronteira não permite pular outra. Veja [runtime](../repositorios/medis-modelos/runtime.md) e [ambiente](../operacao/ambiente.md).
