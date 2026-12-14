"""Modelo de custo de infraestrutura Azure do BEN Retail por degrau de rampa.

Uso:
    python3 modelo_custos.py            # imprime as tabelas em Markdown
    python3 modelo_custos.py --csv out  # grava também out-*.csv

Preços: snapshot da Azure Retail Prices API (BRL, Brazil South, preço de lista)
em precos-azure-brazilsouth-2026-12-11.json. Para atualizar: coletar_precos.py.

Tudo o que está em PREMISSAS é hipótese de dimensionamento, não medição.
Cada uma precisa ser confirmada em teste de carga ou com a Infraestrutura.
"""

from __future__ import annotations

import csv
import json
import math
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SNAPSHOT = AQUI / "precos-azure-brazilsouth-2026-12-11.json"
_snap = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
P = {k: v["preco"] for k, v in _snap["itens"].items()}
H = _snap["horas_mes"]  # 730 h/mês
DIA = H / 24

# Reserva: o preço vem total do prazo, por vCore-hora de 1 unidade.
P["sql_hs_vcore_h_ri1a"] = P["sql_hs_vcore_ri1a"] / 8760
P["sql_hs_vcore_h_ri3a"] = P["sql_hs_vcore_ri3a"] / 26280
P["sql_gp_vcore_h_ri1a"] = P["sql_gp_vcore_ri1a"] / 8760
P["sql_gp_vcore_h_ri3a"] = P["sql_gp_vcore_ri3a"] / 26280
P["sql_bc_vcore_h_ri1a"] = P["sql_bc_vcore_ri1a"] / 8760

DOCDB = {t: P[f"docdb_{t}_no_h"] for t in ("m30", "m40", "m50", "m60", "m80")}


# --------------------------------------------------------------------------
# PREMISSAS (A CONFIRMAR) — por degrau de UCs
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Premissas:
    nome: str
    # Azure SQL Hyperscale: vCores do primário por degrau de UCs.
    sql_vcores: dict[int, int]
    # A partir de quantas UCs liga a réplica (T2): 1 réplica HA legível, mesmo tamanho.
    replica_a_partir: int
    # DocumentDB (curvas): tier por degrau; sempre com HA em produção.
    docdb_tier: dict[int, str]
    # Fração de UCs com medição de 5 min (medidor inteligente). Hoje ~5% em BT.
    frac_telemetria: float
    # Container Apps: vCPU sempre ligados da API (2 GiB por vCPU).
    api_vcpu: dict[int, float]
    # Workers (KEDA): vCPU-segundo por UC por mês (ingestão + fechamento + reprocessamento).
    worker_vcpu_s_por_uc: float
    # Log Analytics: GB/mês = fixo + MB por UC.
    log_gb_fixo: float = 5.0
    log_mb_por_uc: float = 0.1
    # Service Bus: operações por UC por mês; Premium a partir de N UCs.
    sb_ops_por_uc: int = 200
    sb_premium_a_partir: int = 250_000
    # Front Door Premium (WAF gerenciado, Private Link) a partir de N UCs.
    afd_premium_a_partir: int = 250_000
    # Redis por degrau (None = desligado).
    redis: dict[int, str | None] = field(default_factory=dict)
    # Tamanho do banco SQL: fixo + KB por UC (cadastro + 3 competências).
    sql_gb_fixo: float = 5.0
    sql_kb_por_uc: float = 100.0
    # DocumentDB: KB armazenados por UC-mês e meses quentes.
    kb_curva_5min_uc_mes: float = 50.0   # formato "diário" compactado
    kb_curva_horaria_uc_mes: float = 4.0  # curva horária (medida ou perfil)
    meses_quentes_docdb: int = 13
    fator_indice_docdb: float = 1.3
    # Blob/ADLS: documentos fiscais por UC-mês (PDF, XML, boleto), 12 meses acumulados.
    kb_documentos_uc_mes: float = 150.0
    kb_parquet_5min_uc_mes: float = 30.0
    kb_bruto_5min_uc_mes: float = 100.0
    # LTR: 12 mensais + 5 anuais, backup comprimido a 50%.
    ltr_copias: int = 17
    ltr_compressao: float = 0.5


