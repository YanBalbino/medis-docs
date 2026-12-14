# `medis-back` — visão geral

**Natureza:** responsabilidade-alvo. **Stack de referência:** NestJS, TypeScript, Prisma, PostgreSQL e JWT web em cookie. **Base:** [fontes](../../referencia/fontes-e-escopo.md).

## Responsabilidades

- Sessão, validação de identidade, RBAC e ownership no servidor.
- Conteúdo de doenças, perguntas/pesos, faixas, sintomas, critérios e unidades.
- Configuração ativa e associações ADMIN separadas do CRUD genérico de doença.
- RULES transacional e MODEL com reserva de intenção, chamada privada, validação e snapshots.
- Consultas próprias de submissão, histórico paginado, detalhe e exclusão.
- Perfil self-service/credenciais separados da administração de usuários.
- Gateway ADMIN autorizado de ciclo de artefatos e autoria auditável.
- Geodados com cobertura RULES/MODEL, precisão, supressão e logs mínimos.
- Migrations, backup/restauração e configuração operável.

## Invariantes

Usuário vem da sessão, não do body. Django recebe somente features/IDs técnicos, sem localização ou JWT de paciente. Backend não repete inferência automaticamente, não muda modo na falha e responde sucesso apenas após persistir.

Resultado histórico não depende do schema/regra atual. Controle de chave evita triagem duplicada confirmada; não promete exatamente uma execução física sob toda falha.

## Escopo e aceite

Self-service, privacidade geo, gateway de artefatos e operação pertencem ao alvo mesmo pendentes de implementação/decisão. Aceite exige negações USER A/B/ADMIN, concorrência, falhas, migrations desde vazio em banco descartável e integração real com consumidores.

[Contratos](../../referencia/contratos.md), [submissões](../../referencia/submissoes.md), [estrutura](estrutura.md) e [operação](../../operacao/ambiente.md) detalham fronteiras.
