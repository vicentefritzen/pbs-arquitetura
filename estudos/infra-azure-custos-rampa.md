# Estudo: infraestrutura Azure e custo por rampa de UCs

> Status: em andamento · Data: 2026-12-11 · Produto(s): BEN Retail, DataHub, Log Audit
> Fontes: apresentação [`UFO-2027-Arquitetura-de-Solucoes_v2.pptx`](../apresentacoes/2026-12-09-visao-macro/UFO-2027-Arquitetura-de-Solucoes_v2.pptx) (slides visíveis 3, 4, 5, 6, 8, 10 e 13; os ocultos 2, 7 e 9 ficaram de fora); [ata de 2026-12-09](../reunioes/2026-12-09-planejamento-produtos-2027.md) com o e-mail de W. Machado; repositórios `pbs-ben-retail`, `pbs-datahub` e `logaudit`; Azure Retail Prices API, coleta de 2026-12-11.
> Modelo e dados: [`infra-azure-custos-rampa/`](infra-azure-custos-rampa/) (`modelo_custos.py` e `projecao_uc.py`, snapshot de preços, `saida-modelo.md` e `saida-projecao.md` com todas as tabelas, `projecao-mensal.csv` com a série mês a mês)

## Resumo

1. **Faixa de custo.** A produção do stamp de um cliente dedicado custa de **R$ 2,7 mi** (cenário base) a **R$ 5,2 mi** (conservador) nos anos 1 a 5, a preço de lista. A "evolutiva" do e-mail (R$ 4,69 mi) cai dentro da faixa. Com reserva de 3 anos no SQL, o cenário base vai a **R$ 1,65 mi**.
2. **O SQL decide.** O cômputo do Azure SQL é de 43% a 81% do stamp, conforme o degrau. O armazenamento do banco não passa de R$ 400/mês, nem com 1 milhão de UCs. Isso confirma o que se disse na reunião: o custo vem da estrutura, não do dado [fonte: reunioes/2026-12-09, 01:12–01:24]. A diferença entre os cenários é quase toda em vCores, e por isso o teste de carga é o próximo passo de maior valor.
3. **Hyperscale desde o primeiro dia (proposta).** No preço de lista de Brazil South, o vCore Hyperscale custa R$ 1.487/mês, sem licença SQL. O General Purpose custa R$ 1.668/mês com a licença incluída. Começar em Hyperscale evita a migração GP → Hyperscale da "evolutiva". O General Purpose só fica mais barato com Azure Hybrid Benefit (R$ 1.239/mês), e por isso é preciso perguntar à Infra se a Paradigma tem licenças SQL com Software Assurance.
4. **A réplica (T2) é o maior degrau.** Ligar a réplica de leitura dobra o cômputo do SQL. No cenário base, ela entra em 500 mil UCs e leva o SQL de R$ 17,8 mil para R$ 47,6 mil/mês.
5. **Cliente pequeno só fecha conta em multi-tenant.** Um stamp tem piso de R$ 4,2 mil a R$ 7,0 mil/mês. Com 100 UCs, isso dá R$ 42 a R$ 70 por UC; com 1 mil, R$ 4 a R$ 7. Há ainda um fixo de **R$ 13,4 mil/mês** que independe do número de clientes: plataforma compartilhada (R$ 7,5 mil) e não produção (R$ 5,9 mil).
6. **Região.** A mesma lista em East US 2 sai bem mais barata: SQL Hyperscale −47%, DocumentDB −26%, Log Analytics −40%. Mas os testes de ingestão do BEN Retail apontaram a latência Brasil → EUA (130 a 225 ms) como o principal limite [fonte: pbs-ben-retail, deck v2 slide 14]. O banco e a aplicação precisam ficar na mesma região.
7. **Custo de infra por UC/mês na rampa.** No cenário base, com o fixo rateado por 3 clientes, a média é de R$ 1,09 no ano 1, R$ 0,34 no ano 2 e R$ 0,12 nos anos 4 e 5. O valor único que paga os 60 meses é **R$ 0,15 por UC/mês**; a faixa vai de R$ 0,10 (com reserva) a R$ 0,30 (conservador). **Proposta de formato:** mensalidade mínima de R$ 14,4 mil + R$ 0,09 por UC/mês acompanha o custo, com déficit máximo de R$ 6,8 mil. Um valor único por UC obriga a Paradigma a financiar R$ 337 mil nos primeiros anos.

## Problema

O slide 10 da v2 deixa duas perguntas [fonte: apresentação v2, slide 10]:

- **Tecnologia:** quanto custa operar 100, 1 mil ou 1 milhão de UCs? É preciso levantar o custo dos recursos ao longo da rampa.
- **Comercial:** qual será a proposta de investimento? Valor por UC?

