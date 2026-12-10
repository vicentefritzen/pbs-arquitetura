# CLAUDE.md

Repositório de **documentação de arquitetura e planejamento**, não de código. Unidade UFO da Paradigma, mercado de energia. Foco atual: proposta de planejamento 2027 (novos desenvolvimentos, reescritas, estudos de arquitetura).

## Idioma

- Português do Brasil, com acentuação correta. Termos técnicos e nomes de produto no original.

## Convenções

- Arquivos e pastas em kebab-case, sem acento: `reunioes/2026-12-09-planejamento-produtos-2027.md`.
- Datas absolutas (`AAAA-MM-DD`), nunca relativas ("semana que vem").
- Partir sempre de `templates/`.
- Índices (`produtos/README.md`, `estudos/README.md`, `decisoes/README.md`) atualizados a cada item novo.

## Ao receber material novo (ata, transcrição, anotação solta)

1. Registrar a fonte em `reunioes/` (ou citar de onde veio).
2. Distribuir o conteúdo: fatos de produto → `produtos/<slug>/`; iniciativas → `planejamento-2027/README.md`; dúvidas de arquitetura → `estudos/`.
3. Toda iniciativa e todo número citam a origem (`[fonte: reunioes/2026-12-09-...]`).
4. **Não inventar.** O que não foi dito fica marcado `A CONFIRMAR` e entra na lista de questões em aberto.
5. Separar fato (dito/decidido) de proposta (sugestão de arquitetura).

## Classificação de iniciativas

- **Novo** — produto ou módulo que não existe.
- **Reescrita** — substitui implementação existente (ex.: legado WebForms → .NET/React).
- **Evolução** — melhoria incremental sobre a base atual.
- **Estudo** — precisa de análise antes de virar compromisso.
