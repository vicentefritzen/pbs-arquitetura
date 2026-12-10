# Visão macro da arquitetura — UFO 2027

> Status: rascunho para discussão · Data: 2026-12-09 · Fontes: proposta do Vicente; [ata da reunião de 2026-12-09](../reunioes/2026-12-09-planejamento-produtos-2027.md) (transcrição + e-mail de W. Machado)
> Apresentação web (versão anterior à reunião): https://claude.ai/artifact/XrwQpmCDhRuzkmf77usTY7
> PowerPoint (template Paradigma): [`apresentacoes/2026-12-09-visao-macro/UFO-2027-Arquitetura-de-Solucoes.pptx`](../apresentacoes/2026-12-09-visao-macro/UFO-2027-Arquitetura-de-Solucoes.pptx), gerado por `gerar_deck.py`

## Pilares

| Pilar | Papel | Produtos / dados | Stack (atual ou recomendada) |
|---|---|---|---|
| Aplicações | Sistemas de negócio | Novo ETRM, BEN Retail, BEN4U, FlowCollector | .NET · React · Azure SQL · Service Bus |
| DataLake | Plataforma de dados (DataHub) | Empresas, tarifas, PLD, UCs, medição | .NET 10 · Container Apps · Parquet · DocumentDB (já existe: `~/dev/pbs-datahub`) |
| IA | Avatar Studio | Base de conhecimento, agentes, MCP, workflows | LangGraph · Azure OpenAI · pgvector (`~/dev/avatar-studio`) |
| Analytics | iDEA, nova geração | Indicadores e cruzamentos de mercado | Parquet · Fabric ou Synapse · Power BI |

Base comum: Azure, Entra ID, multi-tenant, observabilidade, CI/CD, molde Paradigma AI Studio (`~/dev/paradigma-ai-studio`).

## Proposta × análise técnica

Fato = proposto pelo Vicente. Proposta = recomendação desta análise, a validar.

| Tema | Proposta original | Recomendação | Referência |
|---|---|---|---|
| Nome da plataforma de dados | "Foundation", trocar | Manter **DataHub**, nome já usado no código | `pbs-datahub/README.md` |
| Camadas | inbound > raw > curated | **Landing = Bronze, Raw = Silver, Curated = Gold** (definido em 2026-12-09). O `gold/` em Parquet do código é a publicação do Curated, não uma 4ª camada | `pbs-datahub/docs/arquitetura/visao-geral.md` |
| Catálogo | `contract.yaml` próprio | Open Data Contract Standard (ODCS v3); catálogo gerado dos contratos | bitol-io/open-data-contract-standard |
| Versão por manifesto | pasta por carga + ponteiro | Ideia válida (mesmo princípio de Delta/Iceberg). Versionar por partição, retenção explícita, formato aberto | Delta Lake RESTORE / time travel |
| Base transacional da última versão | dúvida | Não é problema: camada de serviço (Curated no DocumentDB) | — |
| Extração grande | arquivo temporário + link | Async Request-Reply (202) + Valet Key (SAS) + lifecycle | Azure Architecture Center |
| Dado comum × dado da aplicação | correlationId com o DataHub | Além do id, cópia local dos campos usados + evento de entidade alterada | MDM (registro/consolidação) |
| Notificação | webhook ou pub-sub | Os dois: SignalR/Web PubSub para a tela, webhook para sistema externo | — |
| Réplica de leitura | réplica SQL via log ou Synapse | Réplica gerenciada do Azure SQL (`ApplicationIntent=ReadOnly`); RCSI e índices antes; Synapse não serve à tela | Microsoft Learn: read scale-out |
| Modelos A/B/C | por faixa de UCs | Deployment Stamps + interfaces + App Configuration; X e Y por teste de carga | Azure Architecture Center |
| Analytics | Synapse | PoC Fabric × Synapse Serverless sobre o mesmo Parquet; evitar pool dedicado | Microsoft Learn: migração Synapse → Fabric DW |
| Ambiente local | containers + Database Project | .NET Aspire (ou compose + make), Service Bus Emulator, Azurite, DuckDB, DACPAC + seeds | Microsoft Learn |
| ETRM derivado do BEN Retail | copiar e seguir | Mesmo molde + pacotes compartilhados; não copiar código | — |
| Migração do legado | migrador por funcionalidade, batelada única | Migrador por funcionalidade, ensaio contínuo, virada por onda de clientes | Strangler Fig, Anti-Corruption Layer |

## Decisões a tomar

1. Plataforma de dados: DataHub e escopo inicial de entidades.
2. Motor de Analytics: PoC com caso real do iDEA.
3. Leitura em escala: réplica gerenciada do Azure SQL por configuração.
4. Faixas A/B/C: calibrar X e Y.
5. Migração do ETRM: ondas por tenant.
6. Base comum: pacotes `Paradigma.Platform.*` antes do novo ETRM.
7. Mensageria: Service Bus Standard ou superior (tópicos).

## A confirmar

- [ ] Limites X e Y (UCs) dos modelos A, B e C.
- [ ] Cronograma regulatório da abertura da BT (nov/2027 e nov/2028): confirmar no DOU/ANEEL.
- [ ] Escopo funcional do novo iDEA, com o responsável pelo produto.
- [ ] Exemplos de campos dos slides de dados (Empresa, Cliente, Contraparte) são ilustrativos.

## Incorporado após a reunião de 2026-12-09

- Foco 2027: BEN Retail, novo ETRM (fork em Y do v0) e plataforma de dados DataHub. BEN4U, FlowCollector, Log Audit e Loader se ajustam à mesma arquitetura.
- Subdivisões da área: Aplicações, DataLake (DataHub), IA (Avatar Studio, só representada) e Analytics.
- Base de leitura como ponto crítico: réplica SQL × base indexada por fila × Synapse/Parquet; recomendação de combinar por modalidade, decidida por PoC.
- Cinco modalidades de implantação (e-mail): multi-tenant, dedicado sem réplica, com réplica, várias réplicas com processamento segregado, base indexada.
- Custos referenciais do e-mail (5 alternativas, 5 mil → 1 milhão de UCs), a validar com a Infraestrutura antes do CTO.
- Multi-tenant com isolamento no núcleo (proposta: Row-Level Security no SQL Server).
- "Fabric" na reunião = fábrica de software com IA + esteira (piloto jan/2027), não o Microsoft Fabric de dados.