DEGRAUS = [
    ("Implantação", 5_000),
    ("Ano 1", 25_000),
    ("Ano 2", 100_000),
    ("Ano 3", 250_000),
    ("Ano 4", 500_000),
    ("Ano 5", 1_000_000),
]

BASE = Premissas(
    nome="Base",
    sql_vcores={5_000: 2, 25_000: 4, 100_000: 8, 250_000: 12, 500_000: 16, 1_000_000: 24},
    replica_a_partir=500_000,
    docdb_tier={5_000: "m30", 25_000: "m30", 100_000: "m30", 250_000: "m40", 500_000: "m40", 1_000_000: "m50"},
    frac_telemetria=0.10,
    api_vcpu={5_000: 1, 25_000: 1, 100_000: 2, 250_000: 2, 500_000: 3, 1_000_000: 4},
    worker_vcpu_s_por_uc=5,
    redis={500_000: "c1", 1_000_000: "c2"},
)

CONSERVADOR = replace(
    BASE,
    nome="Conservador",
    sql_vcores={5_000: 4, 25_000: 6, 100_000: 12, 250_000: 20, 500_000: 32, 1_000_000: 40},
    replica_a_partir=100_000,
    docdb_tier={5_000: "m30", 25_000: "m30", 100_000: "m40", 250_000: "m50", 500_000: "m60", 1_000_000: "m60"},
    frac_telemetria=1.0,
    worker_vcpu_s_por_uc=15,
    log_mb_por_uc=0.3,
)


# --------------------------------------------------------------------------
# Cálculo por componente (R$/mês)
# --------------------------------------------------------------------------
def sb_standard(ops_milhoes: float) -> float:
    """Service Bus Standard: base + operações em faixas (13 mi grátis)."""
    custo = P["sb_std_base_mes"]
    faixas = [(13, 100, P["sb_std_ops_13m"]), (100, 2500, P["sb_std_ops_100m"]), (2500, math.inf, P["sb_std_ops_2500m"])]
    for ini, fim, preco in faixas:
        if ops_milhoes > ini:
            custo += (min(ops_milhoes, fim) - ini) * preco
    return custo


def sql_hyperscale(vcores: int, replicas: int, dados_gb: float, pr: Premissas, preco_vcore: float) -> dict:
    computo = vcores * (1 + replicas) * preco_vcore * H
    storage = dados_gb * P["sql_hs_storage_gb"]
    backup = dados_gb * P["sql_hs_backup_lrs_gb"]  # premissa: backup ≈ 1× o dado
    ltr = dados_gb * pr.ltr_compressao * pr.ltr_copias * P["sql_hs_ltr_lrs_gb"]
    return {"SQL computo": computo, "SQL storage+backup": storage + backup + ltr}


TAMANHOS_HS = (2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 24, 32, 40, 64, 80)


def _interp(tabela: dict[int, float], n: float) -> float:
    """Interpolação linear entre os degraus; fora da faixa, usa a ponta."""
    pts = sorted(tabela.items())
    if n <= pts[0][0]:
        return pts[0][1]
    for (n0, v0), (n1, v1) in zip(pts, pts[1:]):
        if n <= n1:
            return v0 + (v1 - v0) * (n - n0) / (n1 - n0)
    return pts[-1][1]


def _degrau_acima(tabela: dict, n: float):
    """Valor do menor degrau >= n (provisiona antes da demanda)."""
    for chave in sorted(tabela):
        if n <= chave:
            return tabela[chave]
    return tabela[max(tabela)]


def _vigente(tabela: dict, n: float):
    """Valor do maior degrau <= n (liga quando atinge o degrau); None abaixo do primeiro."""
    chaves = [k for k in sorted(tabela) if k <= n]
    return tabela[chaves[-1]] if chaves else None


def vcores_sql(pr: Premissas, n: float) -> int:
    alvo = _interp(pr.sql_vcores, n)
    return next(t for t in TAMANHOS_HS if t >= alvo - 1e-9)


