Preços: Azure Retail Prices API (https://prices.azure.com/api/retail/prices), currencyCode=BRL, armRegionName=brazilsouth (licença SQL: Global; Front Door: Zone 3). Preço de lista, sem desconto de contrato (EA/MCA/CSP). Coleta: 2026-12-11.

### Quadro de recursos Azure por degrau — cenário Base (configuração · R$ mil/mês, pay-as-you-go)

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

### Quadro de recursos Azure por degrau — cenário Conservador (configuração · R$ mil/mês, pay-as-you-go)

| Recurso Azure | Implantação · 5.000 UCs | Ano 1 · 25.000 UCs | Ano 2 · 100.000 UCs | Ano 3 · 250.000 UCs | Ano 4 · 500.000 UCs | Ano 5 · 1.000.000 UCs |
|---|---|---|---|---|---|---|
| **Banco de dados** | | | | | | |
| Azure SQL Database Hyperscale (transacional; T1 + réplica T2) | 4 vCores · 5 GB<br>**6,0** | 6 vCores · 7 GB<br>**9,0** | 12 vCores + réplica 12 · 15 GB<br>**35,8** | 20 vCores + réplica 20 · 29 GB<br>**59,6** | 32 vCores + réplica 32 · 53 GB<br>**95,4** | 40 vCores + réplica 40 · 100 GB<br>**119,4** |
| Azure DocumentDB (MongoDB vCore; curvas de medição) | M30 HA · 4 GB<br>**2,6** | M30 HA · 22 GB<br>**2,6** | M40 HA · 87 GB<br>**5,3** | M50 HA · 218 GB<br>**10,7** | M60 HA · 435 GB<br>**21,5** | M60 HA · 870 GB<br>**22,6** |
| Azure Cache for Redis | — | — | — | — | Standard C1<br>**0,6** | Standard C2<br>**1,0** |
| **Aplicação** | | | | | | |
| Azure Container Apps (Consumption): API + workers KEDA | API 1 vCPU · workers 21 vCPU·h<br>**0,5** | API 1 vCPU · workers 104 vCPU·h<br>**0,5** | API 2 vCPU · workers 417 vCPU·h<br>**1,2** | API 2 vCPU · workers 1.042 vCPU·h<br>**1,6** | API 3 vCPU · workers 2.083 vCPU·h<br>**2,7** | API 4 vCPU · workers 4.167 vCPU·h<br>**4,5** |
| **Integração** | | | | | | |
| Azure Service Bus (filas e tópicos) | Standard · 1 mi op./mês<br>**0,1** | Standard · 5 mi op./mês<br>**0,1** | Standard · 20 mi op./mês<br>**0,1** | Premium 1 MU<br>**4,0** | Premium 1 MU<br>**4,0** | Premium 1 MU<br>**4,0** |
| Azure Web PubSub + App Configuration + Key Vault | Standard<br>**0,5** | Standard<br>**0,5** | Standard<br>**0,5** | Standard<br>**0,5** | Standard<br>**0,5** | Standard<br>**0,5** |
| **Armazenamento** | | | | | | |
| Azure Data Lake Storage Gen2 / Blob (documentos, bruto, Parquet) | 16 GB (Cool)<br>**0,0** | 80 GB (Cool)<br>**0,1** | 320 GB (Cool)<br>**0,2** | 801 GB (Cool)<br>**0,6** | 1,6 TB (Cool)<br>**1,2** | 3,1 TB (Cool)<br>**2,5** |
| **Borda e observabilidade** | | | | | | |
| Azure Front Door | Standard<br>**0,2** | Standard<br>**0,2** | Standard<br>**0,3** | Premium (WAF gerenciado)<br>**2,1** | Premium (WAF gerenciado)<br>**2,2** | Premium (WAF gerenciado)<br>**2,4** |
| Log Analytics / Application Insights | 6 GB/mês<br>**0,2** | 12 GB/mês<br>**0,3** | 34 GB/mês<br>**0,9** | 78 GB/mês<br>**2,1** | 151 GB/mês<br>**4,1** | 298 GB/mês<br>**8,0** |
| **Stamp do cliente (produção)** | **10,0** | **13,3** | **44,3** | **81,2** | **132,2** | **164,9** |
| Stamp: R$ por UC/mês | 2,00 | 0,53 | 0,44 | 0,32 | 0,26 | 0,16 |
| **Compartilhado**: DataHub, Log Audit, Container Registry, HML/QA (R$ 13,4 mil, ÷ 3 clientes) | 4,5 | 4,5 | 4,5 | 4,5 | 4,5 | 4,5 |
| **Total com compartilhado** | **14,5** | **17,8** | **48,8** | **85,7** | **136,7** | **169,4** |
| Total: R$ por UC/mês | 2,89 | 0,71 | 0,49 | 0,34 | 0,27 | 0,17 |

Célula: configuração e, em negrito, R$ mil/mês. Módulo Analytics (opcional, fora do total): Parquet no ADLS + Synapse serverless a R$ 52,83 por TB lido. Front-end React servido pelo Front Door a partir do Blob (custo dentro de Storage).

### Stamp dedicado — cenário Base (pay-as-you-go)

| Componente (R$ mil/mês) | Implantação · 5.000 | Ano 1 · 25.000 | Ano 2 · 100.000 | Ano 3 · 250.000 | Ano 4 · 500.000 | Ano 5 · 1.000.000 |
|---|---:|---:|---:|---:|---:|---:|
| SQL computo | 3,0 | 5,9 | 11,9 | 17,8 | 47,6 | 71,4 |
| SQL storage+backup | 0,0 | 0,0 | 0,1 | 0,1 | 0,2 | 0,4 |
| DocumentDB | 2,5 | 2,6 | 2,6 | 5,2 | 5,3 | 10,6 |
| Container Apps | 0,5 | 0,5 | 1,0 | 1,1 | 1,8 | 2,7 |
| Service Bus | 0,1 | 0,1 | 0,1 | 4,0 | 4,0 | 4,0 |
| Storage (ADLS/Blob) | 0,0 | 0,1 | 0,2 | 0,6 | 1,2 | 2,3 |
| Log Analytics | 0,1 | 0,2 | 0,4 | 0,8 | 1,5 | 2,8 |
| Front Door | 0,2 | 0,2 | 0,3 | 2,1 | 2,2 | 2,4 |
| Web PubSub + App Config + Key Vault | 0,5 | 0,5 | 0,5 | 0,5 | 0,5 | 0,5 |
| Redis | 0,0 | 0,0 | 0,0 | 0,0 | 0,6 | 1,0 |
| **Total produção** | **7,0** | **10,1** | **17,1** | **32,3** | **64,8** | **98,1** |
| R$ por UC/mês | 1,40 | 0,40 | 0,17 | 0,13 | 0,13 | 0,10 |
| _SQL: vCores primário + réplicas_ | 2 | 4 | 8 | 12 | 16 + 1×16 | 24 + 1×24 |
| _DocumentDB (HA)_ | M30 | M30 | M30 | M40 | M40 | M50 |
| _Dados SQL / DocumentDB (GB)_ | 5 / 1 | 7 / 4 | 15 / 15 | 29 / 36 | 53 / 73 | 100 / 145 |
| _Log Analytics (GB/mês)_ | 5 | 7 | 15 | 29 | 54 | 103 |

Acumulado anos 1–5: **R$ 2,67 mi**

### Stamp dedicado — cenário Base (SQL com reserva de 3 anos)

| Componente (R$ mil/mês) | Implantação · 5.000 | Ano 1 · 25.000 | Ano 2 · 100.000 | Ano 3 · 250.000 | Ano 4 · 500.000 | Ano 5 · 1.000.000 |
|---|---:|---:|---:|---:|---:|---:|
| SQL computo | 1,3 | 2,7 | 5,4 | 8,0 | 21,4 | 32,1 |
| SQL storage+backup | 0,0 | 0,0 | 0,1 | 0,1 | 0,2 | 0,4 |
| DocumentDB | 2,5 | 2,6 | 2,6 | 5,2 | 5,3 | 10,6 |
| Container Apps | 0,5 | 0,5 | 1,0 | 1,1 | 1,8 | 2,7 |
| Service Bus | 0,1 | 0,1 | 0,1 | 4,0 | 4,0 | 4,0 |
| Storage (ADLS/Blob) | 0,0 | 0,1 | 0,2 | 0,6 | 1,2 | 2,3 |
| Log Analytics | 0,1 | 0,2 | 0,4 | 0,8 | 1,5 | 2,8 |
| Front Door | 0,2 | 0,2 | 0,3 | 2,1 | 2,2 | 2,4 |
| Web PubSub + App Config + Key Vault | 0,5 | 0,5 | 0,5 | 0,5 | 0,5 | 0,5 |
| Redis | 0,0 | 0,0 | 0,0 | 0,0 | 0,6 | 1,0 |
| **Total produção** | **5,3** | **6,8** | **10,5** | **22,4** | **38,7** | **58,8** |
| R$ por UC/mês | 1,07 | 0,27 | 0,11 | 0,09 | 0,08 | 0,06 |
| _SQL: vCores primário + réplicas_ | 2 | 4 | 8 | 12 | 16 + 1×16 | 24 + 1×24 |
| _DocumentDB (HA)_ | M30 | M30 | M30 | M40 | M40 | M50 |
| _Dados SQL / DocumentDB (GB)_ | 5 / 1 | 7 / 4 | 15 / 15 | 29 / 36 | 53 / 73 | 100 / 145 |
| _Log Analytics (GB/mês)_ | 5 | 7 | 15 | 29 | 54 | 103 |

Acumulado anos 1–5: **R$ 1,65 mi**

### Stamp dedicado — cenário Conservador (pay-as-you-go)

| Componente (R$ mil/mês) | Implantação · 5.000 | Ano 1 · 25.000 | Ano 2 · 100.000 | Ano 3 · 250.000 | Ano 4 · 500.000 | Ano 5 · 1.000.000 |
|---|---:|---:|---:|---:|---:|---:|
| SQL computo | 5,9 | 8,9 | 35,7 | 59,5 | 95,2 | 119,0 |
| SQL storage+backup | 0,0 | 0,0 | 0,1 | 0,1 | 0,2 | 0,4 |
| DocumentDB | 2,6 | 2,6 | 5,3 | 10,7 | 21,5 | 22,6 |
| Container Apps | 0,5 | 0,5 | 1,2 | 1,6 | 2,7 | 4,5 |
| Service Bus | 0,1 | 0,1 | 0,1 | 4,0 | 4,0 | 4,0 |
| Storage (ADLS/Blob) | 0,0 | 0,1 | 0,2 | 0,6 | 1,2 | 2,5 |
| Log Analytics | 0,2 | 0,3 | 0,9 | 2,1 | 4,1 | 8,0 |
| Front Door | 0,2 | 0,2 | 0,3 | 2,1 | 2,2 | 2,4 |
| Web PubSub + App Config + Key Vault | 0,5 | 0,5 | 0,5 | 0,5 | 0,5 | 0,5 |
| Redis | 0,0 | 0,0 | 0,0 | 0,0 | 0,6 | 1,0 |
| **Total produção** | **10,0** | **13,3** | **44,3** | **81,2** | **132,2** | **164,9** |
| R$ por UC/mês | 2,00 | 0,53 | 0,44 | 0,32 | 0,26 | 0,16 |
| _SQL: vCores primário + réplicas_ | 4 | 6 | 12 + 1×12 | 20 + 1×20 | 32 + 1×32 | 40 + 1×40 |
| _DocumentDB (HA)_ | M30 | M30 | M40 | M50 | M60 | M60 |
| _Dados SQL / DocumentDB (GB)_ | 5 / 4 | 7 / 22 | 15 / 87 | 29 / 218 | 53 / 435 | 100 / 870 |
| _Log Analytics (GB/mês)_ | 6 | 12 | 34 | 78 | 151 | 298 |

Acumulado anos 1–5: **R$ 5,23 mi**

### Comparação com o e-mail (R$ mil/mês)

| Degrau | E-mail: base única GP | E-mail: evolutiva | Modelo base | Modelo base + reserva 3a | Modelo conservador |
|---|---:|---:|---:|---:|---:|
| Implantação · 5.000 | 6,2 | 6,2 | 7,0 | 5,3 | 10,0 |
| Ano 1 · 25.000 | 11,4 | 11,4 | 10,1 | 6,8 | 13,3 |
| Ano 2 · 100.000 | 22,9 | 31,9 | 17,1 | 10,5 | 44,3 |
| Ano 3 · 250.000 | 43,8 | 61,8 | 32,3 | 22,4 | 81,2 |
| Ano 4 · 500.000 | 71,0 | 112,5 | 64,8 | 38,7 | 132,2 |
| Ano 5 · 1.000.000 | 108,0 | 172,9 | 98,1 | 58,8 | 164,9 |
| **Acumulado 5 anos (R$ mi)** | 3,09 | 4,69 | 2,67 | 1,65 | 5,23 |

### Só o banco: tiers do Azure SQL com o mesmo dimensionamento (cenário base, R$ mil/mês)

| Tier | 5.000 | 25.000 | 100.000 | 250.000 | 500.000 | 1.000.000 |
|---|---:|---:|---:|---:|---:|---:|
| General Purpose (licença incluída) | 3,4 | 6,7 | 13,4 | 20,1 | 53,7 | 80,7 |
| General Purpose (Azure Hybrid Benefit) | 2,5 | 5,0 | 10,0 | 15,0 | 40,0 | 60,1 |
| Hyperscale | 3,0 | 6,0 | 11,9 | 17,9 | 47,6 | 71,5 |
| Hyperscale + reserva 3 anos | 1,3 | 2,7 | 5,4 | 8,1 | 21,5 | 32,2 |
| Business Critical (licença incluída) | 8,2 | 16,4 | 32,7 | 49,1 | 65,5 | 98,3 |

### Stamp multi-tenant (clientes pequenos somados, R$/mês)

| UCs no stamp | Padrão | R$/UC | Enxuto (curva no SQL) | R$/UC |
|---:|---:|---:|---:|---:|
| 100 | 6.971 | 69,71 | 4.205 | 42,05 |
| 1.000 | 6.975 | 6,97 | 4.209 | 4,21 |
| 5.000 | 6.991 | 1,40 | 4.225 | 0,85 |
| 20.000 | 10.027 | 0,50 | 7.261 | 0,36 |

### Plataforma compartilhada (produção)

| Item | R$/mês |
|---|---:|
| DataHub: Container Apps | 463 |
| DataHub: DocumentDB M30 HA (Curated) | 2.805 |
| DataHub: ADLS (2 TB, 30% hot) | 268 |
| DataHub: Service Bus Standard | 139 |
| DataHub: Synapse serverless (1 TB lido) | 53 |
| DataHub: Log Analytics (15 GB) | 405 |
| DataHub: Key Vault + App Config | 232 |
| Log Audit (meta do PRD, 10 tenants) | 3.000 |
| Container Registry Standard | 119 |
| **Total** | **7.483** |

### Não produção do produto

| Item | R$/mês |
|---|---:|
| HML: SQL Hyperscale 2 vCores | 2.997 |
| HML: DocumentDB M30 sem HA | 1.299 |
| QA/HML: Container Apps | 463 |
| QA efêmero: SQL Hyperscale 2 vCores, 8 h/dia útil | 717 |
| Service Bus, App Config Dev, Key Vault, logs | 430 |
| **Total** | **5.906** |

### Visão programa: stamp dedicado (base) + plataforma compartilhada + não produção (R$ mil/mês)

| Degrau | Stamp (PAYG) | Plataforma | Não produção | **Total** | Total com reserva 3a no SQL |
|---|---:|---:|---:|---:|---:|
| Implantação · 5.000 | 7,0 | 7,5 | 5,9 | **20,4** | 18,7 |
| Ano 1 · 25.000 | 10,1 | 7,5 | 5,9 | **23,5** | 20,2 |
| Ano 2 · 100.000 | 17,1 | 7,5 | 5,9 | **30,5** | 23,9 |
| Ano 3 · 250.000 | 32,3 | 7,5 | 5,9 | **45,6** | 35,8 |
| Ano 4 · 500.000 | 64,8 | 7,5 | 5,9 | **78,2** | 52,0 |
| Ano 5 · 1.000.000 | 98,1 | 7,5 | 5,9 | **111,5** | 72,2 |

### Preço unitário de referência

| Recurso | R$/mês |
|---|---:|
| 1 vCore Hyperscale (PAYG / reserva 1a / 3a) | 1.487 / 967 / 669 |
| 1 vCore General Purpose (licença incluída / AHB) | 1.668 / 1.239 |
| 1 vCore Business Critical (licença incluída) | 4.085 |
| DocumentDB M30 com HA (2 nós) | 2.548 |
| DocumentDB M40 com HA (2 nós) | 5.095 |
| DocumentDB M50 com HA (2 nós) | 10.190 |
| DocumentDB M60 com HA (2 nós) | 20.380 |
| Service Bus Premium 1 MU | 3.974 |
| Front Door Standard / Premium (base) | 205 / 1.937 |
| Fabric F2 / F4 ligado 24×7 | 2.400 / 4.799 |
| Log Analytics, por GB ingerido (Analytics / Basic) | 27,00 / 5,87 |
