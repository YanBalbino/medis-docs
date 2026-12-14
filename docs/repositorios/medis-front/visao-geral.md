# `medis-front` — visão geral

**Natureza:** responsabilidade-alvo; inventário de stack é referência de implementação. **Base:** [fontes](../../referencia/fontes-e-escopo.md).

Aplicação Next.js/React/TypeScript com Pages Router, React Query, Tailwind e componentes Radix. Versões exatas pertencem a `package.json`/lockfile, não a uma promessa arquitetural.

## Responsabilidades

- Conteúdo público, cadastro/login, sessão consultada em `GET /auth/me` e áreas USER/ADMIN.
- Formulários RULES/MODEL a partir de configuração/schema autorizados pelo backend.
- Chave por intenção, recuperação de respostas perdidas e estados seguros após reload/429.
- Exibição de resultado persistido, histórico paginado, snapshot e exclusão própria.
- Perfil self-service, mapas com significado/privacidade e ciclo ADMIN completo previstos no produto final.
- SSR/hidratação coerentes, feedback de falha, acessibilidade e responsividade verificáveis.

## Limites

Frontend fala somente com NestJS. Não possui URL/token Django, não armazena JWT legível, não escolhe dono e não produz predição/escala clínica paralela. Guarda de rota não substitui autorização no backend.

Cache e estado privados são isolados por identidade. Marcador de recuperação guarda somente chave/prazo; payload clínico não é persistido para facilitar retry. Sem resultado confirmado após reload, bloqueio seguro é preferível a nova intenção automática.

## Aceite e dependências

Testar sessão/logout/ownership, schema e valores `0`/`false`, recuperação, histórico, perfil, mapas, ADMIN e indisponibilidade sem fallback. Distinguir HTTP controlado de browser com serviços reais; dados sintéticos não validam clinicamente o produto.

Perfil, mapas protegidos e gestão completa de artefatos dependem de contratos/serviços E4–E6. Detalhes: [estrutura](estrutura.md), [fluxos](../../visao-geral/fluxos-principais.md), [contratos](../../referencia/contratos.md) e [pendências](../../decisoes/pendencias.md).
