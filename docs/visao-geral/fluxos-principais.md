# Fluxos principais

**Natureza:** jornadas-alvo, incluindo entregas ainda pendentes. **Base:** [arquitetura](arquitetura-geral.md), [contratos](../referencia/contratos.md) e [fontes](../referencia/fontes-e-escopo.md).

## 1. Cadastro, login e sessão

```text
Usuário → frontend → backend → PostgreSQL
                     │ valida senha e identidade
                     └→ Set-Cookie HttpOnly + projeção segura do usuário
Frontend → GET /auth/me → sessão confirmada
```

1. Cadastro envia somente campos permitidos; backend valida, confere senha/confirmação, gera hash Argon2 e cria USER.
2. Login valida credenciais no backend; cookie transporta JWT, sem retorná-lo como credencial legível ao JavaScript.
3. Frontend consulta `/auth/me` para estabelecer identidade/papel e envia cookie nas próximas chamadas.
4. Logout, troca de identidade e expiração real de sessão limpam cache/estado privados e isolam respostas tardias.
5. `401` de operação autenticada exige reautenticação; `403` indica falta de permissão. Falha técnica no bootstrap oferece recuperação, sem fingir logout.

Conteúdo público de doença não dispara consultas privadas antes de confirmar sessão. Guardas preservam markup inicial compatível com SSR/hidratação e só depois decidem navegação. RBAC continua no servidor.

## 2. Consulta de doença e escolha da triagem

```text
Frontend → conteúdo público da doença
Sessão confirmada → GET triage-config → RULES ou MODEL
```

O backend devolve a configuração ativa; frontend não escolhe modelo arbitrário nem oferece fallback em caso de erro. `MODEL` exige associação e versão publicada. Modo ativo muda por operação ADMIN específica, não pelo PATCH geral de doença.

## 3. RULES

1. Frontend carrega doença/perguntas autorizadas e coleta respostas booleanas.
2. Clique explícito congela intenção e gera UUID de idempotência.
3. Backend usa dono da sessão, valida perguntas da doença e calcula escore/faixa.
4. Triagem, respostas, snapshot e vínculo da chave são persistidos em transação única.
5. Resposta inicial `201` inclui ID; replay consistente retorna `200` com resultado original.
6. Frontend exibe resultado confirmado e histórico, sem recalcular escore.

Localização opcional só é usada conforme [regras geográficas](../regras-negocio/geodados.md). Perguntas ou pesos alterados depois não reconstroem snapshot antigo. Antes de haver commit, uma nova tentativa pode avaliar configuração vigente; não existe promessa de versionamento de questionário por intenção.

## 4. MODEL

```text
Frontend → backend: configuração e schema ativos
Frontend → backend: POST com chave + diseaseId + params
Backend → PostgreSQL: reserva de intenção
Backend → Django: params + UUID interno, sem usuário/localização
Django → supervisor → sandbox: versão imutável e execução limitada
Django → backend: identidade + classes + probabilidades
Backend → PostgreSQL: resultado/snapshots + conclusão da intenção
Backend → frontend: resultado persistido
```

Frontend monta campos pelo schema, valida UX e preserva `0`/`false`. Backend revalida associação, versão, params e resposta; Django resolve classes/target pelo valor real. Sem aprovação clínica, resultado técnico não inclui faixa/mensagem clínica.

Falha ao persistir não produz sucesso `201`. Não há chamada direta frontend → Django nem predição separada “só para exibir”.

## 5. Resposta perdida e recuperação

```text
POST → commit → resposta perdida
Reload → GET da mesma chave → resultado confirmado ou estado seguro
```

- Timeout não prova falha de gravação.
- Manter chave/intenção; consulta é somente leitura e independe do modelo/schema atuais.
- `404` não prova ausência de transação em voo; não criar chave nova automaticamente.
- Reenvio exige ação explícita, mesma chave/payload original e condição de contrato que o permita.
- `429` preserva intenção e respeita `Retry-After`; prazo vencido não dispara POST.
- Reload guarda apenas marcador mínimo; sem payload original em RAM e sem resultado confirmado, manter bloqueio/consulta/histórico.
- `410` confirmado informa exclusão; nova intenção exige confirmação explícita e outra chave, nunca ressurreição da anterior.

Estados, códigos e limites de aba/sessão estão em [submissões e recuperação](../referencia/submissoes.md). Não se promete execução física exatamente uma vez sob toda falha.

## 6. Histórico e exclusão

1. Usuário consulta lista própria paginada, com `RULES | MODEL`.
2. Detalhe usa snapshots persistidos; modelo desativado ou regras alteradas não impedem leitura.
3. Legado sem snapshot informa `UNAVAILABLE`, sem fabricar perguntas, pesos, versão ou hash.
4. Exclusão própria exige confirmação; backend remove conteúdo clínico/localização e contribuição de agregações futuras.
5. Vínculo mínimo de chave impede replay de triagem excluída.

Remoção do histórico não é promessa de eliminação imediata em cache/backups. [Retenção e exclusão](../seguranca/privacidade.md#retencao-e-exclusao) permanecem políticas coordenadas.

## 7. Perfil e credenciais

Usuário consulta/edita somente próprios campos permitidos por contrato self-service. Troca de senha é operação autenticada separada, não campo de PATCH genérico. Backend valida ownership; frontend mantém sessão coerente.

Contrato exato de edição, reautenticação e efeitos sobre outras sessões ainda depende de E4. Não usar CRUD ADMIN como atalho. Veja [perfil](../regras-negocio/perfil.md).

## 8. Administração

### Conteúdo e configuração

ADMIN mantém doenças, sintomas, critérios, perguntas, faixas e unidades. Pode associar modelos publicados e escolher modo ativo. Falha na revalidação/serviço de modelos não altera estado persistido nem exibe sucesso.

### Artefatos e versões

```text
ADMIN → frontend → gateway ADMIN → upload privado → QUARANTINED
worker → validação isolada → DRAFT ou REJECTED
ADMIN → publicação técnica → PUBLISHED
ADMIN → desativação/rollback → transição auditada
```

Upload retorna `202`, não publica. Metadata é obrigatória; versão é imutável. Desativar modelo usado exige mudar configuração de doença ou operação administrativa explícita coordenada; não deixar referência inválida. Autoria ADMIN vem do backend, não de campo livre ou request ID.

Essa jornada é requisito final E6; sua presença aqui não declara gateway/UI completos. Veja [ciclo de vida](../repositorios/medis-modelos/ciclo-de-vida.md).

## 9. Mapas e unidades

Backend agrega triagens RULES/MODEL com localização válida e permitida, janela temporal e controles de precisão/supressão. Não envia localização individual identificável como substituto de agregado protegido.

Frontend explica contagem e intensidade, distingue erro de vazio e não chama triagem de caso confirmado. Unidade ativa no cadastro não significa “aberta agora”. Granularidade, limiar mínimo e permissões finais dependem de [decisões geográficas](../regras-negocio/geodados.md).

## 10. Encerramento técnico e uso com pessoas

Aceite técnico verifica jornadas, falhas, ownership, persistência, versões, exclusão e operação em alvo isolado, com commits e evidências. Uso com pessoas exige adicionalmente revisão clínica por hash, finalidade, privacidade e liberação operacional. Não transformar smoke sintético em autorização clínica.