def stamp_dedicado(n: float, pr: Premissas, reserva: str = "payg") -> dict:
    """Custo mensal do stamp para n UCs. Em degraus da rampa, reproduz as premissas exatas;
    entre degraus, interpola vCores e API e liga o restante por limite."""
    preco_vcore = {"payg": P["sql_hs_vcore_h"], "ri1a": P["sql_hs_vcore_h_ri1a"], "ri3a": P["sql_hs_vcore_h_ri3a"]}[reserva]
    c: dict[str, float] = {}

    # T1 — Azure SQL Hyperscale (+ T2 réplica quando ligada)
    vcores = vcores_sql(pr, n)
    replicas = 1 if n >= pr.replica_a_partir else 0
    dados_sql = pr.sql_gb_fixo + n * pr.sql_kb_por_uc / 1024**2
    c.update(sql_hyperscale(vcores, replicas, dados_sql, pr, preco_vcore))

    # T1 — DocumentDB (curvas), HA = 2 nós
    tier = _degrau_acima(pr.docdb_tier, n)
    kb_mes = n * (pr.frac_telemetria * pr.kb_curva_5min_uc_mes + pr.kb_curva_horaria_uc_mes)
    docdb_gb = kb_mes * pr.meses_quentes_docdb * pr.fator_indice_docdb / 1024**2
    c["DocumentDB"] = 2 * DOCDB[tier] * H + 2 * docdb_gb * P["docdb_storage_gb"]

    # Container Apps (Consumption): API sempre ligada + workers por UC
    vcpu_s_api = math.ceil(_interp(pr.api_vcpu, n) * 2) / 2 * H * 3600
    vcpu_s_wrk = n * pr.worker_vcpu_s_por_uc
    vcpu_s = vcpu_s_api + vcpu_s_wrk
    c["Container Apps"] = vcpu_s * P["aca_consumo_vcpu_s"] + 2 * vcpu_s * P["aca_consumo_mem_gib_s"]

    # Service Bus
    ops_mi = n * pr.sb_ops_por_uc / 1e6
    c["Service Bus"] = P["sb_premium_mu_h"] * H if n >= pr.sb_premium_a_partir else sb_standard(ops_mi)

    # Blob/ADLS: documentos (12 meses, cool) + bruto e Parquet de 5 min (12 meses)
    docs_gb = n * pr.kb_documentos_uc_mes * 12 / 1024**2
    tel_gb = n * pr.frac_telemetria * (pr.kb_parquet_5min_uc_mes + pr.kb_bruto_5min_uc_mes) * 12 / 1024**2
    escritas = n * 40  # premissa: ~40 escritas de arquivo por UC-mês
    c["Storage (ADLS/Blob)"] = (docs_gb + tel_gb) * P["adls_cool_lrs_gb"] + escritas / 1e4 * P["adls_hot_write_10k"]

    # Observabilidade
    log_gb = pr.log_gb_fixo + n * pr.log_mb_por_uc / 1024
    c["Log Analytics"] = log_gb * P["log_analytics_gb"]  # franquia de 5 GB é por conta, não por stamp

    # Borda, tempo real, configuração, segredos
    afd = P["afd_premium_base_mes"] if n >= pr.afd_premium_a_partir else P["afd_std_base_mes"]
    c["Front Door"] = afd + n * 41 / 1e4 * 0.1168  # ~41 req/UC-mês (16 RPS médio em 1M UCs)
    c["Web PubSub + App Config + Key Vault"] = (
        P["webpubsub_std_unid_dia"] * DIA + P["appconfig_std_dia"] * DIA + 200 * P["keyvault_ops_10k"]
    )
    r = _vigente(pr.redis, n)
    c["Redis"] = P[f"redis_std_{r}_h"] * H if r else 0.0

    c["_vcores"] = vcores
    c["_replicas"] = replicas
    c["_docdb"] = tier.upper()
    c["_sql_gb"] = dados_sql
    c["_docdb_gb"] = docdb_gb
    c["_log_gb"] = log_gb
    c["_api_vcpu"] = vcpu_s_api / (H * 3600)
    c["_wrk_vcpu_h"] = vcpu_s_wrk / 3600
    c["_sb"] = "Premium 1 MU" if n >= pr.sb_premium_a_partir else f"Standard · {ops_mi:.0f} mi op./mês"
    c["_afd"] = "Premium (WAF gerenciado)" if n >= pr.afd_premium_a_partir else "Standard"
    c["_redis"] = f"Standard {r.upper()}" if r else "—"
    c["_storage_gb"] = docs_gb + tel_gb
    return c


