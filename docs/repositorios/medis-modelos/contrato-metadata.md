# Contrato de metadata V1

**Natureza:** referência canônica de pacote/schema nesta documentação. **Base:** contrato V1 §7, validador estático e política do runtime, identificados em [fontes](../../referencia/fontes-e-escopo.md).

Metadata relaciona interface, codificação de treino, classes e identidade do modelo. JSON estruturalmente válido não prova compatibilidade do artefato, semântica clínica, publicação ou aprovação.

## Pacote e identidade

Pacote de upload contém `artifact` e `metadata.json`, com slug/versão informados no multipart. Metadata é obrigatória. Código Python adicional, instalação livre de dependências e comandos de upload não integram a V1.

- `schemaVersion="1.0"` identifica o formato.
- `model.slug` identifica família, com `^[a-z0-9]+(?:_[a-z0-9]+)*$`.
- `model.version` identifica versão imutável, por exemplo `0.1.0-doc.1`; mesma versão não sobrescreve conteúdo diferente.
- Servidor calcula SHA-256 de artefato e metadata normalizada; identidade e relatório são conferidos no registry.
- `publicationStatus`, `runtimeValidated` e `review.status` recebidos não autorizam publicação/aprovação. Staging normaliza flags e revisão para pendente.

O catálogo vem do registry, não da descoberta de diretórios ou edição manual do JSON. Binário não fica no Git nem em diretório público. Veja [ciclo de vida](ciclo-de-vida.md).

## Exemplo técnico completo

Baixe [metadata-tecnico-v1.json](../../exemplos/metadata-tecnico-v1.json). É um **draft sintético sem artefato associado**, não um modelo pronto para publicação ou uso clínico. Não contém métricas fictícias nem aprovação forjada. `artifactHash` zerado é marcador ilustrativo exigido pelo formato do validador, não identidade verificada. Deve passar validação estrutural em modo draft com pendências explícitas; não deve ser aprovado no modo publication.

### Campos principais

| Seção/campo | Regra |
|---|---|
| `schemaVersion` | Versão de contrato suportada; desconhecida é rejeitada |
| `publicationStatus`, `runtimeValidated` | Flags de compatibilidade; estado confiável vem do registry/relatório |
| `artifactHash` | SHA-256 no formato exigido pela CLI; sem artefato, verificação continua pendente; staging calcula/confere identidade real |
| `model` | Slug, versão, nome, descrição, algoritmo, biblioteca/versão, formato, tarefa, finalidade e limitações |
| `training` | Origem/proveniência, data, definição do target e métricas aplicáveis; pendência deve continuar explícita |
| `preprocessing` | Transformações executáveis empacotadas; texto descritivo não substitui pipeline |
| `features` | Entradas tipadas, ordenadas e semanticamente codificadas |
| `output` | Classes por valor, target e política de interpretação |
| `validationCases` | Casos sintéticos executáveis; nome/params e expectativas quando disponíveis |
| `review` | Declaração submetida, nunca evidência suficiente de aprovação |

O contrato pretende descrições, proveniência e evidências completas para uso com pessoas. Testes técnicos internos podem manter pendências clínicas permitidas pelo worker; não preencher métricas/semântica inventadas para satisfazer validação.

## Features

```json
{
  "name": "indicador",
  "label": "Indicador sintético",
  "description": "Valor binário criado somente para demonstrar o contrato.",
  "dataType": "integer",
  "fieldType": "radio",
  "sourceType": "QUESTION",
  "required": true,
  "order": 1,
  "options": [
    { "label": "Ausente", "value": 0 },
    { "label": "Presente", "value": 1 }
  ]
}
```

| Campo | Significado |
|---|---|
| `name` | Chave técnica enviada em params, não label |
| `label`, `description` | Pergunta/apresentação e contexto semântico |
| `dataType` | `integer`, `number`, `boolean` ou `string` |
| `fieldType` | `number`, `select`, `radio` ou `checkbox` |
| `sourceType` | Origem da feature; caminho V1 executável suporta `QUESTION` |
| `required` | Caminho técnico atual exige `true`; ausentes precisam de suporte executável explícito |
| `order` | Sequência contígua a partir de 1, sem repetição, coerente com artefato |
| `unit` | Unidade quando aplicável; não inferir unidade por nome |
| `options` | Lista `label/value`, com valores únicos do tipo declarado |
| `validation` | `minimum`, `maximum`, `step` quando aplicáveis; limites coerentes com opções e estimador |

`0` e `false` são respostas válidas, não ausência. Booleano não deve ser confundido com inteiro. Checkbox não implica array/múltipla seleção: params V1 são escalares; só usar controle/codificação que consumidor e modelo suportem.

Nomes devem ser únicos e compatíveis com DTO de params. Para número, impedir não finitos; para string/opções, limitar tamanho e conjunto admitido. Validação frontend é UX; backend/Django/runtime revalidam.

