# Reunião de produtos — planejamento 2027 — 2026-12-09

- **Quando:** 2026-12-09, 10:00–12:16 (Ursa Maior, Sala 01 + Teams)
- **Convidados:** William Machado (Product Manager), Pedro Kalva, Luciano Benelli, Vicente Fritzen da Silva
- **Objetivo:** planejar os produtos da unidade UFO para 2027 e a arquitetura das soluções.
- **Material de origem:**
  - Transcrição automática do Teams: `UFO - Planejamento 2027 - Produto-20261209_101120-Gravação de Reunião-pt-BR.vtt` (2h16, sem identificação de quem fala; termos técnicos deformados)
  - E-mail de William Machado, "RES: UFO - Planejamento 2027 - Produto" (2026-12-09 14:47): projeção de UCs, estimativa de custos e alternativas de deployment

> **Como ler.** A transcrição não identifica quem fala; só atribuímos uma fala quando o nome aparece no texto. Minutos entre colchetes (`[00:16]`) apontam o trecho da gravação. Valores e nomes com "?" vieram de trechos deformados. **Fato** = dito na reunião ou no e-mail; **proposta** = sugestão ainda sem decisão.
>
> **Atenção a um nome:** na reunião, "Fabric" (transcrito como "febre"/"fábrica") é a **fábrica de software com IA e esteira de deploy** da empresa, não o Microsoft Fabric de dados.

## Resumo

1. **Portfólio 2027:**
   - Foco: BEN Retail (baixa tensão), novo ETRM e plataforma de dados (DataHub).
   - Construir o BEN Retail; BEN Commerce citado "em tese" para 2027.
   - Reescrever o ETRM, possivelmente a partir do "v0" do BEN Retail.
   - Remodelar o BEN4U e reestruturar o BEN para alta tensão.
   - Revisar a base do iDEA.
   - Implantar o Log Audit e migrar para ele os logs do ETRM.
2. **BEN Retail tem de ser enxuto ("ETRM capado"):**
   - Automação total, sem publicação de contrato.
   - Processamento por gatilhos e filas, com uma tela única por competência.
   - Integrações com a CCEE ficam no FlowCollector ou no Hub.
3. **Escala com custo proporcional:**
   - A abertura da baixa tensão é em nov/2027, mas a operação real começa em 2028, com 10 a 20 mil UCs.
   - Os clientes planejam chegar a 1 milhão de UCs em 5 anos.
   - Daí a ideia de uma arquitetura **evolutiva/híbrida**: começar sem réplica e ligar recursos conforme a carteira cresce.
   - O e-mail lista as modalidades e estima custos.
4. **Base de leitura é o ponto mais crítico:**
   - As opções são réplica nativa do SQL, base indexada alimentada por fila (modelo do Log Audit) e Synapse/Parquet.
   - Também se propôs tirar o histórico fechado (M-2) da base transacional.
   - Não houve decisão.
5. **Plataforma de dados comum (Data Lake/Hub):**
   - Houve concordância em centralizar o que pode ser centralizado: tarifas, PLD (menos a projeção), empresas e siglas.
   - Ficaram em aberto o dono da informação, a LGPD para pessoa física e o isolamento entre clientes.
6. **Engenharia:**
   - Nada novo em VM; usar SQL gerenciado.
   - CI/CD sem acesso manual à produção.
   - A fábrica de software com IA tem piloto previsto para janeiro de 2027.

## Pontos por produto

### BEN Retail (baixa tensão)
- **Escopo:** baixa tensão, foco em volume, cobrindo da medição ao faturamento [00:14]. Não faz papel de gestora: análise de viabilidade de migração, proposta e fluxo comercial ficam no BEN [01:34–01:36]. "Ele é um ETRM extremamente capado" [00:16].
- **Operação:**
  - Automação e integração totais [00:16].
  - O contrato vira cadastro, sem publicação; o ciclo mensal anda sem aprovação [00:16, 00:32].
  - A decisão de faturar continua manual [00:32–00:34].
- **Aprovação (sem consenso):**
  - Uma proposta é aprovar só mudança de regra (preço, quantidade), como aditivo, por alçada ou impacto financeiro [00:28–00:32].
  - Reajuste semiautomático, com aprovação se o valor for alto [00:42].
- **Telas:** tela única por competência, "começa com 100% pendente e o negócio é ficar vazio" [00:52]. O usuário precisa saber o que ainda está processando: protótipo com sino e relógio [00:56]. Unidade em kW, não MW [00:54].
- **Integrações:** CCEE fica no FlowCollector; cadastros ficam no Hub; log vai para o Log Audit [00:24].
- **Stack proposta:**
  - Containers (.NET, React) com autoscale por fila (KEDA) e SQL Server.
  - NoSQL só para curvas de 5 min/horárias, em JSON por contrato e competência.
  - Blob Storage para arquivos e anexos [00:18–00:40].