def total(c: dict) -> float:
    return sum(v for k, v in c.items() if not k.startswith("_"))


# --------------------------------------------------------------------------
# Stamp multi-tenant (clientes pequenos) e plataforma compartilhada
# --------------------------------------------------------------------------
def stamp_multitenant(n: int, enxuto: bool = False) -> dict:
    """Um stamp compartilhado por vários clientes pequenos (RLS)."""
    c: dict[str, float] = {}
    vcores = 2 if n <= 5_000 else 4
    c.update(sql_hyperscale(vcores, 0, 5 + n * 0.1 / 1024, BASE, P["sql_hs_vcore_h"]))
    c["DocumentDB"] = 0.0 if enxuto else 2 * DOCDB["m30"] * H + 2 * 10 * P["docdb_storage_gb"]
    vcpu_s = 1 * H * 3600 + n * 5
    c["Container Apps"] = vcpu_s * P["aca_consumo_vcpu_s"] + 2 * vcpu_s * P["aca_consumo_mem_gib_s"]
    c["Service Bus"] = sb_standard(n * 200 / 1e6)
    c["Storage (ADLS/Blob)"] = n * 150 * 12 / 1024**2 * P["adls_cool_lrs_gb"] + 20
    c["Log Analytics"] = (5 + n * 0.1 / 1024) * P["log_analytics_gb"]
    c["Front Door"] = P["afd_std_base_mes"]
    appconfig = P["appconfig_dev_dia"] if enxuto else P["appconfig_std_dia"]
    c["Web PubSub + App Config + Key Vault"] = P["webpubsub_std_unid_dia"] * DIA + appconfig * DIA + 100 * P["keyvault_ops_10k"]
    return c


def plataforma_compartilhada() -> dict:
    """Custo fixo que não depende de UC: DataHub, Log Audit, registry. Produção."""
    c: dict[str, float] = {}
    # DataHub: worker 2 vCPU / 4 GiB, em média 0,5 réplica ligada; DocumentDB M30 HA; ADLS 2 TB.
    vcpu_s = 2 * 0.5 * H * 3600
    c["DataHub: Container Apps"] = vcpu_s * P["aca_consumo_vcpu_s"] + 2 * vcpu_s * P["aca_consumo_mem_gib_s"]
    c["DataHub: DocumentDB M30 HA (Curated)"] = 2 * DOCDB["m30"] * H + 2 * 100 * P["docdb_storage_gb"]
    c["DataHub: ADLS (2 TB, 30% hot)"] = 2048 * (0.3 * P["adls_hot_lrs_gb"] + 0.7 * P["adls_cool_lrs_gb"])
    c["DataHub: Service Bus Standard"] = sb_standard(30)
    c["DataHub: Synapse serverless (1 TB lido)"] = P["synapse_serverless_tb"]
    c["DataHub: Log Analytics (15 GB)"] = 15 * P["log_analytics_gb"]
    c["DataHub: Key Vault + App Config"] = P["appconfig_std_dia"] * DIA + 100 * P["keyvault_ops_10k"]
    c["Log Audit (meta do PRD, 10 tenants)"] = 3000.0
    c["Container Registry Standard"] = P["acr_std_dia"] * DIA
    return c


