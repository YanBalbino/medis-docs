# Arquitetura geral

**Natureza:** arquitetura-alvo. **Decisão:** [ADR-0002](../decisoes/adr-0002-integracao-modelos.md). **Origem:** [fontes](../referencia/fontes-e-escopo.md).

## Topologia e confiança

```text
Navegador / medis-front
        │ HTTPS; cookie de sessão HttpOnly
        ▼
medis-back ───────────────────────► PostgreSQL
        │                           usuários, domínio, submissões,
        │ rede privada;             triagens, snapshots e histórico
        │ token de serviço
        ▼
medis-modelos ────────────────────► registry persistente + storage privado
        │                           versões, relatórios, cache de respostas
        │ socket Unix privado
        ▼
supervisor ──────────────────────► sandbox por operação
                                    pacote somente leitura; sem rede/segredos
```

O desenho é lógico: Next.js entrega a aplicação, e o navegador chama o backend. Não exige que todo HTTP passe por um servidor Next.js intermediário.

Somente NestJS fornece APIs de negócio ao navegador. Django não oferece CORS de navegador, não recebe cookie/JWT do usuário e não decide autorização USER/ADMIN. Segredos de sessão e de serviço são distintos.

## Responsabilidades

### Frontend

- Renderizar conteúdo público e áreas autenticadas/ADMIN.
- Consultar sessão pelo backend e enviar cookie com credenciais.
- Renderizar formulário a partir do schema autorizado, preservando `0` e `false`.
- Enviar intenção com chave de idempotência e exibir somente resultado persistido.
- Representar carregamento, erro, ausência de dados e resultado incerto sem sucesso falso.
- Isolar cache/estado entre identidades; descartar respostas tardias após troca de sessão/escopo.

Validação de UX e guarda de rota não substituem autorização ou validação no servidor. JWT não é persistido em `localStorage` nem lido pelo JavaScript da aplicação.

### Backend

- Autenticar, aplicar RBAC/ownership e obter dono exclusivamente da sessão.
- Validar doença, associação, configuração ativa, entradas e resposta interna.
- Executar RULES e persistir triagem/respostas/snapshot atomicamente.
- Reservar intenção MODEL, chamar serviço privado e persistir resultado/snapshots antes de responder sucesso.
- Consultar resultados confirmados sem nova inferência, administrar associações e fornecer gateway ADMIN de artefatos.
- Agregar geodados permitidos e aplicar privacidade, auditoria e projeções mínimas.

Geocodificação externa, quando autorizada, pertence ao backend. Endereço/localização não integra chamada ao modelo. Falha de geocodificação não autoriza inventar coordenadas.

### Serviço de modelos e runtime

Django mantém catálogo publicado, schema, registry, staging e cache técnico. Worker de publicação processa validações assíncronas. Supervisor separado resolve pacote imutável e inicia sandbox para validação ou inferência.

Django **não carrega pickle**, inclusive após validar um upload. Dependências pertencem à imagem controlada; cliente/upload não escolhe comando, caminho, imagem ou instalação de pacotes.

Saída da sandbox é não confiável: deve ter schema, identidade, digest, classes e probabilidades conferidos. Isolamento limita impacto de execução; não comprova qualidade do modelo.

## Propriedade dos dados

| Local | Dados/responsabilidade |
|---|---|
| PostgreSQL do backend | Usuários, doenças, regras, associações, configuração ativa, intenções, triagens, snapshots e auditoria mínima |
| Banco do serviço de modelos | Publicações, estados, relatórios, eventos técnicos e cache de resposta para reconciliação |
| Storage privado | Artefato e metadata imutáveis, fora de diretório servido publicamente |
| Navegador | Estado transitório, cache isolado e marcador mínimo de recuperação; não credencial legível nem payload clínico persistido para retry |

Checkout Django usa SQLite; isso não define o motor definitivo de produção e não implica compartilhamento direto do PostgreSQL clínico. Durabilidade e backup coordenado são requisitos; escolha operacional consta em [pendências](../decisoes/pendencias.md).

## Invariantes do produto

1. Cada doença tem exatamente uma configuração ativa: `RULES` ou família `MODEL` associada e publicada.
2. Indisponibilidade técnica não muda modo, associações ou versão por conta própria.
3. Mesma intenção/chave e payload não criam triagem duplicada; tentativas de execução sob falha não equivalem a garantia universal de execução física única.
4. Resultado exibido é o persistido. Não há predição direta paralela para feedback.
5. Histórico usa snapshot, inclusive após edição de regras, troca de versão ou desativação.
6. Versões usadas não são sobrescritas/apagadas para atualizar modelo.
7. `PUBLISHED` é disponibilidade técnica, não aprovação clínica.
8. PII identificadora, localização e identidade de usuário não são repassadas ao Django; features mínimas continuam sendo dados sensíveis no contexto de saúde.
9. Dados do MeDiS não são usados para treinamento/recalibração.

## Falhas e garantias

- Timeout interno retorna falha técnica sanitizada; backend não repete inferência automaticamente.
- Perda da resposta pode ocorrer depois do commit. Consulta/reconciliação preserva chave e não assume que erro significou ausência de triagem.
- Consulta de submissão/histórico independe de schema ativo e não executa modelo.
- Exclusão remove conteúdo clínico do histórico; cache, tombstones, auditoria e backups têm políticas próprias ainda a fechar. Não prometer anonimização ou eliminação global imediata.
- Snapshot preserva interpretação histórica; reprodução bit a bit exige também artefato, runtime, dependências e determinismo verificáveis.

## Leituras complementares

- [Componentes](componentes.md) e [fluxos](fluxos-principais.md).
- [Triagens](../regras-negocio/triagens.md), [recuperação](../referencia/submissoes.md) e [contratos HTTP](../referencia/contratos.md).
- [Ciclo de modelos](../repositorios/medis-modelos/ciclo-de-vida.md) e [runtime](../repositorios/medis-modelos/runtime.md).
- [Geodados](../regras-negocio/geodados.md), [privacidade](../seguranca/privacidade.md) e [operação](../operacao/ambiente.md).
