# PBS Arquitetura — Unidade UFO

Repositório de arquitetura e desenvolvimento de soluções da unidade **UFO** da Paradigma, voltada ao **mercado de energia**.

## Objetivo

- Consolidar o conhecimento sobre os produtos da unidade: estado atual, stack, dores, dívida técnica.
- Evoluir a **proposta de planejamento 2027**: novos desenvolvimentos, reescritas e estudos de arquitetura.
- Registrar decisões de arquitetura (ADR) com contexto e rastreabilidade.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `contexto/` | Unidade UFO, mercado de energia, clientes, glossário |
| `produtos/` | Uma pasta por produto: estado atual, arquitetura, dores, roadmap |
| `reunioes/` | Atas e notas de reunião (`AAAA-MM-DD-tema.md`) |
| `planejamento-2027/` | Proposta consolidada: iniciativas, priorização, cronograma, riscos |
| `estudos/` | Estudos de arquitetura (alternativas, trade-offs, recomendação) |
| `decisoes/` | ADRs — decisões tomadas (`ADR-NNNN-titulo.md`) |
| `templates/` | Modelos para produto, reunião, estudo e ADR |
| `apresentacoes/` | Decks no template Paradigma (`template-paradigma.pptx`), um diretório por data com o `.pptx` e o script que o gera |

## Como alimentar

1. **Reunião** → copiar `templates/reuniao.md` para `reunioes/AAAA-MM-DD-tema.md`.
2. **Produto** → copiar `templates/produto.md` para `produtos/<slug>/README.md` e registrar no índice `produtos/README.md`.
3. **Estudo de arquitetura** → `templates/estudo.md` em `estudos/<slug>.md`.
4. **Decisão** → `templates/adr.md` em `decisoes/ADR-NNNN-titulo.md`.
5. Toda iniciativa em `planejamento-2027/` aponta para a origem (ata, produto ou estudo).
