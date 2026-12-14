# Geodados, mapas e unidades

**Natureza:** requisitos finais E5, com contrato de privacidade ainda pendente. **Base:** planos central/back/front em [fontes](../referencia/fontes-e-escopo.md).

## Significado dos dados

Mapa representa **triagens registradas**, não casos confirmados, incidência validada, previsão de surto ou pessoas distintas sem uma regra específica de deduplicação. Intensidade relativa não equivale a risco individual nem prevalência.

Toda visualização deve informar período, filtros, unidade da contagem, normalização e cobertura. Não misturar contagem de triagens com pessoas, diagnósticos ou notificações oficiais.

## Localização

- Usar somente localização válida e permitida pela finalidade/política aplicável.
- Coordenadas precisam de par completo, faixa válida, origem e precisão quando disponíveis.
- `GPS` e `MANUAL` descrevem origem do payload MODEL; não são prova automática de precisão ou consentimento.
- Geocodificação de endereço depende de autorização e avaliação da exposição ao provedor externo.
- Falha ou ausência de localização deixa registro sem contribuição espacial; não inventar coordenadas de cidade/capital para preencher mapa.
- Aproximação municipal só pode ser adotada após decisão explícita, com rótulo e granularidade compatíveis; não simular posição individual.
- Nenhuma localização/endereço é enviada ao serviço de modelos.

## Agregação e acesso

Backend deve incluir RULES e MODEL onde houver localização adequada, com janela temporal, filtros e regra de cobertura comuns. Antes de expor agregado, aplicar supressão de pequenos grupos e controles contra identificação por filtros/diferenças entre consultas.

Não há limiar numérico, grade, precisão máxima ou política final de papéis aprovados nesta documentação. Esses valores não podem ser inventados pelo cliente. Enquanto não fechados, a API/UI não deve alegar anonimização ou prontidão para uso com pessoas.

Contratos existentes `/dashboard/geodata` e heatmaps são referências de integração; sua existência não demonstra atendimento a todos esses controles. Payload geo final deve ser consolidado entre backend e frontend em E5.

## Unidades de saúde

- Distinguir situação cadastral ativa/inativa de horário de atendimento.
- Não exibir “Aberto” ou disponibilidade de atendimento/vaga sem fonte e regra verificáveis.
- Decidir exibição de unidades inativas conforme contexto de administração versus orientação.
- Coordenadas/unidade cadastrada não implicam encaminhamento agendado ou atendimento garantido.

## Estados da interface e exclusão

Erro de camada não é lista vazia. Mostrar carregamento, ausência de registros e falha com mensagens distintas. Não renderizar pontos fictícios para ocultar erro.

Triagem excluída deixa de contribuir em agregações futuras; cache/materializações, se adotados, devem respeitar política de invalidação/retenção. Logs não devem repetir endereço, localização exata ou payload clínico.

## Aceite e decisões

Testar dados sintéticos RULES/MODEL, ausência de coordenadas, exclusão, origem/precisão, supressão, autorização e erro/vazio. Métricas de privacidade e interpretação epidemiológica exigem avaliação própria.

Veja [P02 — geodados](../decisoes/pendencias.md#p02-geodados-e-supressao) e [privacidade](../seguranca/privacidade.md).
