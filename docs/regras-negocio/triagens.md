# Regras de triagem e histórico

**Natureza:** requisitos-alvo. **Contratos:** [HTTP](../referencia/contratos.md), [submissões](../referencia/submissoes.md). **Origem:** planos central/back/front e contrato V1, identificados em [fontes](../referencia/fontes-e-escopo.md).

## Configuração ativa

- Cada doença tem exatamente uma configuração: `RULES` ou `MODEL` com família selecionada.
- Uma doença pode associar várias famílias; associação não implica ativação.
- `MODEL` exige associação válida e versão publicada. ADMIN confirma disponibilidade antes de mudar modo.
- Doença sem modelo válido deve ser configurada em RULES; indisponibilidade de um modelo já selecionado **não muda modo automaticamente**.
- RULES é alternativa administrativa explícita, não fallback de falha.
- Usuário comum consulta somente schema/triagem ativos. Catálogo completo e associações inativas são administrativos.
- Remoção de associação ativa, desativação ou exclusão de entidade não podem invalidar configuração/histórico silenciosamente.

## RULES

Entradas são respostas booleanas a perguntas vinculadas à doença. Backend valida estrutura, vínculo e unicidade das respostas. No contrato de implementação de referência: lista não vazia, até 100 respostas e nenhuma pergunta duplicada.

Escore é a soma da pontuação das respostas verdadeiras. Resultado usa faixa configurada na doença. Ausência de resultado válido é falha de configuração, não licença para inventar orientação. Faixas e limites devem ser coerentes com a pontuação possível.

Persistir em transação única:

- triagem e dono da sessão;
- respostas;
- snapshot de perguntas/pesos/resultado necessário à interpretação;
- vínculo da submissão idempotente.

Mudanças de regras não alteram resultados confirmados. Para intenção ainda não persistida, chave não congela automaticamente questionário/versão. Política adicional de versionamento e tratamento administrativo de lacunas/sobreposições precisa de decisão explícita, listada em [pendências](../decisoes/pendencias.md).

## MODEL

- Entradas vêm do schema autorizado; label é apresentação, `name` e `options[].value` são codificação técnica.
- Preprocessing executável pertence ao artefato/runtime, não a transformações livres duplicadas na UI.
- Backend valida contexto de negócio; Django/runtime valida interface e saída.
- Identidade persistida inclui família, versão e hash; snapshot inclui params, schema, predição e interpretação exibida.
- Probabilidades HTTP usam `0..1`. Classe prevista e target são conceitos distintos; target pode ter valor `0`.
- Resultado técnico não recebe faixa/mensagem clínica sem processo confiável de revisão. Testes internos usam `riskBands=[]`, `band=null`, `message=""`.

## Intenção e persistência

Mesmo usuário/chave e payload compatível devem produzir a mesma triagem confirmada. Payload divergente conflita. Falha de transporte não autoriza chave nova automática.

A garantia é de unicidade do registro/resultado confirmado, não de execução física exatamente uma vez em toda falha. Lease/fencing podem admitir tentativas cercadas. Detalhes em [recuperação](../referencia/submissoes.md).

## Histórico

- Lista/detalhe são próprios e autenticados; ADMIN não ganha acesso global por ser ADMIN.
- Lista unificada é paginada e usa discriminador `RULES | MODEL`.
- Snapshot não consulta perguntas ou metadata atuais para reinterpretar passado.
- Registro antigo sem snapshot deve declarar `UNAVAILABLE`; não criar evidência histórica faltante.
- Desativação de modelo não apaga nem impede leitura de resultado anterior.
- Interpretar snapshot não equivale a poder reproduzir execução bit a bit.

## Exclusão

Proprietário pode excluir própria triagem. Conteúdo clínico, respostas e localização são removidos do histórico; a contribuição deixa agregações futuras. Tombstone impede ressurreição por replay e não deve conservar payload/fingerprint clínico desnecessário.

Auditoria e vínculo mínimo têm finalidade e retenção próprias. Cache interno e backups precisam de política coordenada; veja [privacidade](../seguranca/privacidade.md).