def nao_producao() -> dict:
    """Dev/QA/HML do produto (um conjunto, não por cliente). Dev local por emuladores."""
    c: dict[str, float] = {}
    c["HML: SQL Hyperscale 2 vCores"] = 2 * P["sql_hs_vcore_h"] * H + 20 * P["sql_hs_storage_gb"]
    c["HML: DocumentDB M30 sem HA"] = DOCDB["m30"] * H + 20 * P["docdb_storage_gb"]
    vcpu_s = 1 * H * 3600 * 0.5
    c["QA/HML: Container Apps"] = 2 * (vcpu_s * P["aca_consumo_vcpu_s"] + 2 * vcpu_s * P["aca_consumo_mem_gib_s"])
    c["QA efêmero: SQL Hyperscale 2 vCores, 8 h/dia útil"] = 2 * P["sql_hs_vcore_h"] * 8 * 22
    c["Service Bus, App Config Dev, Key Vault, logs"] = P["sb_std_base_mes"] * 2 + P["appconfig_dev_dia"] * DIA * 2 + 10 * P["log_analytics_gb"]
    return c


def alternativas_sql(n: int, pr: Premissas) -> dict:
    """Mesmo dimensionamento de vCores, comparando tiers do Azure SQL (só banco)."""
    v = pr.sql_vcores[n]
    rep = n >= pr.replica_a_partir
    gb = pr.sql_gb_fixo + n * pr.sql_kb_por_uc / 1024**2
    gp_lic = P["sql_gp_vcore_h"] + P["sql_gp_licenca_vcore_h"]
    gp_max = max(32, 2 ** math.ceil(math.log2(gb * 1.5)))  # GP cobra o tamanho máximo configurado
    out = {}
    # GP: leitura em escala só por geo-réplica legível (cobra cômputo + licença de novo)
    out["General Purpose (licença incluída)"] = v * gp_lic * H * (2 if rep else 1) + gp_max * P["sql_gp_storage_gb"] * (2 if rep else 1)
    out["General Purpose (Azure Hybrid Benefit)"] = v * P["sql_gp_vcore_h"] * H * (2 if rep else 1) + gp_max * P["sql_gp_storage_gb"] * (2 if rep else 1)
    # Hyperscale: réplica HA legível cobra só cômputo; storage único
    out["Hyperscale"] = v * P["sql_hs_vcore_h"] * H * (2 if rep else 1) + gb * P["sql_hs_storage_gb"]
    out["Hyperscale + reserva 3 anos"] = v * P["sql_hs_vcore_h_ri3a"] * H * (2 if rep else 1) + gb * P["sql_hs_storage_gb"]
    # Business Critical: réplica legível incluída, mas vCore ~2,4× o do GP
    out["Business Critical (licença incluída)"] = v * (P["sql_bc_vcore_h"] + P["sql_bc_licenca_vcore_h"]) * H + gb * P["sql_bc_storage_gb"]
    return out


# --------------------------------------------------------------------------
# Saída
# --------------------------------------------------------------------------
def brl(x: float) -> str:
    return f"{x:,.0f}".replace(",", ".")


def dec(x: float) -> str:
    return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def brl_k(x: float) -> str:
    return f"{x / 1000:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")


EMAIL_EVOLUTIVA = {5_000: 6_200, 25_000: 11_400, 100_000: 31_900, 250_000: 61_800, 500_000: 112_500, 1_000_000: 172_900}
EMAIL_GP = {5_000: 6_200, 25_000: 11_400, 100_000: 22_900, 250_000: 43_800, 500_000: 71_000, 1_000_000: 108_000}


def tabela_componentes(pr: Premissas, reserva: str = "payg") -> tuple[str, list[dict]]:
    linhas = [stamp_dedicado(n, pr, reserva) for _, n in DEGRAUS]
    comps = [k for k in linhas[0] if not k.startswith("_")]
    cab = "| Componente (R$ mil/mês) | " + " | ".join(f"{r} · {brl(n)}" for r, n in DEGRAUS) + " |"
    sep = "|---|" + "---:|" * len(DEGRAUS)
    out = [cab, sep]
    for comp in comps:
        out.append(f"| {comp} | " + " | ".join(brl_k(l[comp]) for l in linhas) + " |")
    out.append("| **Total produção** | " + " | ".join(f"**{brl_k(total(l))}**" for l in linhas) + " |")
    out.append("| R$ por UC/mês | " + " | ".join(dec(total(l) / n) for l, (_, n) in zip(linhas, DEGRAUS)) + " |")
    out.append("| _SQL: vCores primário + réplicas_ | " + " | ".join(f"{l['_vcores']} + {l['_replicas']}×{l['_vcores']}" if l["_replicas"] else f"{l['_vcores']}" for l in linhas) + " |")
    out.append("| _DocumentDB (HA)_ | " + " | ".join(l["_docdb"] for l in linhas) + " |")
    out.append("| _Dados SQL / DocumentDB (GB)_ | " + " | ".join(f"{l['_sql_gb']:.0f} / {l['_docdb_gb']:.0f}" for l in linhas) + " |")
    out.append("| _Log Analytics (GB/mês)_ | " + " | ".join(f"{l['_log_gb']:.0f}" for l in linhas) + " |")
    return "\n".join(out), linhas