## Preprocessing e capacidade suportada

Ordem, imputação, normalização, encoding e transformações devem existir no pipeline/artefato ou em componente executável versionado aceito. Não replicar fórmulas arbitrárias no frontend nem executar texto da metadata.

| Vocabulário/possibilidade | Capacidade V1 de referência |
|---|---|
| Classificação binária/multiclasse | Suportada conforme classes e `predict_proba` |
| Regressão | Fora do escopo |
| `pickle` | Executado somente em sandbox |
| ONNX/skops | Nomes conhecidos pelo validador, sem execução entregue/obrigatória |
| `DERIVED`, entradas opcionais | Exigem implementação coordenada; não suportadas no caminho atual |
| Bibliotecas/dependências arbitrárias | Não instaladas a partir do upload |

Runner de referência exige scikit-learn compatível com imagem, `predict_proba`, `n_features_in_` e `feature_names_in_` coerentes. A imagem atual declara scikit-learn `1.5.2`; isso é baseline do runtime, não promessa de suporte universal a versões.

## Classes, target e probabilidades

```json
{
  "classes": [
    { "value": 0, "code": "CLASSE_A", "label": "Classe A" },
    { "value": 1, "code": "CLASSE_B", "label": "Classe B" }
  ],
  "targetClass": { "value": 0 },
  "riskBands": []
}
```

- `BINARY_CLASSIFICATION` exige duas classes; `MULTICLASS_CLASSIFICATION`, ao menos duas.
- Valores/códigos são únicos e devem corresponder a `model.classes_` pelo valor/tipo real.
- Target é identificado por valor, inclusive `0`; nunca pressupor “positivo = coluna 1”.
- Runtime associa cada probabilidade à classe real e deriva classe prevista do vetor; cliente não reinterpreta índice.
- Resposta usa probabilidades finitas `0..1`, vetor coerente e soma válida. Percentual é formatação, não contrato HTTP.

Novo pacote não aceita `positive_class_index`, `output.thresholds` ou `output.messages`. Enquanto não houver workflow clínico confiável, não ativar `riskBands` não vazios, mesmo com `review.status=APPROVED` declarado no upload. Resultado técnico usa `band=null`, `message=""`; disclaimer não é orientação clínica aprovada.

## Validação em camadas

1. **Estrutural/estática:** JSON/schema, slug/versão, nomes/ordem/tipos, opções, classes/target e hash quando houver artefato. Não carrega pickle.
2. **Staging:** bytes privados imutáveis e hashes calculados pelo servidor; estado/revisão normalizados.
3. **Executável:** sandbox confere biblioteca, features/classes, preprocessing, casos e probabilidades; relatório vincula artefato, metadata e digest da imagem.
4. **Publicação técnica:** registry exige relatório e integridade; troca versão ativa atomicamente.
5. **Qualificação clínica:** processo humano independente por versão/hash; não é resultado do validador.

Modo `draft` pode retornar `valid=true` com `pending`; modo estático `publication` exige campos/revisão e pode rejeitar pacote tecnicamente testável. Nenhum deles publica ou comprova aprovação. Worker usa política técnica explícita de pendências permitidas, não um `APPROVED` fictício.

CLI estática, no checkout `medis-modelos` com ambiente Python preparado:

```bash
venv/bin/python scripts/validate_metadata.py \
  ../medis-docs/docs/exemplos/metadata-tecnico-v1.json \
  --slug modelo_exemplo --mode draft
```

Caminho acima pressupõe checkouts irmãos. Para uso independente do site, baixe o JSON e substitua pelo caminho local. Sem artefato não há validação de hash/carga nem inferência. Guia de execução isolada: [runtime](runtime.md).

## Compatibilidade legada

`schema_version`, `field_type`, `type` de feature, `nome/descricao`, `params` como descrição de perguntas e saída percentual pertencem a formatos antigos. Não misturar nomes em novos pacotes.

Adaptador legado, quando necessário e explicitamente suportado, deve normalizar para V1 e verificar classes por valor. Não aceitar índice ou heurística como evidência clínica. Mudanças incompatíveis exigem revisão coordenada e schemaVersion reconhecida.

## Checklist do autor

- [ ] Identidade/versão e biblioteca correspondem ao artefato, sem sobrescrita.
- [ ] Perguntas, codificações, unidade, ordem e target têm fonte semântica rastreável.
- [ ] Pipeline executável, classes/features e casos sintéticos são coerentes.
- [ ] Não há PII real nos casos de validação nem métricas inventadas.
- [ ] Pacote executa somente na sandbox controlada e gera relatório ligado aos hashes/digest.
- [ ] Publicação técnica e revisão clínica permanecem separadas.
- [ ] Antes do uso com pessoas, finalidade/métricas/calibração/subgrupos e mensagens têm evidência/autorização própria.