O e-mail de W. Machado trouxe cinco alternativas com valores referenciais, "com apoio de IA, sem licenciamento Paradigma" [fonte: reunioes/2026-12-09, seção do e-mail]. Este estudo refaz a conta de baixo para cima: recurso a recurso, preço oficial e premissas explícitas. Assim a Infra pode trocar qualquer premissa e recalcular.

## Método

- **Preços:** Azure Retail Prices API, em BRL, região `brazilsouth`, consultada em 2026-12-11. São preços de lista, sem desconto de contrato (EA, MCA ou CSP). O câmbio implícito da API é de R$ 5,87 por US$ e o mês tem 730 h. Cada preço guarda o `meterId` e pode ser atualizado com `coletar_precos.py`.
- **Rampa:** a do e-mail (5 mil na implantação → 25 mil → 100 mil → 250 mil → 500 mil → 1 milhão de UCs no ano 5, com a Enel como referência).
- **Acumulado:** mesmo critério do e-mail, anos 1 a 5 × 12 meses, sem a implantação. Com isso, o modelo reproduz os R$ 3,09 mi do e-mail para a base única.
- **Arquitetura:** a da v2. Tiers do slide 4 (T1 base, T2 réplica, módulo Analytics), DataHub dos slides 5, 6 e 8, stack do slide 3 (.NET, Container Apps, Azure SQL, Service Bus, Mongo).
- **Fora do modelo:** impostos, descontos, DR em outra região e os demais itens de [Custos fora do modelo](#custos-fora-do-modelo-a-confirmar).

## Recursos por camada

| Camada (slide 4) | Recurso Azure | SKU inicial | Quando cresce | Origem |
|---|---|---|---|---|
| **T1 base** | Azure SQL Database **Hyperscale** | 2 vCores, sem réplica | vCores por degrau (sobe e desce em minutos) | Proposta. SQL gerenciado é decisão [fonte: reunioes/2026-12-09, 01:18] |
| T1 base | **Azure DocumentDB** (MongoDB vCore) para curvas | M30 com HA | M40 em 250 mil, M50 em 1 milhão | Fato: "Mongo" no slide 3, DocumentDB M30 já em dev [fonte: pbs-ben-retail, deck v2 slide 17] |
| T1 base | **Container Apps** Consumption: API + workers com KEDA | API 1 vCPU sempre ligada; workers de 0 a N | Workers escalam pela fila | Fato: padrão do DataHub [fonte: pbs-datahub/azure-deploy/ambiente-dev.sh:32-35] |
| T1 base | **Service Bus** | Standard | Premium (1 MU) em 250 mil, se a política de rede exigir rede privada | Fato: filas e tópicos [fonte: apresentação v2, slide 3] |
| T1 base | **ADLS Gen2 / Blob** | Hot e Cool, LRS | Linear em UCs (documentos fiscais, bruto e Parquet) | Fato [fonte: pbs-ben-retail/docs/arquitetura/01-imersao-tecnica.md:121] |
| T1 base | **Front Door**, **Web PubSub**, **App Configuration**, **Key Vault** | FD Standard, 1 unidade de Web PubSub, App Config Standard | FD Premium (WAF gerenciado, Private Link) em 250 mil | Proposta. App Config escolhe o recurso por cliente |
| T1 base | **Log Analytics / App Insights** | Por GB ingerido | Linear em UCs | — |
| **T2 réplica** | +1 **réplica HA legível** do Hyperscale (`ApplicationIntent=ReadOnly`) | Mesmo tamanho do primário | Liga por configuração quando a medição pedir (base: 500 mil) | Fato: limite de 500 mil foi "chute" [fonte: reunioes/2026-12-09, 01:20] |
| **Módulo Analytics** (opcional) | Parquet no ADLS + **Synapse serverless** | R$ 52,83 por TB lido | Paga por consulta | Fato: Synapse serverless sem pool dedicado [fonte: pbs-ben-retail/docs/arquitetura/01-imersao-tecnica.md:123] |
| Compartilhado | **DataHub**, **Log Audit**, Container Registry | Ver [Visão programa](#visão-programa) | Fixo | — |

**Alternativas para o módulo Analytics** (custo mensal):

- Synapse serverless sobre o Parquet: R$ 50 a R$ 500, conforme o volume lido.
- Fabric F2 ligado 24×7: R$ 2,4 mil. Pausável, então o custo cai com o horário de uso.
- Réplica nomeada do SQL: R$ 1.487 por vCore. Fica dentro do banco transacional, ao contrário das duas opções acima.

## Premissas de dimensionamento (A CONFIRMAR)

Nenhuma destas premissas foi medida. Todas mudam o resultado e precisam sair de teste de carga ou da Infra.

| Premissa | Base | Conservador | De onde vem |
|---|---|---|---|
| vCores do SQL (5k / 25k / 100k / 250k / 500k / 1M) | 2 / 4 / 8 / 12 / 16 / 24 | 4 / 6 / 12 / 20 / 32 / 40 | **Hipótese.** Carga *batch-heavy*, com ~162 RPS de pico em 1M UCs [fonte: pbs-ben-retail/docs/arquitetura/01-imersao-tecnica.md:38] |
| Liga a réplica (T2) em | 500 mil UCs | 100 mil UCs | Reunião e documento do BEN Retail citam ~500 mil, sem medição |
| UCs com medição de 5 min | 10% | 100% | Hoje ~5% da BT tem medidor inteligente; o MME exige +2% ao ano [fonte: pbs-ben-retail/docs/arquitetura/02-poc-cosmos-medicao.md:25-28] |
| Curva no DocumentDB | 50 KB por UC-mês (5 min, formato diário) + 4 KB (horária), 13 meses quentes | idem | **Hipótese**, a partir de 90 a 120 KB de JSON por UC-mês e da compressão observada no DocumentDB [fonte: pbs-ben-retail, deck v2 slide 10] |
| Tier do DocumentDB (sempre com HA) | M30 até 100k, M40 em 250k e 500k, M50 em 1M | M30 → M60 | M30 mediu 204 docs/s, com o cliente no Brasil e o banco nos EUA [fonte: pbs-ben-retail, deck v2 slide 17] |
| Banco SQL | 5 GB + 100 KB por UC | idem | **Hipótese:** cadastro + 3 competências; histórico M-2 vai para fora [fonte: reunioes/2026-12-09, 01:10] |
| Workers | 5 vCPU·s por UC-mês | 15 | **Hipótese** |
| Logs | 5 GB + 0,1 MB por UC-mês | 0,3 MB | **Hipótese.** Log de aplicação vai para o Log Audit |
| Service Bus e Front Door Premium | A partir de 250 mil | idem | **Hipótese:** política de rede privada para grandes clientes |
| Redis | C1 em 500 mil, C2 em 1M | idem | Gatilho do documento do BEN Retail (~500 mil) |

## Resultado: stamp dedicado na rampa do e-mail

### Quadro de recursos Azure por degrau

Cenário base, pay-as-you-go. O que liga em cada degrau: **réplica do SQL (T2)**, **Redis**, **Service Bus e Front Door Premium** e troca de tier do DocumentDB. O quadro do cenário conservador está em `saida-modelo.md`: SQL de 4 até 40 + 40 vCores, réplica desde 100 mil UCs, DocumentDB até M60.

| Recurso Azure | Implantação · 5.000 UCs | Ano 1 · 25.000 UCs | Ano 2 · 100.000 UCs | Ano 3 · 250.000 UCs | Ano 4 · 500.000 UCs | Ano 5 · 1.000.000 UCs |
|---|---|---|---|---|---|---|
| **Banco de dados** | | | | | | |
| Azure SQL Database Hyperscale (transacional; T1 + réplica T2) | 2 vCores · 5 GB<br>**3,0** | 4 vCores · 7 GB<br>**6,0** | 8 vCores · 15 GB<br>**12,0** | 12 vCores · 29 GB<br>**18,0** | 16 vCores + réplica 16 · 53 GB<br>**47,8** | 24 vCores + réplica 24 · 100 GB<br>**71,8** |
| Azure DocumentDB (MongoDB vCore; curvas de medição) | M30 HA · 1 GB<br>**2,5** | M30 HA · 4 GB<br>**2,6** | M30 HA · 15 GB<br>**2,6** | M40 HA · 36 GB<br>**5,2** | M40 HA · 73 GB<br>**5,3** | M50 HA · 145 GB<br>**10,6** |
| Azure Cache for Redis | — | — | — | — | Standard C1<br>**0,6** | Standard C2<br>**1,0** |
| **Aplicação** | | | | | | |
| Azure Container Apps (Consumption): API + workers KEDA | API 1 vCPU · workers 7 vCPU·h<br>**0,5** | API 1 vCPU · workers 35 vCPU·h<br>**0,5** | API 2 vCPU · workers 139 vCPU·h<br>**1,0** | API 2 vCPU · workers 347 vCPU·h<br>**1,1** | API 3 vCPU · workers 694 vCPU·h<br>**1,8** | API 4 vCPU · workers 1.389 vCPU·h<br>**2,7** |
| **Integração** | | | | | | |
| Azure Service Bus (filas e tópicos) | Standard · 1 mi op./mês<br>**0,1** | Standard · 5 mi op./mês<br>**0,1** | Standard · 20 mi op./mês<br>**0,1** | Premium 1 MU<br>**4,0** | Premium 1 MU<br>**4,0** | Premium 1 MU<br>**4,0** |
| Azure Web PubSub + App Configuration + Key Vault | Standard<br>**0,5** | Standard<br>**0,5** | Standard<br>**0,5** | Standard<br>**0,5** | Standard<br>**0,5** | Standard<br>**0,5** |
| **Armazenamento** | | | | | | |
| Azure Data Lake Storage Gen2 / Blob (documentos, bruto, Parquet) | 9 GB (Cool)<br>**0,0** | 47 GB (Cool)<br>**0,1** | 187 GB (Cool)<br>**0,2** | 466 GB (Cool)<br>**0,6** | 933 GB (Cool)<br>**1,2** | 1,8 TB (Cool)<br>**2,3** |
| **Borda e observabilidade** | | | | | | |
| Azure Front Door | Standard<br>**0,2** | Standard<br>**0,2** | Standard<br>**0,3** | Premium (WAF gerenciado)<br>**2,1** | Premium (WAF gerenciado)<br>**2,2** | Premium (WAF gerenciado)<br>**2,4** |
| Log Analytics / Application Insights | 5 GB/mês<br>**0,1** | 7 GB/mês<br>**0,2** | 15 GB/mês<br>**0,4** | 29 GB/mês<br>**0,8** | 54 GB/mês<br>**1,5** | 103 GB/mês<br>**2,8** |
| **Stamp do cliente (produção)** | **7,0** | **10,1** | **17,1** | **32,3** | **64,8** | **98,1** |
| Stamp: R$ por UC/mês | 1,40 | 0,40 | 0,17 | 0,13 | 0,13 | 0,10 |
| **Compartilhado**: DataHub, Log Audit, Container Registry, HML/QA (R$ 13,4 mil, ÷ 3 clientes) | 4,5 | 4,5 | 4,5 | 4,5 | 4,5 | 4,5 |
| **Total com compartilhado** | **11,4** | **14,6** | **21,5** | **36,7** | **69,3** | **102,6** |
| Total: R$ por UC/mês | 2,29 | 0,58 | 0,22 | 0,15 | 0,14 | 0,10 |

Célula: configuração e, em negrito, R$ mil/mês. Módulo Analytics (opcional, fora do total): Parquet no ADLS + Synapse serverless a R$ 52,83 por TB lido. Front-end React servido pelo Front Door a partir do Blob (custo dentro de Storage).

### Comparação com o e-mail

| Degrau | E-mail: base única GP | E-mail: evolutiva | Modelo base | Base + reserva 3 anos | Modelo conservador |
|---|---:|---:|---:|---:|---:|
| Implantação · 5 mil | 6,2 | 6,2 | 7,0 | 5,3 | 10,0 |
| Ano 1 · 25 mil | 11,4 | 11,4 | 10,1 | 6,8 | 13,3 |
| Ano 2 · 100 mil | 22,9 | 31,9 | 17,1 | 10,5 | 44,3 |
| Ano 3 · 250 mil | 43,8 | 61,8 | 32,3 | 22,4 | 81,2 |
| Ano 4 · 500 mil | 71,0 | 112,5 | 64,8 | 38,7 | 132,2 |
| Ano 5 · 1 milhão | 108,0 | 172,9 | 98,1 | 58,8 | 164,9 |
| **Acumulado 5 anos (R$ mi)** | **3,09** | **4,69** | **2,67** | **1,65** | **5,23** |

**Como ler a comparação.**

- Os números do e-mail são plausíveis. A "evolutiva" corresponde, grosso modo, a um dimensionamento conservador: 40 vCores com réplica em 1 milhão de UCs.
- A "base única GP" do e-mail fica perto do nosso cenário base, mas o nosso já inclui réplica a partir de 500 mil UCs.
- A diferença entre base e conservador (R$ 2,6 mi em 5 anos) é o valor de medir antes de decidir.

## Quanto custa operar 100, 1 mil ou 1 milhão de UCs

Resposta à pergunta de tecnologia do slide 10. Abaixo de ~20 mil UCs, o cliente entra num stamp multi-tenant (RLS) que é dividido com outros. Acima disso, o cliente tem stamp dedicado.

| UCs | Onde roda | R$/mês da produção | R$ por UC/mês |
|---:|---|---:|---:|
| 100 | Stamp multi-tenant inteiro (pior caso: um cliente só) | 4,2 mil a 7,0 mil | 42 a 70 |
| 1 mil | idem | 4,2 mil a 7,0 mil | 4,2 a 7,0 |
| 5 mil | Multi-tenant ou dedicado | 4,2 mil a 7,0 mil | 0,85 a 1,40 |
| 20 mil | Multi-tenant (4 vCores) | 7,3 mil a 10,0 mil | 0,36 a 0,50 |
| 100 mil | Dedicado | 17,1 mil (base) a 44,3 mil (conservador) | 0,17 a 0,44 |
| 1 milhão | Dedicado | 98,1 mil (base) a 164,9 mil (conservador) | 0,10 a 0,16 |

Duas variantes do stamp multi-tenant:

- **Padrão (R$ 7,0 mil):** Hyperscale 2 vCores, DocumentDB M30 com HA e o restante do T1.
- **Enxuto (R$ 4,2 mil):** sem DocumentDB, com a curva compacta no SQL (ver alavanca 5).

**Implicação comercial (insumo, não decisão).**

- O custo por UC cai mais de 10 vezes entre 5 mil e 1 milhão de UCs.
- Preço por UC sem piso não cobre o cliente pequeno. Um ticket mínimo por stamp, ou a entrada obrigatória no multi-tenant, resolve isso.
- O fixo de plataforma e não produção (R$ 13,4 mil/mês) precisa ser rateado pela carteira inteira.

## Projeção de valor por UC na rampa

Custo de infraestrutura por UC/mês, mês a mês, nos 60 meses da rampa do e-mail. É só infra Azure: time, suporte, desenvolvimento, encargos de venda e margem ficam fora. O script é o `projecao_uc.py`, a saída completa está em `saida-projecao.md` e a série mensal em `projecao-mensal.csv`.

**Premissas da projeção (A CONFIRMAR):**

- **Volume:** os degraus do e-mail são o volume no fim de cada período. Entre eles, a carteira cresce em ritmo geométrico (no ano 1, ~14% ao mês, de 5 mil para 25 mil).
- **Dimensionamento:** acompanha a demanda. O vCore do SQL sobe para o próximo tamanho do Hyperscale assim que o volume passa do degrau; DocumentDB, réplica, Redis e Premium ligam nos limites da [tabela de premissas](#premissas-de-dimensionamento-a-confirmar).
- **Fixo:** plataforma compartilhada + não produção = R$ 13,4 mil/mês. Foi rateado por 3 clientes, porque a reunião citou "3 ou 4 clientes, e olhe lá" [fonte: reunioes/2026-12-09, 01:18]. Há também a variante com 1 cliente pagando tudo.
- **Pré-operação:** antes da primeira UC faturar, o stamp mínimo + o fixo custam **R$ 20,4 mil/mês**. O número de meses entre o go-live técnico e o faturamento é A CONFIRMAR.

### Custo de infra por UC/mês (R$)

Valores no 1º mês → 12º mês do ano, com a média ponderada pelas UCs:

| Ano | UCs | Base, 1 cliente paga o fixo | **Base, fixo ÷ 3** | Base + reserva 3 anos, fixo ÷ 3 | Conservador, fixo ÷ 3 |
|---|---|---:|---:|---:|---:|
| 1 | 5,7 mil → 25 mil | 4,08 → 0,94 (méd. 1,76) | **2,52 → 0,58 (méd. 1,09)** | 1,95 → 0,45 (méd. 0,84) | 3,05 → 0,71 (méd. 1,32) |
| 2 | 28 mil → 100 mil | 0,95 → 0,30 (méd. 0,49) | **0,63 → 0,22 (méd. 0,34)** | 0,46 → 0,15 (méd. 0,24) | 0,84 → 0,49 (méd. 0,49) |
| 3 | 108 mil → 250 mil | 0,33 → 0,18 (méd. 0,22) | **0,25 → 0,15 (méd. 0,17)** | 0,18 → 0,11 (méd. 0,12) | 0,56 → 0,34 (méd. 0,41) |
| 4 | 265 mil → 500 mil | 0,18 → 0,16 (méd. 0,14) | **0,15 → 0,14 (méd. 0,12)** | 0,11 → 0,09 (méd. 0,08) | 0,41 → 0,27 (méd. 0,34) |
| 5 | 530 mil → 1 milhão | 0,17 → 0,11 (méd. 0,14) | **0,15 → 0,10 (méd. 0,12)** | 0,10 → 0,06 (méd. 0,08) | 0,30 → 0,17 (méd. 0,22) |
| **Equilíbrio 60 meses** | | **0,18** | **0,15** | **0,10** | **0,30** |

"Equilíbrio" é o valor único por UC/mês que paga toda a infra dos 60 meses: custo total ÷ UC-meses.

**Leitura:**

- **O custo por UC cai 9 vezes.** No cenário base, a média vai de R$ 1,09 no ano 1 a R$ 0,12 no ano 5. Quase toda a queda vem dos dois primeiros anos, quando o fixo e o piso do stamp se diluem.
- **Em 500 mil UCs o custo por UC sobe.** A réplica (T2) e o Redis entram no mês 48 e levam o custo de R$ 0,09 para R$ 0,14 por UC. Ele só volta a R$ 0,10 no fim do ano 5, com a carteira dobrada.
- **Acompanhar a demanda vale R$ 0,55 mi.** Dimensionar mês a mês custa R$ 2,39 mi em 60 meses; dimensionar pela meta do fim do ano desde o primeiro mês (critério do e-mail) custa R$ 2,94 mi. É o argumento econômico do Hyperscale: ele sobe vCore em minutos.
- **A faixa útil do valor de equilíbrio da infra é de R$ 0,10 a R$ 0,30 por UC/mês.** O mínimo sai com reserva de 3 anos, o máximo do dimensionamento conservador.

### Formatos de cobrança da parcela de infra

Cenário base, fixo ÷ 3. A coluna "déficit" é quanto a Paradigma financia de infra antes da receita alcançar o custo acumulado:

| Formato | Valor | Déficit acumulado máximo | Acumulado fica positivo no mês |
|---|---|---:|---:|
| A. Valor único por UC | R$ 0,15 por UC/mês | R$ 336,6 mil | 60 |
| **B. Mensalidade mínima + valor por UC** | **R$ 14,4 mil/mês + R$ 0,09 por UC/mês** | **R$ 6,8 mil** | 60 |
| C. Mínimo + faixas progressivas (cada UC paga a faixa em que está) | R$ 11,4 mil/mês até 5 mil UCs + por UC adicional: 0,16 (5k–25k) · 0,09 (25k–100k) · 0,10 (100k–250k) · 0,13 (250k–500k) · 0,07 (500k–1M) | R$ 55,0 mil | 60 |

Os três formatos fecham a conta em 60 meses por construção. A diferença está no caminho:

- **A (valor único)** obriga a Paradigma a financiar R$ 337 mil nos primeiros anos. Se a rampa atrasar, essa diferença não volta.
- **B (proposta)** acompanha o custo quase mês a mês. A mensalidade mínima paga o piso do stamp e o fixo rateado; o valor por UC paga o que cresce com a carteira. Revisar os dois valores a cada degrau.
- **C** não melhora o B. As faixas não descem de forma contínua, porque a réplica encarece a faixa de 250 mil a 500 mil, e o mínimo fica abaixo do custo dos primeiros meses.

Faixa por carteira total (todas as UCs pagando o preço da faixa atingida) foi descartada. Ela cria degrau de receita: em 25.001 UCs, a receita do mês cairia de R$ 27 mil para R$ 8,5 mil.

### Ilustração: valor por UC se a infra for uma fração do preço

Só para dar ordem de grandeza. **A participação da infra no preço é decisão comercial**, e o preço precisa pagar também time, suporte, desenvolvimento, encargos e margem.

| Infra como % do preço | Ano 1 (média) | Ano 5 (média) | Valor único 60 meses |
|---|---:|---:|---:|
| 10% | R$ 10,90 | R$ 1,24 | R$ 1,47 |
| 15% | R$ 7,27 | R$ 0,82 | R$ 0,98 |
| 20% | R$ 5,45 | R$ 0,62 | R$ 0,74 |
| 30% | R$ 3,63 | R$ 0,41 | R$ 0,49 |

## Só o banco: qual tier do Azure SQL

Mesmos vCores do cenário base, só o banco, em R$ mil por mês. Onde há réplica, cada tier a resolve de um jeito: no General Purpose é uma geo-réplica legível, no Hyperscale uma réplica HA legível, e no Business Critical a réplica legível já vem incluída.

| Tier | 5 mil | 25 mil | 100 mil | 250 mil | 500 mil | 1 milhão |
|---|---:|---:|---:|---:|---:|---:|
| General Purpose, licença incluída | 3,4 | 6,7 | 13,4 | 20,1 | 53,7 | 80,7 |
| General Purpose com Azure Hybrid Benefit | 2,5 | 5,0 | 10,0 | 15,0 | 40,0 | 60,1 |
| **Hyperscale** | 3,0 | 6,0 | 11,9 | 17,9 | 47,6 | 71,5 |
| Hyperscale + reserva 3 anos | 1,3 | 2,7 | 5,4 | 8,1 | 21,5 | 32,2 |
| Business Critical, licença incluída | 8,2 | 16,4 | 32,7 | 49,1 | 65,5 | 98,3 |

**Leitura.**

- O Hyperscale ganha do General Purpose com licença incluída em todos os degraus.
- O Hyperscale sobe e desce de vCores em minutos e liga réplica legível sem montar replicação. Isso o torna a base natural para "ligar recurso por configuração".
- O Business Critical só se aproxima quando a réplica é obrigatória, porque já a inclui, e mesmo assim custa 37% mais em 1 milhão de UCs.
- **Licença:** a API da calculadora Azure não tem licença SQL para Hyperscale single database; o medidor existe só para elastic pool. A API de varejo ainda lista um medidor de licença Hyperscale (R$ 0,5868/vCore·h). Desde dez/2023 o Microsoft Learn documenta o Hyperscale sem licença. **Confirmar na fatura com a Infra.**
- **SLA (conferir no SLA vigente):** Hyperscale sem réplica = 99,9%; com 1 réplica = 99,95%; com 2 ou mais = 99,99%. O General Purpose tem 99,99% sem réplica. Se o contrato do cliente pedir 99,95% ou mais desde a implantação, a réplica entra antes, e o custo do SQL dobra nesse degrau.

## Visão programa

O e-mail estimou só a infraestrutura de produção. O programa inteiro inclui também o que é compartilhado e o que não é produção. Valores em R$ mil por mês:

| Degrau | Stamp dedicado (base) | Plataforma compartilhada | Não produção | **Total** | Total com reserva 3 anos no SQL |
|---|---:|---:|---:|---:|---:|
| Implantação · 5 mil | 7,0 | 7,5 | 5,9 | **20,4** | 18,7 |
| Ano 1 · 25 mil | 10,1 | 7,5 | 5,9 | **23,5** | 20,2 |
| Ano 2 · 100 mil | 17,1 | 7,5 | 5,9 | **30,5** | 23,9 |
| Ano 3 · 250 mil | 32,3 | 7,5 | 5,9 | **45,6** | 35,8 |
| Ano 4 · 500 mil | 64,8 | 7,5 | 5,9 | **78,2** | 52,0 |
| Ano 5 · 1 milhão | 98,1 | 7,5 | 5,9 | **111,5** | 72,2 |

**Plataforma compartilhada** (R$ 7,5 mil):

- DataHub em produção: Container Apps, DocumentDB M30 com HA no Curated, ADLS de 2 TB, Service Bus, Synapse serverless, logs.
- Log Audit: R$ 3,0 mil, que é a meta do PRD para 10 tenants [fonte: logaudit/_bmad-output/planning-artifacts/prd.md:89].
- Container Registry.

**Não produção** (R$ 5,9 mil):

- HML com Hyperscale 2 vCores e DocumentDB M30 sem HA.
- QA efêmero ligado 8 h por dia útil.
- O dev roda local, com emuladores [fonte: apresentação v2, slide 11].

## Alavancas de custo, por impacto

1. **Teste de carga antes de dimensionar.** A diferença entre base e conservador vale R$ 2,6 mi em 5 anos. Medir vCores por degrau com o volume do BEN Retail, em Brazil South [fonte: apresentação v2, slide 13, itens 1 e 2].
2. **Reserva no SQL.** Hyperscale com reserva de 1 ano custa −35% no cômputo; com 3 anos, −55%. Reservar só a linha de base de cada ano e deixar o pico em pay-as-you-go. A reserva de vCore vale para qualquer tamanho no mesmo tier e região. Na visão programa, a economia vai de 8% a 35% do total.
3. **Azure Hybrid Benefit.** Se a Paradigma tiver licenças SQL com Software Assurance, o General Purpose fica 17% mais barato que o Hyperscale. Pergunta direta para a Infra (slide 13, item 3).
4. **Ligar a réplica por medição.** Quem liga a réplica é a contenção de leitura medida ou o SLA de contrato, nunca o calendário. **Proposta:** se a necessidade for só leitura pesada (grids, relatórios), uma réplica nomeada menor (ex.: 8 vCores = R$ 11,9 mil) custa menos que a réplica HA do mesmo tamanho, mas não melhora o SLA.
5. **Adiar o DocumentDB nos primeiros degraus.** **Proposta, a decidir no PoC.**
   - A PoC do BEN Retail já tem a curva compacta no SQL (`ing.MedicaoCurvaDia`, `varbinary(1152)`) [fonte: pbs-ben-retail/src/BenRetail.Ingestao.Ampere/Sql/schema.sql:38].
   - O SQL ingeriu de 790 a 820 docs/s nesse modelo, contra 204 docs/s do DocumentDB M30 [fonte: pbs-ben-retail/src/README.md:225-228; deck v2 slide 17]. Atenção: a comparação não é equivalente. O SQL rodou local (SQL Server 2022 na máquina de dev) e o DocumentDB nos EUA, com o cliente no Brasil. Vale como indício, não como prova.
   - Ganho: R$ 2,5 mil/mês por stamp até ~100 mil UCs.
   - Conflito: contraria o consenso de curvas em NoSQL [fonte: reunioes/2026-12-09, 00:18–00:20]. O slide 4 já prevê classificar NoSQL × transacional em tempo de projeto.
6. **Formato do documento de curva.** No DocumentDB, o formato "pontos" ocupa ~8 vezes o formato "diário" (~600 KB × ~59 KB por UC-mês) [fonte: pbs-ben-retail/tools/gerador-medicao/README.md:16]. No conservador, com 100% de telemetria, isso muda o tier do DocumentDB.
7. **Logs.** O Log Analytics cobra R$ 27/GB; os Basic Logs, R$ 5,87/GB. Amostragem na telemetria e log de aplicação no Log Audit seguram o item que mais cresce sem aparecer no desenho (de R$ 2,8 mil a R$ 8 mil/mês em 1 milhão de UCs).
8. **Premium só por exigência.** Service Bus Premium (R$ 4,0 mil) e Front Door Premium (R$ 1,9 mil) entram por política de rede privada e WAF gerenciado, não por volume. Se a política valer desde o dia 1, o stamp de 5 mil UCs sobe de R$ 7,0 mil para ~R$ 12,6 mil.
9. **Região.** East US 2 cortaria quase metade do SQL. Mas exige aplicação e banco juntos nos EUA, com risco de latência para usuários e integrações no Brasil e possível exigência de residência de dados pelos clientes. Não recomendado sem consultar clientes e jurídico.

## Custos fora do modelo (A CONFIRMAR)

- **Contrato:** descontos EA, MCA ou CSP; impostos sobre a fatura; câmbio do contrato. A API usa preço de lista com R$ 5,87 por US$.
- **Segurança e rede:**
  - Microsoft Defender for Cloud (SQL, containers, storage).
  - Private Endpoints e VNet com NAT Gateway.
  - Entra External ID, cobrado por usuário ativo, se houver acesso externo.
- **Continuidade:**
  - DR em outra região.
  - LTR em armazenamento geo-redundante (o modelo usa LRS).
  - Plano de suporte Azure.
- **HML dedicada** para cliente grande, se o contrato exigir.
- **DataHub com medição de UC:** se a medição for publicada no DataHub [fonte: apresentação v2, slide 12, FlowCollector], o armazenamento cresce com as UCs e duplica parte da curva guardada no stamp.
- **Lado do consumidor (BEN4U):** milhões de consumidores pedem outro dimensionamento de borda e de tempo real.

## Riscos

- **Dimensionamento por hipótese:** nenhum vCore foi medido. Mitigação: alavanca 1.
- **Reserva de 3 anos numa rampa incerta:** se a carteira não crescer, sobra capacidade paga. Mitigação: reservar só a base já ocupada e renovar ano a ano.
- **SLA do Hyperscale sem réplica (99,9%)** pode não atender contrato de grande comercializadora. Mitigação: confirmar o SLA pedido pelo cliente antes da proposta.
- **Preço e câmbio:** o snapshot é de 2026-12-11. Mitigação: `coletar_precos.py` atualiza pelo `meterId`.
- **Dado de volume da BT:** a penetração de medidor inteligente e o uso de perfis de carga padrão (SLP) mudam o volume de curvas em até 10 vezes [fonte: pbs-ben-retail/docs/arquitetura/02-poc-cosmos-medicao.md:25-28].

## Próximos passos

- [ ] Teste de carga com o volume do BEN Retail em Brazil South: vCores do SQL por degrau, docs/s do DocumentDB na mesma região e ponto de ligar a réplica (slide 13, itens 1 e 2).
- [ ] Levar à Infra:
  - licenças SQL com Software Assurance (Azure Hybrid Benefit);
  - desconto de contrato e impostos;
  - política de rede privada (decide Service Bus e Front Door Premium);
  - DR, Defender e suporte;
  - confirmação de que o Hyperscale vem sem licença na fatura.
- [ ] Decidir no PoC: curva compacta no SQL × DocumentDB nos primeiros degraus.
- [ ] Comercial: definir o formato de cobrança (proposta: mensalidade mínima + valor por UC, revisados a cada degrau), quanto da infra entra no preço e quantos clientes dividem o fixo de R$ 13,4 mil/mês.
- [ ] Atualizar o slide 10 da apresentação com a faixa base × conservador, quando a Infra validar.
- [ ] Virar ADR em `decisoes/` se aprovado (tier do SQL e política de réplica).

## Questões em aberto

- [ ] Quantos vCores por degrau? (teste de carga)
- [ ] A Paradigma tem Azure Hybrid Benefit para SQL?
- [ ] Qual SLA os contratos de grandes comercializadoras vão exigir? (decide réplica desde o dia 1)
- [ ] Rede privada é obrigatória? A partir de qual cliente?
- [ ] Penetração de medidor inteligente por cliente e retenção quente das curvas (13 meses é hipótese).
- [ ] Quem paga o fixo de plataforma e não produção (R$ 13,4 mil/mês) no modelo comercial?