def acumulado_5a(linhas: list[dict]) -> float:
    # Mesmo critério do e-mail: anos 1 a 5 × 12 meses (implantação fora).
    return sum(total(l) for l in linhas[1:]) * 12


def _gb(x: float) -> str:
    return f"{x / 1024:.1f} TB".replace(".", ",") if x >= 1024 else f"{x:.0f} GB"


def quadro_recursos(pr: Premissas, clientes_no_fixo: int = 3, sep: str = "<br>") -> str:
    """Quadro recurso Azure × degrau: SKU/configuração e R$ mil/mês (pay-as-you-go)."""
    ls = [stamp_dedicado(n, pr) for _, n in DEGRAUS]
    k = lambda v: brl_k(v)
    linhas = [
        ("**Banco de dados**", None, None),
        ("Azure SQL Database Hyperscale (transacional; T1 + réplica T2)",
         lambda l: (f"{l['_vcores']} vCores" + (f" + réplica {l['_vcores']}" if l["_replicas"] else "")) + f" · {_gb(l['_sql_gb'])}",
         lambda l: l["SQL computo"] + l["SQL storage+backup"]),
        ("Azure DocumentDB (MongoDB vCore; curvas de medição)",
         lambda l: f"{l['_docdb']} HA · {_gb(l['_docdb_gb'])}", lambda l: l["DocumentDB"]),
        ("Azure Cache for Redis", lambda l: l["_redis"], lambda l: l["Redis"]),
        ("**Aplicação**", None, None),
        ("Azure Container Apps (Consumption): API + workers KEDA",
         lambda l: f"API {l['_api_vcpu']:g} vCPU · workers {l['_wrk_vcpu_h']:,.0f} vCPU·h".replace(",", "."),
         lambda l: l["Container Apps"]),
        ("**Integração**", None, None),
        ("Azure Service Bus (filas e tópicos)", lambda l: l["_sb"], lambda l: l["Service Bus"]),
        ("Azure Web PubSub + App Configuration + Key Vault", lambda l: "Standard",
         lambda l: l["Web PubSub + App Config + Key Vault"]),
        ("**Armazenamento**", None, None),
        ("Azure Data Lake Storage Gen2 / Blob (documentos, bruto, Parquet)",
         lambda l: f"{_gb(l['_storage_gb'])} (Cool)", lambda l: l["Storage (ADLS/Blob)"]),
        ("**Borda e observabilidade**", None, None),
        ("Azure Front Door", lambda l: l["_afd"], lambda l: l["Front Door"]),
        ("Log Analytics / Application Insights", lambda l: f"{l['_log_gb']:.0f} GB/mês", lambda l: l["Log Analytics"]),
    ]
    cab = "| Recurso Azure | " + " | ".join(f"{r} · {brl(n)} UCs" for r, n in DEGRAUS) + " |"
    out = [cab, "|---|" + "---|" * len(DEGRAUS)]
    for rotulo, cfg, custo in linhas:
        if cfg is None:
            out.append(f"| {rotulo} |" + " |" * len(DEGRAUS))
            continue
        out.append(f"| {rotulo} | " + " | ".join(
            f"{cfg(l)}{sep}**{k(custo(l))}**" if custo(l) > 0 else "—" for l in ls) + " |")
    fixo = total(plataforma_compartilhada()) + total(nao_producao())
    out.append("| **Stamp do cliente (produção)** | " + " | ".join(f"**{k(total(l))}**" for l in ls) + " |")
    out.append("| Stamp: R$ por UC/mês | " + " | ".join(dec(total(l) / n) for l, (_, n) in zip(ls, DEGRAUS)) + " |")
    out.append("| **Compartilhado**: DataHub, Log Audit, Container Registry, HML/QA "
               f"(R$ {brl_k(fixo)} mil, ÷ {clientes_no_fixo} clientes) | " + " | ".join(k(fixo / clientes_no_fixo) for _ in ls) + " |")
    out.append(f"| **Total com compartilhado** | " + " | ".join(f"**{k(total(l) + fixo / clientes_no_fixo)}**" for l in ls) + " |")
    out.append(f"| Total: R$ por UC/mês | " + " | ".join(dec((total(l) + fixo / clientes_no_fixo) / n) for l, (_, n) in zip(ls, DEGRAUS)) + " |")
    out.append("")
    out.append("Célula: configuração e, em negrito, R$ mil/mês. Módulo Analytics (opcional, fora do total): "
               "Parquet no ADLS + Synapse serverless a R$ 52,83 por TB lido. Front-end React servido pelo "
               "Front Door a partir do Blob (custo dentro de Storage).")
    return "\n".join(out)