- **Mercado e volume:**
  - Abertura da baixa tensão em nov/2027; operação real em 2028 [01:14].
  - Início estimado de 10 a 20 mil UCs [01:14].
  - Enel e Neoenergia enviaram planos de evolução para 5 anos [01:14].
- **Viabilidade comercial:** custo por UC precisa ser viável ("montando um caminhão para milhões para um cliente que no começo vai ter 20 mil") [01:14]. Houve a opinião de que o produto será vendido a "3 ou 4 clientes, e olhe lá" [01:18].
- **Origem e fronteiras:**
  - Proposta: nascer enxuto como "v0" e fazer um "fork em Y" para o ETRM [01:30].
  - Contraponto: nascer do ETRM, que já tem contratos [01:32].
  - Limites entre BEN Retail, ETRM e BEN a definir [01:28–01:30].

### ETRM
- **Reescrita em 2027:**
  - Possível começar a partir do core e da arquitetura do BEN Retail [00:02, 00:54].
  - Divergência: compartilhar o código do core ou só a ideia [00:14].
  - A estrutura de dados atual é "muito pesada"; o conceito de publicar precisa ser reavaliado [01:44–01:46].
  - A reescrita deve passar pela fábrica de software com IA [01:44].
- **Problemas atuais:**
  - Escritas travam leituras, mesmo com NOLOCK [00:20]. Há lock escalation, e o usuário "não consegue nem entrar" [00:52].
  - O sistema fica mais lento a cada versão [00:16]. Há regras de negócio que não se usam mais [01:20].
- **Ganhos estimados:**
  - Abrir uma tela financeira poderia cair de 20 min para cerca de 1,5 min [01:20].
  - Log e dados horários ocupam 99,9% do espaço [01:24].
- **Teste:** geração de Balanço no padrão novo (transação só no fim) "funciona muito bem" [00:48].

### BEN, BEN4U, BEN Commerce
- **BEN:** cuida do relacionamento com o consumidor; será reestruturado para alta tensão, com o comercial e a viabilidade de migração [01:32–01:36]. O middle market seria atendido por "BEN + ETRM" [01:40].
- **BEN4U:** precisa ser remodelado para operar com milhões de UCs [00:34]. Estudo pedido [00:56].
- **Trecho "bem vpay" [00:00]:** a transcrição sugeria "BEN Pay", mas esse produto não existe (correção de Vicente, 2026-12-09). Leitura correta a confirmar.
- **BEN Commerce:** fluxo comercial e de propostas, "em tese" em 2027 [00:00].

### iDEA
- Já tem problema com dados de 5 min e horários em SQL [00:18, 00:58].
- **Proposta:** base mensal separada da base de 5 min/horária [00:56]. Avaliar Synapse ou outro tipo de banco [01:46].
- Entrar no "balaio" de revisão de todos os produtos [01:46].

### Log Audit
- **Como funciona:** grava em SQL transacional e em Synapse/Parquet [01:16]. A biblioteca NuGet grava direto no Service Bus, sem passar pela API [02:12].
- **Estado:** desenvolvido, mas ainda não implantado por falta de permissão de deploy [01:48]. Candidato a piloto da esteira [02:10].
- **Instâncias:** compartilhado para clientes pequenos, separado para grandes (combinado anterior) [01:56].
- **Migração dos logs do ETRM:**
  - De-para dos tipos de log.
  - Troca na classe única de log de erro e nos pontos centrais.
  - Flag liga/desliga com gravação dupla; depois de validado, desligar no ETRM [02:08–02:16].
- **Segurança:** JWT com claims de permissão e tenant; pentest com usuário sem permissão [01:58–02:00].
- **Pendentes:** filtro por empresa, tratamento de falha e teste de carga de 10 a 20 mil eventos [02:00–02:12].

### Loader
- Hoje é feito sob medida para o ETRM tradicional [01:42].
- **Proposta para o novo ETRM:**
  - Importação e exportação em toda tela, usando a mesma API (API first).
  - Carga agendada.
  - Aprovação em massa ("selecionar todos", como no Gmail) [01:42–01:44].
- **Permissões:** atribuídas pelo token; a ida do ETRM para o Loader pelo token ainda não está pronta [02:00].

## Arquitetura discutida

### Plataforma de dados comum
- **Proposta:** plataforma gerenciada e governada para dados repetidos entre aplicações: empresas (Receita Federal), PLD, tarifas, dados da CCEE [00:07–00:10].
  - ID universal (GUID), com extensão por instância [00:08].
  - Hoje o InfoMercado vai inteiro para a base de cada cliente, que usa cerca de 10% [00:12].
