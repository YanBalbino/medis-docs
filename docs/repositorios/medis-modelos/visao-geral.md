# `medis-modelos` — visão geral

**Natureza:** responsabilidade-alvo com limites V1. **Base:** [fontes](../../referencia/fontes-e-escopo.md).

Serviço Django privado de catálogo/schema, gestão de pacotes e inferência. Stack de referência: Python/Django, scikit-learn, NumPy/Pandas e runtime Docker isolado. Versões executáveis pertencem à imagem e requirements controlados.

## Responsabilidades

- Autenticar serviço por token distinto de segredos de sessão.
- Manter registry persistente, versões imutáveis, hashes, relatórios e catálogo publicado.
- Validar metadata/params e associar classes/target pelo valor real.
- Delegar validação e inferência ao supervisor/sandbox; Django não carrega pickle.
- Normalizar saída técnica e cachear resposta para reconciliação com UUID interno.
- Oferecer API privada de publicação, desativação e rollback ao gateway autorizado.
- Distinguir compatibilidade/publicação técnica de revisão clínica.

Não recebe identidade/localização/JWT de paciente, não faz autorização de usuário final, não publica por flags JSON e não treina com dados MeDiS.

## Limites

Caminho executável V1 exige pickle scikit-learn compatível, features `QUESTION` obrigatórias, nomes/ordem/classes e `predict_proba`. ONNX/skops, entradas derivadas/opcionais e bibliotecas arbitrárias não estão entregues pela mera existência desses nomes no vocabulário.

Sem workflow clínico confiável, faixas/mensagens clínicas são bloqueadas. Registry/revisão pendente não são ambientes de bypass; testes internos usam entradas/contas sintéticas.

[Metadata](contrato-metadata.md), [ciclo](ciclo-de-vida.md), [runtime](runtime.md) e [estrutura](estrutura.md) substituem a antiga descrição de catálogo em memória por descoberta de diretórios.
