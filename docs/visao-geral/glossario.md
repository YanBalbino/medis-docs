# Glossário

**Natureza:** vocabulário compartilhado. Contratos: [HTTP](../referencia/contratos.md) e [metadata](../repositorios/medis-modelos/contrato-metadata.md).

| Termo | Significado |
|---|---|
| Doença | Entidade que reúne conteúdo, perguntas, pontuações, faixas e associações de modelos |
| Sintoma | Manifestação associada a doença; não é, por si, diagnóstico |
| Critério de agravamento | Informação de domínio usada na orientação de maior gravidade |
| RULES | Triagem cujo escore e resultado são calculados no backend a partir de regras configuradas |
| MODEL | Triagem com schema autorizado e inferência em serviço privado/runtime isolado |
| Triagem ativa | Única configuração selecionada pelo ADMIN para uma doença: RULES ou família MODEL |
| Família | Modelo lógico identificado por slug |
| Versão | Pacote imutável da família, com identidade rastreável |
| Hash | SHA-256 de conteúdo; integridade não implica segurança ou qualidade clínica |
| Schema | Descrição versionada de entradas e saída; não é autorização para publicar |
| Feature | Entrada técnica, com tipo, ordem e codificação que devem corresponder ao treinamento |
| Target | Classe de interesse identificada pelo valor real, não por posição no vetor |
| Classe prevista | Classe resultante do modelo, distinta de interpretação clínica |
| Probabilidade | Valor HTTP entre 0 e 1; percentual é somente formatação da UI |
| Snapshot | Conteúdo persistido suficiente para interpretar resultado sem configuração atual |
| Intenção | Envio explícito do usuário, com chave e payload congelados para reconciliação |
| Idempotency-Key | UUID externo, escopado ao usuário e ao contrato de submissão |
| Request ID | Correlação técnica; não é identidade do paciente nem chave do cache de inferência |
| UUID interno de inferência | Identidade persistida pelo backend e reutilizada na reconciliação Django |
| Replay | Devolução do resultado confirmado de uma intenção, sem nova triagem |
| Lease e fencing | Prazo e controle de tentativa vigente; evitam persistência por tentativa obsoleta, sem prometer execução física única |
| Tombstone | Vínculo mínimo que impede ressurreição de submissão excluída; não equivale a anonimização |
| Registry | Registro persistente de pacotes, estados, hashes e evidência técnica |
| Publicação técnica | Estado `PUBLISHED`, disponível para inferência controlada; não é aprovação clínica |
| Revisão clínica | Processo independente, com evidências por versão/hash antes do uso com pessoas |
| Liveness | Processo está vivo |
| Readiness | Dependências/estado permitem atender capacidade declarada |
| Unidade ativa | Situação cadastral; não significa unidade aberta ou vaga disponível |

`positive_class_index`, `field_type` e `schema_version` são termos de compatibilidade histórica, não campos canônicos de novos pacotes V1. Veja [compatibilidade](../repositorios/medis-modelos/contrato-metadata.md#compatibilidade-legada).