- **Concordância:** centralizar "dados que podem ser centralizados" [00:10]:
  - tarifas;
  - PLD, menos a projeção;
  - empresas e siglas.
- **Proposta:** levar também leituras e consumo de UC para a plataforma, pelo volume e para gerar insights e análises com IA [00:10].
- **Objeções:**
  - Compartilhar dado de um cliente com outro [00:10].
  - Quem é o dono da informação [00:08].
  - LGPD para pessoa física [00:14].
- **Resposta às objeções:** plataforma apartada, acessada "como na CCEE: com chave e certificado, pega só a sua porção" [01:26]. Governança, auditoria e data mesh [00:10].
- **Caso a tratar:** empresa em migração com sigla provisória e CNPJ duplicado [00:12].

### Base de leitura (ponto crítico, sem decisão)
- **Réplica nativa do SQL:** mesma estrutura; todas as telas leem da réplica; fim do NOLOCK; defasagem de milissegundos [00:20–00:52, 01:08].
  - Objeção: custo da segunda instância ("dificilmente vou conseguir aprovar") [00:58, 01:12].
- **Base transacional de inserção + base indexada alimentada por fila (modelo Log Audit):** documento pronto (DTO), paginado e filtrado, sem join [00:26, 01:00–01:06, 01:10].
  - Objeções: como modelar consultas combinadas; o dado do mês "muda o tempo todo" [01:04, 01:10].
- **Synapse/Parquet como base de leitura ou analítica:** ligar só para clientes grandes [01:06–01:18].
- **Histórico fechado (M-2) fora da base transacional:** proposta de levar para uma base "estática" de consulta [01:10–01:12].
- "É um dos pontos mais críticos da solução como um todo" [01:02].

### Escala, tenancy e custo
- **Divergência:** uma instância por cliente no BEN Retail [00:16] × produto preparado para multi-tenant desde o início [00:05–00:07].
- **Proposta (arquitetura híbrida):** multi-tenant para pequenos, dedicado sem réplica, dedicado com réplica [01:20]. Réplica ligada por configuração acima de um limite; 500 mil UCs foi chute [01:20, 01:44].
- **Multi-tenant exige isolamento no núcleo:** "se depender do desenvolvedor colocar o WHERE, a gente está ferrado" [01:26].
- **Middle market:** autoimplantação (Paradigma Academy + Loader), ativação em multi-tenant e opcionais pagos, como AD [01:38–01:40].
- **SQL gerenciado (PaaS), nada novo em VM** [01:18]. Hyperscale "parece mais barato e escala sozinho"; o custo da replicação vem da estrutura e do backup [01:22–01:24].

### Processamento e eventos
- **Gatilhos no lugar de publicar** [00:34]:
  - O gatilho cai numa fila geral.
  - Da fila geral vai para filas especializadas: reajuste, medição, relatório, ERP.
  - Uma fila leve atende cadastros simples [00:56].
- **Escala e suporte:** autoscale por tamanho de fila (KEDA) e painel de filas para o suporte [00:36–00:38].
- **Cada processo** [00:22–00:50]:
  1. Aloca o contrato.
  2. Lê os dados.
  3. Processa em tabelas temporárias.
  4. Compara hash e grava só o que mudou.
  5. Fecha uma transação curta no fim.
- "O sistema é tudo orientado a eventos" [01:22]. API first [01:02, 01:42].

### Engenharia, segurança e IA
- **Fábrica de software com IA ("Fabric") e esteira de deploy:**
  - A criação inicial do produto é feita fora da fábrica, na máquina do arquiteto, seguindo as diretrizes da empresa.
  - Depois, a fábrica faz o resto. A maior vantagem é o deploy [01:46–01:48].
  - Recursos padrão (SQL, front, Container Apps) entram direto; outros, como Synapse, pedem aprovação [01:48].
  - Piloto em janeiro de 2027 [01:54].
- **Produção:** "tem que parar com esse negócio de tocar a mão de produção" [01:28].
- **Segurança:** monitorar chamadas, com IA como segundo nível de segurança, sem perder desempenho [01:28].

## Do e-mail de William Machado (2026-12-09)

**Projeção de UCs (hipótese; referência Enel):**

| Implantação | Ano 1 | Ano 2 | Ano 3 | Ano 4 | Ano 5 |
|---|---|---|---|---|---|
| 5.000 | 25.000 | 100.000 | 250.000 | 500.000 | 1.000.000 |

**Custo mensal estimado de infraestrutura de produção (R$):**

