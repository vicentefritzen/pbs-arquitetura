Fixo mensal (plataforma + não produção): R$ 13.389. Pré-operação: stamp mínimo + fixo = R$ 20.367/mês, sem UC faturando.

### Custo de infraestrutura por UC/mês (R$), por ano

| Ano | UCs (início → fim) | Base, 1 cliente paga o fixo | Base, fixo ÷ 3 clientes | Base + reserva 3a no SQL, fixo ÷ 3 | Conservador, fixo ÷ 3 |
|---|---|---:|---:|---:|---:|
| 1 | 5.718 → 25.000 | 4,08 → 0,94 (méd. 1,76) | 2,52 → 0,58 (méd. 1,09) | 1,95 → 0,45 (méd. 0,84) | 3,05 → 0,71 (méd. 1,32) |
| 2 | 28.062 → 100.000 | 0,95 → 0,30 (méd. 0,49) | 0,63 → 0,22 (méd. 0,34) | 0,46 → 0,15 (méd. 0,24) | 0,84 → 0,49 (méd. 0,49) |
| 3 | 107.935 → 250.000 | 0,33 → 0,18 (méd. 0,22) | 0,25 → 0,15 (méd. 0,17) | 0,18 → 0,11 (méd. 0,12) | 0,56 → 0,34 (méd. 0,41) |
| 4 | 264.866 → 500.000 | 0,18 → 0,16 (méd. 0,14) | 0,15 → 0,14 (méd. 0,12) | 0,11 → 0,09 (méd. 0,08) | 0,41 → 0,27 (méd. 0,34) |
| 5 | 529.732 → 1.000.000 | 0,17 → 0,11 (méd. 0,14) | 0,15 → 0,10 (méd. 0,12) | 0,10 → 0,06 (méd. 0,08) | 0,30 → 0,17 (méd. 0,22) |
| **Equilíbrio 60 meses** | | **0,18** | **0,15** | **0,10** | **0,30** |

### Dimensionar pela demanda × pela meta do ano (cenário base, fixo ÷ 3)

| Modo | Infra 60 meses (R$ mi) | Equilíbrio R$/UC-mês |
|---|---:|---:|
| Acompanha a demanda (ajuste mensal de vCores) | 2,39 | 0,15 |
| Meta do fim do ano desde o 1º mês (critério do e-mail) | 2,94 | 0,18 |

### Formatos de cobrança da parcela de infra (cenário base, fixo ÷ 3)

| Formato | Valor (R$) | Déficit acumulado máximo | Acumulado fica positivo a partir do mês |
|---|---|---:|---:|
| A. Valor único por UC | R$ 0,15 por UC/mês nos 60 meses | R$ 336.605 | 60 |
| B. Mensalidade mínima + valor único por UC | R$ 14.421/mês + R$ 0,09 por UC/mês | R$ 6.785 | 60 |
| C. Mensalidade mínima + faixas progressivas | R$ 11.441/mês (até 5.000 UCs) + por UC adicional: 5.000–25.000: 0,16 · 25.000–100.000: 0,09 · 100.000–250.000: 0,10 · 250.000–500.000: 0,13 · 500.000–1.000.000: 0,07 | R$ 54.997 | 60 |

Formato C: faixas = custo marginal entre degraus × 1,02 (fator que fecha os 60 meses).

### Ilustração: valor por UC se a infra for X% do preço (A CONFIRMAR com Comercial)

| Infra como % do preço | Ano 1 (méd.) | Ano 5 (méd.) | Valor único 60 meses |
|---|---:|---:|---:|
| 10% | 10,90 | 1,24 | 1,47 |
| 15% | 7,27 | 0,82 | 0,98 |
| 20% | 5,45 | 0,62 | 0,74 |
| 30% | 3,63 | 0,41 | 0,49 |