def main(argv: list[str]) -> None:
    print(f"Preços: {_snap['fonte']} Coleta: {_snap['data_coleta']}.\n")

    for pr in (BASE, CONSERVADOR):
        print(f"### Quadro de recursos Azure por degrau — cenário {pr.nome} (configuração · R$ mil/mês, pay-as-you-go)\n")
        print(quadro_recursos(pr) + "\n")

    resultados = {}
    for pr in (BASE, CONSERVADOR):
        for reserva in ("payg", "ri3a"):
            if pr is CONSERVADOR and reserva == "ri3a":
                continue
            titulo = f"### Stamp dedicado — cenário {pr.nome}" + (" (SQL com reserva de 3 anos)" if reserva == "ri3a" else " (pay-as-you-go)")
            tab, linhas = tabela_componentes(pr, reserva)
            resultados[(pr.nome, reserva)] = linhas
            print(titulo + "\n\n" + tab + f"\n\nAcumulado anos 1–5: **R$ {acumulado_5a(linhas) / 1e6:,.2f} mi**\n".replace(".", ","))

    print("### Comparação com o e-mail (R$ mil/mês)\n")
    print("| Degrau | E-mail: base única GP | E-mail: evolutiva | Modelo base | Modelo base + reserva 3a | Modelo conservador |")
    print("|---|---:|---:|---:|---:|---:|")
    for i, (r, n) in enumerate(DEGRAUS):
        b = total(resultados[("Base", "payg")][i])
        b3 = total(resultados[("Base", "ri3a")][i])
        cv = total(resultados[("Conservador", "payg")][i])
        print(f"| {r} · {brl(n)} | {brl_k(EMAIL_GP[n])} | {brl_k(EMAIL_EVOLUTIVA[n])} | {brl_k(b)} | {brl_k(b3)} | {brl_k(cv)} |")
    ac = lambda k: acumulado_5a(resultados[k]) / 1e6
    print(f"| **Acumulado 5 anos (R$ mi)** | 3,09 | 4,69 | {ac(('Base','payg')):.2f} | {ac(('Base','ri3a')):.2f} | {ac(('Conservador','payg')):.2f} |\n".replace(".", ","))

    print("### Só o banco: tiers do Azure SQL com o mesmo dimensionamento (cenário base, R$ mil/mês)\n")
    alts = [alternativas_sql(n, BASE) for _, n in DEGRAUS]
    print("| Tier | " + " | ".join(brl(n) for _, n in DEGRAUS) + " |")
    print("|---|" + "---:|" * len(DEGRAUS))
    for k in alts[0]:
        print(f"| {k} | " + " | ".join(brl_k(a[k]) for a in alts) + " |")
    print()

    print("### Stamp multi-tenant (clientes pequenos somados, R$/mês)\n")
    print("| UCs no stamp | Padrão | R$/UC | Enxuto (curva no SQL) | R$/UC |")
    print("|---:|---:|---:|---:|---:|")
    for n in (100, 1_000, 5_000, 20_000):
        a, e = total(stamp_multitenant(n)), total(stamp_multitenant(n, enxuto=True))
        print(f"| {brl(n)} | {brl(a)} | {dec(a / n)} | {brl(e)} | {dec(e / n)} |")
    print()

    for titulo, fn in (("Plataforma compartilhada (produção)", plataforma_compartilhada), ("Não produção do produto", nao_producao)):
        c = fn()
        print(f"### {titulo}\n\n| Item | R$/mês |\n|---|---:|")
        for k, v in c.items():
            print(f"| {k} | {brl(v)} |")
        print(f"| **Total** | **{brl(total(c))}** |\n")

    print("### Visão programa: stamp dedicado (base) + plataforma compartilhada + não produção (R$ mil/mês)\n")
    fixo_plat, fixo_np = total(plataforma_compartilhada()), total(nao_producao())
    print("| Degrau | Stamp (PAYG) | Plataforma | Não produção | **Total** | Total com reserva 3a no SQL |")
    print("|---|---:|---:|---:|---:|---:|")
    for i, (r, n) in enumerate(DEGRAUS):
        s_ = total(resultados[("Base", "payg")][i])
        s3 = total(resultados[("Base", "ri3a")][i])
        print(f"| {r} · {brl(n)} | {brl_k(s_)} | {brl_k(fixo_plat)} | {brl_k(fixo_np)} | **{brl_k(s_ + fixo_plat + fixo_np)}** | {brl_k(s3 + fixo_plat + fixo_np)} |")
    print()

    print("### Preço unitário de referência\n")
    print("| Recurso | R$/mês |\n|---|---:|")
    print(f"| 1 vCore Hyperscale (PAYG / reserva 1a / 3a) | {brl(P['sql_hs_vcore_h'] * H)} / {brl(P['sql_hs_vcore_h_ri1a'] * H)} / {brl(P['sql_hs_vcore_h_ri3a'] * H)} |")
    print(f"| 1 vCore General Purpose (licença incluída / AHB) | {brl((P['sql_gp_vcore_h'] + P['sql_gp_licenca_vcore_h']) * H)} / {brl(P['sql_gp_vcore_h'] * H)} |")
    print(f"| 1 vCore Business Critical (licença incluída) | {brl((P['sql_bc_vcore_h'] + P['sql_bc_licenca_vcore_h']) * H)} |")
    for t in ("m30", "m40", "m50", "m60"):
        print(f"| DocumentDB {t.upper()} com HA (2 nós) | {brl(2 * DOCDB[t] * H)} |")
    print(f"| Service Bus Premium 1 MU | {brl(P['sb_premium_mu_h'] * H)} |")
    print(f"| Front Door Standard / Premium (base) | {brl(P['afd_std_base_mes'])} / {brl(P['afd_premium_base_mes'])} |")
    print(f"| Fabric F2 / F4 ligado 24×7 | {brl(2 * P['fabric_cu_h'] * H)} / {brl(4 * P['fabric_cu_h'] * H)} |")
    print(f"| Log Analytics, por GB ingerido (Analytics / Basic) | {P['log_analytics_gb']:.2f} / {P['log_basic_gb']:.2f} |".replace(".", ","))

    if "--csv" in argv:
        prefixo = argv[argv.index("--csv") + 1]
        for (nome, reserva), linhas in resultados.items():
            with open(f"{prefixo}-{nome.lower()}-{reserva}.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                comps = [k for k in linhas[0] if not k.startswith("_")]
                w.writerow(["degrau", "ucs", *comps, "total"])
                for (r, n), l in zip(DEGRAUS, linhas):
                    w.writerow([r, n, *(round(l[k], 2) for k in comps), round(total(l), 2)])


if __name__ == "__main__":
    main(sys.argv[1:])