| UCs | Base única (GP) | SQL Standard + replicação | SQL Enterprise + Always On | Business Critical | Evolutiva (GP + Hyperscale) |
|---|---|---|---|---|---|
| 5.000 | 6.200 | 12.100 | 20.800 | 10.800 | 6.200 |
| 25.000 | 11.400 | 14.300 | 23.000 | 20.600 | 11.400 |
| 100.000 | 22.900 | 28.700 | 46.100 | 41.300 | 31.900 |
| 250.000 | 43.800 | 46.500 | 72.500 | 80.500 | 61.800 |
| 500.000 | 71.000 | 80.000 | 123.300 | 126.400 | 112.500 |
| 1.000.000 | 108.000 | 115.000 | 167.000 | 182.500 | 172.900 |
| **5 anos** | **3,09 mi** | **3,41 mi** | **5,18 mi** | **5,42 mi** | **4,69 mi** |

- Os valores são **referenciais**: análise preliminar com apoio de IA, sem as condições comerciais e de licenciamento da Paradigma. As alternativas não têm capacidade nem disponibilidade equivalentes. A validação fica com a Infraestrutura.
- **Modalidades de deployment** a suportar:
  - multi-tenant (clientes menores);
  - dedicado sem réplica;
  - dedicado com réplica;
  - dedicado com múltiplas réplicas e processamento segregado;
  - bases indexadas como alternativa ou complemento à replicação.
- O produto nasce preparado e evolui sem refatoração. "Não precisamos provisionar, desde o início, infraestrutura para 1 milhão de UCs para um cliente que começa com 5 mil."

## Decisões e consensos

| Item | Origem |
|---|---|
| Novos produtos não usam SQL em VM; SQL gerenciado | [01:18] |
| Centralizar tarifas, PLD (menos a projeção), empresas e siglas numa plataforma de dados | [00:10] |
| BEN Retail sem publicação no dia a dia; gatilhos e filas no lugar | [00:28–00:34] |
| Integrações CCEE fora do BEN Retail (FlowCollector/Hub); log no Log Audit | [00:24] |
| BEN Retail é baixa tensão; comercial e viabilidade de migração ficam no BEN | [01:34–01:36] |
| Arquitetura preparada para várias modalidades de deployment, sem refatoração | E-mail |
| Log Audit: compartilhado para pequenos, separado para grandes; gravação via Service Bus | [01:56, 02:12] |

## Ações

| Ação | Responsável | Prazo |
|---|---|---|
| Levantar com a Infraestrutura: custos efetivos por alternativa; licenciamento SQL; VM × Azure SQL (GP, BC, Hyperscale); multi × single-tenant; evolução sem réplica → com réplica; bases indexadas para grids; testes de capacidade por volume; custo por UC; custo operacional | Pedro Kalva, Luciano Benelli, Vicente Fritzen da Silva (pedido do William) | A CONFIRMAR |
| Consolidar benefícios técnicos, financeiros, operacionais e comerciais para levar ao CTO (Rodrigo Werlang) | Mesmos | A CONFIRMAR |
| Definir o limite de volume para ligar a réplica e testar o sistema com ela desligada | A CONFIRMAR, com Rodrigo | A CONFIRMAR |
| Fechar a arquitetura do BEN Retail em consenso, a partir do PDF apresentado | Grupo | A CONFIRMAR |
| Estudo de BEN4U e iDEA: base mensal × 5 min/horária | A CONFIRMAR | A CONFIRMAR |
| Elencar o que o novo ETRM precisa ter e como começar a reescrita | Grupo | A CONFIRMAR |
| Log Audit: esteira de deploy, teste de carga, claims de permissão, migração dos logs do ETRM com flag | A CONFIRMAR | A CONFIRMAR |
| Piloto da fábrica de software com IA | Grupo | jan/2027 |
| Reuniões mais frequentes até o fim do ano (~quinzenal) | Grupo | dez/2026 |

## Questões em aberto

- [ ] Base de leitura: réplica SQL, base indexada, Synapse ou combinação por modalidade?
- [ ] Limite de UCs para ligar a réplica; como o sistema se comporta com ela desligada.
- [ ] Multi-tenant × instância por cliente no BEN Retail; isolamento de tenant no núcleo.
- [ ] Fronteiras entre BEN Retail, ETRM e BEN; "fork em Y" × nascer do ETRM.
- [ ] Aprovação no BEN Retail: alçadas, aditivo × contrato novo, renovação automática.
- [ ] Plataforma de dados: dono da informação, LGPD de pessoa física, sigla provisória e CNPJ duplicado.
- [ ] Custos reais: licenciamento, backup e retenção na réplica, custo por UC.
- [ ] iDEA: Synapse ou outro banco; separar dados mensais e de 5 min.
- [ ] Qual produto pilota a fábrica de software com IA: BEN Retail ou Log Audit?
