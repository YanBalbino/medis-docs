# ADR-0003 — Documentação-alvo e build verificável

- **Status:** adotado nesta revisão documental solicitada pelo responsável.
- **Escopo:** `medis-docs`; não altera execução dos serviços ou aprova deploy.
- **Relação:** preserva [ADR-0001](adr-0001-estrutura-da-documentacao.md) e consolida recomendações da análise documental em [fontes](../referencia/fontes-e-escopo.md).

## Contexto

Páginas misturavam inventário antigo, arquitetura desejada e relatos de teste. Contratos competiam com fontes organizacionais externas ao site. `site/` versionado continha HTML anterior ao tema configurado; workflow executava apenas mensagens de exemplo.

## Decisão

- Documentar arquitetura-alvo com natureza/fonte, mantendo implementação/evidência e pendências separadas.
- Consolidar contratos e decisões em páginas acessíveis do próprio site, sem depender de checkouts irmãos para navegar.
- Manter Markdown, configuração, exemplos e verificadores como fontes versionadas.
- Tratar `site/` como saída descartável de build, ignorada pelo Git; remover cópia gerada antiga do conjunto versionado na próxima revisão/commit.
- Fixar versão direta de MkDocs em requirements; dependências transitivas não são lock completo nem prova de reprodução bit a bit.
- Executar build estrito, testes do verificador e validação de links/âncoras/recursos locais/JSON no CI.
- Produzir artefato de site para revisão, sem deploy automático ou alteração de branches de publicação.

## Consequências e limites

Leitores recebem contratos coerentes e lacunas explícitas; mantenedores precisam revisar documentação quando semântica muda. Arquivo HTML gerado não deve ser corrigido manualmente.

CI documental não testa aplicação, valida modelo, aprova clínica, certifica segurança nem consulta disponibilidade de links externos. Revisão humana continua necessária; publicação externa exige decisão/configuração separada.
