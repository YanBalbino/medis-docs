# MeDiS — documentação central

Arquitetura-alvo, regras de negócio, contratos e decisões dos três serviços. Requisito futuro não significa funcionalidade entregue; publicação técnica não equivale a aprovação clínica.

## Instalar e visualizar

Python 3.12 é o baseline do CI. Na raiz de `medis-docs`:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/mkdocs serve --dev-addr 127.0.0.1:8001
```

Abrir `http://127.0.0.1:8001`. Porta 8001 evita conflito com Django local em 8000. Nenhum serviço/banco MeDiS é necessário para gerar o site.

## Verificar

```bash
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/mkdocs build --strict
.venv/bin/python scripts/check_docs.py --site-dir site
```

Build estrito falha em páginas fora da navegação, links/âncoras Markdown inválidos e referências ausentes. Verificador adicional checa JSON completo em blocos/arquivos, links/âncoras e recursos referenciados pelo HTML gerado, sem rede. Testes incluem casos negativos para demonstrar detecção de erros.

CI executa os mesmos checks e disponibiliza `medis-docs-site` como artefato. Não faz deploy, não altera branches e não executa testes/migrations/inferência dos serviços.

## Fontes e saída

- `docs/`: conteúdo e exemplo sintético de metadata.
- `mkdocs.yml`: navegação e validação.
- `scripts/`, `tests/`: verificação documental.
- `requirements.txt`: versão direta de MkDocs; não é lock completo de dependências transitivas.
- `site/`: saída local descartável/ignorada; não editar nem versionar. A cópia HTML antiga rastreada é removida nesta revisão; fonte versionada é Markdown/configuração.

Para revisar HTML, sempre reconstruir a partir das fontes. Publicação externa exige decisão separada; artefato de CI não autoriza release ou uso com pessoas.

## Manutenção

Começar por `docs/index.md`, `docs/referencia/fontes-e-escopo.md`, `docs/referencia/convencoes.md` e `docs/decisoes/pendencias.md`. Manter requisitos, implementação, evidências e decisões pendentes distintos. Não criar links indispensáveis para arquivos fora do repositório nem copiar contratos concorrentes.

Validações locais não verificam disponibilidade de links externos, compatibilidade executável de modelos, validade clínica ou conformidade legal. Exemplo `docs/exemplos/metadata-tecnico-v1.json` é draft sem artefato; não contém aprovação/métricas inventadas. `CITATION.cff` omite identificadores/release não confirmados; citar o commit consultado até haver release verificável.
