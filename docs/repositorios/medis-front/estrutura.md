# `medis-front` — estrutura e fronteiras

**Natureza:** mapa de implementação, não organização obrigatória eterna. **Base:** [fontes](../../referencia/fontes-e-escopo.md).

```text
src/
  components/       UI, layouts, guardas, contextos, formulários e recuperação
  pages/            Pages Router: público, doença/triagem/histórico, perfil e ADMIN
  services/         serviços de sessão
  utils/            transporte, contratos runtime e helpers de domínio
  styles/           estilos
public/             assets públicos
tests/              testes unitários, browser e integração (na raiz do repo)
```

`tests/` fica na raiz, ao lado de `src/` e `public/`. Nomes/pastas legados não comprovam consumo ativo ou entrega de funcionalidade.

| Fronteira | Referências de código |
|---|---|
| Sessão/identidade e cache | `components/context/auth.tsx`, `services/auth-service.ts` |
| Transporte do gateway | `utils/axios.ts`, `utils/consts.ts`, queries/mutations |
| Configuração, schema e params | `utils/active-triage.ts`, `model-gateway.ts`, `model-form.ts` |
| Persistência/resultados | `utils/rules-triage.ts`, `model-submission.ts`, `triage-history.ts` |
| Recuperação por intenção | `SubmissionRecovery.tsx`, `utils/submission-recovery.ts`, `use-submission-recovery.ts` |
| Rotas/SSR e ADMIN | `RouteGuard.tsx`, layouts e `pages/admin/` |
| Aceite | `tests/`, `playwright.config.ts`, `playwright.integrated.config.ts` |

Essas referências podem incluir código local ainda não versionado no recorte analisado. Não atribuir tudo ao HEAD antigo nem habilitar UI antes de contrato backend compatível.

Antes de criar novo helper de HTTP/metadata, verificar fronteira existente. Não duplicar cálculo de regra, preprocessing ou interpretação clínica em componentes.

Veja [submissões](../../referencia/submissoes.md) e [execução/testes](../../operacao/execucao-local.md).
