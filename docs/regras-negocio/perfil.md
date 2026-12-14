# Perfil e credenciais

**Natureza:** requisito final E4; contrato de edição ainda pendente. **Base:** planos backend/frontend em [fontes](../referencia/fontes-e-escopo.md).

## Separação de responsabilidades

| Operação | Regra |
|---|---|
| Consultar sessão | `GET /auth/me`, identidade do cookie, projeção segura |
| Editar próprio perfil | Self-service autenticado, somente campos explicitamente permitidos |
| Alterar senha | Operação própria autenticada; fora do PATCH genérico |
| Administrar usuários | Contrato ADMIN separado; não é mecanismo de edição própria |

Frontend não envia `userId` para escolher dono. Nunca retornar hash de senha, aceitar mudança livre de papel ou permitir mass assignment de campos internos.

## Requisitos de aceite

- USER A não lê/edita perfil ou credenciais de B, inclusive por alteração de rota/body.
- ADMIN não obtém atalho que dispense verificações de credencial/ownership.
- UI oferece apenas campos retornados/editáveis pelo contrato real.
- Atualização válida persiste e reconcilia projeção de sessão/cache; atualização inválida não apresenta sucesso.
- Senha não aparece em resposta, log, cache persistido ou armazenamento de recuperação.
- Perda/expiração de sessão é distinguida de indisponibilidade técnica.

## Decisões ainda necessárias

Antes de habilitar edição, fechar nomes dos endpoints, campos editáveis, regras de validação, reautenticação e efeitos de troca de senha/e-mail sobre sessões. Não se documenta um PATCH self-service fictício nem se considera `GET /auth/me` prova de edição pronta.

Responsáveis e critérios de fechamento: [P01 — perfil](../decisoes/pendencias.md#p01-perfil-e-credenciais).
