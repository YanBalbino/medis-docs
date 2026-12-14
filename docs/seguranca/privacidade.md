# Segurança, privacidade e limites clínicos

**Natureza:** obrigações-alvo e políticas pendentes. **Base:** ADR de integração, contrato V1 e planos em [fontes](../referencia/fontes-e-escopo.md).

## Identidade e confiança

- Sessão web: JWT em cookie HttpOnly, `Secure` em produção, `SameSite` compatível com topologia e política de origem/CSRF.
- Frontend envia credenciais ao NestJS, não armazena JWT legível e não define papel/dono pelo body.
- Backend valida autenticação, autorização e ownership no servidor; guarda de rota é somente UX.
- Serviço Python é privado, autentica `MODEL_SERVICE_TOKEN` e não recebe JWT/cookie de usuário.
- Token de serviço deve ser distinto de `JWT_SECRET` e `DJANGO_SECRET_KEY`, sem exposição por `NEXT_PUBLIC_*`, respostas ou logs.
- CORS não é autenticação nem substituto de defesa CSRF. Configurar origens, cookies, proxy e TLS em conjunto.

Falha `401/403` entre serviços vira erro técnico sanitizado no gateway, não expiração de sessão do paciente. Limites de login/predição e tráfego devem ser testados; quotas atuais em memória não são limites distribuídos entre instâncias.

## Minimização

| Fronteira | Permitido | Proibido |
|---|---|---|
| Browser → backend | Campos do contrato, respostas/params e localização opcional permitida | Escolher dono, versão/hash, papel ou interpretação do servidor |
| Backend → Django inferência | Params mínimos, slug na rota e IDs técnicos | Usuário, CPF, nome, e-mail, telefone, endereço, localização, cookie/JWT e histórico completo |
| Django → sandbox | Identidade do pacote, operação, casos sintéticos ou params necessários | Segredos, rede, credenciais de banco, comando/path arbitrário e ambiente web completo |

Features de saúde e resultados continuam sensíveis mesmo sem identificadores diretos. Minimização não transforma dados em anônimos. Qualquer novo campo/uso precisa revisão de finalidade e contrato.

## Execução e upload

Pickle pode executar código. ADMIN autenticado, extensão, antivírus ou hash não tornam o arquivo seguro. Validação e inferência executam em sandbox; nunca voltar a carregar o mesmo pickle no processo HTTP após validá-lo.

Pacotes são privados/imutáveis; rejeitar traversal/symlinks e não instalar dependências vindas do upload. Isolamento, limites e validação de saída estão no [runtime](../repositorios/medis-modelos/runtime.md).

## Retenção e exclusão

| Dado/componente | Regra conhecida | Decisão/operação necessária |
|---|---|---|
| Triagem, respostas, snapshot e localização no backend | Exclusão própria remove conteúdo do histórico e contribuição futura | Prazo geral, propagação e verificação de eliminação |
| Tombstone de submissão | Vínculo mínimo usuário/chave impede ressurreição; sem conteúdo/fingerprint clínico desnecessário | Prazo e tratamento do vínculo identificável |
| Cache de resposta Django | Janela técnica V1 de 24h; limpeza de corpos expirados ao menos horária | Coordenação com exclusão antes do prazo e auditoria de limpeza |
| Hashes e IDs técnicos | Correlacionam/reconciliam; podem continuar vinculáveis | Necessidade, acesso, prazo e remoção |
| Auditoria | Evento mínimo sem conteúdo clínico | Autoria, acesso, retenção e investigação de incidente |
| Backup/restauração | Cópia privada e restauração consistente | Prazo, descarte e reaplicação de exclusões após restauração |
| Agregações/cache geográfico | Exclusão afeta agregações futuras | Invalidação/materializações e supressão |

**Não prometer eliminação global imediata nem anonimização de tombstones.** `204` do histórico não demonstra expurgo de cache/backups. Prazo do cache é mecanismo técnico, não decisão legal de retenção.

Não adotar “guardar até usuário excluir” como autorização genérica de retenção indefinida. Base aplicável/consentimento, finalidade, aviso, responsabilidades e prazos precisam de aprovação antes de uso com pessoas. Veja [P03](../decisoes/pendencias.md#p03-retencao-exclusao-e-base-aplicavel).

## Observabilidade e autoria

Registrar IDs técnicos, ação, identidade de pacote, duração, estado e código sanitizado. Ações administrativas precisam de ator verificado pelo gateway e vínculo auditável; request ID não prova autoria. O protocolo dessa autoria ainda precisa fechamento E6.

Não registrar senha, cookie, JWT, token interno, artefato, params/resultados clínicos completos, endereço ou localização exata. Traces/screenshots de QA autenticado também podem conter dados; usar fixtures sintéticas e armazenamento controlado.

## Uso de dados e liberação clínica

- Não exportar dados/triagens do MeDiS para treino, recalibração ou datasets.
- Resultado não constitui diagnóstico nem label/ground truth.
- `PUBLISHED` e validação em sandbox representam disponibilidade/compatibilidade técnica.
- Upload não comprova revisão; estado clínico é controlado, não aceito como declaração do autor.
- Sem workflow confiável, metadata não habilita faixas/mensagens clínicas: `riskBands=[]`, `band=null`, `message=""`.
- Finalidade, semântica do target/features, métricas por versão/hash, calibração/subgrupos, responsáveis e procedimento de retirada precisam avaliação clínica própria.
- Não transferir métricas de dissertação, pickle histórico ou outro candidato para versão atual.

Conclusão técnica E8 não autoriza piloto/uso com pessoas. Pendências [P04](../decisoes/pendencias.md#p04-revisao-clinica-e-liberacao) e [operação](../operacao/ambiente.md) permanecem portões independentes.
