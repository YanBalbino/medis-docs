# Contexto do sistema

**Natureza:** alvo funcional. **Base:** [fontes e escopo](../referencia/fontes-e-escopo.md).

## Propósito

MeDiS é um sistema de apoio à pré-triagem em saúde, com questionários por regras e modelos de Aprendizagem de Máquina. Reúne conteúdo sobre doenças, resultados persistidos, histórico próprio, administração e visualização geográfica controlada.

Pré-triagem **não é diagnóstico**, confirmação de caso ou substituição de avaliação profissional. Encaminhamento, neste escopo, significa orientação apresentada ao usuário; não implica agenda, regulação de vagas, prontuário integrado ou atendimento garantido.

## Atores

- **Visitante:** consulta conteúdo público e acessa cadastro/login.
- **USER:** realiza triagem para si, consulta/exclui próprio histórico e gerencia campos permitidos de perfil.
- **ADMIN:** mantém conteúdo e configuração de triagem, associa modelos e gerencia seu ciclo técnico pelo gateway.
- **Responsáveis clínico e de privacidade:** aprovam finalidade, critérios e políticas necessárias ao uso com pessoas. São responsabilidades de governança, não novos papéis de API já definidos.
- **Serviços:** NestJS aplica regras/autorização; Django identifica o serviço chamador e executa apenas operações técnicas permitidas.

Ser ADMIN não concede acesso clínico irrestrito a outros usuários. Qualquer exceção exige política explícita.

## Escopo final

1. Sessão segura e distinção entre conteúdo público e ações autenticadas.
2. Uma configuração ativa por doença: `RULES` ou `MODEL` associado/publicado.
3. Submissão, recuperação de falhas, snapshots, histórico e exclusão próprios.
4. Perfil e credenciais separados das operações administrativas.
5. Administração de entidades e de versões imutáveis de modelos.
6. Mapas com localização válida/permitida, precisão e proteção de pequenos grupos.
7. Operação verificável, backup/restauração e observabilidade sem payload sensível.

## Limites

- Dados e resultados do MeDiS não alimentam treino, recalibração ou criação de datasets.
- Testes sintéticos e publicação técnica não comprovam validade clínica nem epidemiológica.
- Regressão, modelos lentos assíncronos, dependências arbitrárias, escala horizontal e novos formatos executáveis não são entregas implícitas da V1.
- Retenção, consentimento/base aplicável, critérios clínicos e alvo de deploy precisam de decisões e evidências próprias.

Veja [privacidade](../seguranca/privacidade.md) e [pendências](../decisoes/pendencias.md). Encerramento técnico e liberação para uso com pessoas são marcos diferentes.
