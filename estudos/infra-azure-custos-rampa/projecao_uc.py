"""Projeção mensal do custo de infraestrutura por UC na rampa do e-mail, e formatos de cobrança.

Uso:
    python3 projecao_uc.py                 # tabelas em Markdown
    python3 projecao_uc.py --csv saida.csv # grava também a projeção mês a mês

Reaproveita modelo_custos.py (mesmos preços e premissas). Só custo de infraestrutura Azure:
time, suporte, desenvolvimento, impostos sobre a venda e margem ficam fora.
"""

from __future__ import annotations

import csv
import sys
from dataclasses import dataclass

from modelo_custos import (
    BASE, CONSERVADOR, DEGRAUS, Premissas, brl, brl_k, dec,
    nao_producao, plataforma_compartilhada, stamp_dedicado, total,
)

# PREMISSA: os degraus do e-mail são o volume no FIM de cada período (mês 0 = implantação,
# mês 12 = fim do ano 1 ...). Entre eles, crescimento geométrico mês a mês.
ANCORAS = [(12 * i, n) for i, (_, n) in enumerate(DEGRAUS)]
MESES = range(1, 61)
FIXO_MES = total(plataforma_compartilhada()) + total(nao_producao())


def ucs(m: int) -> float:
    for (m0, n0), (m1, n1) in zip(ANCORAS, ANCORAS[1:]):
        if m <= m1:
            return n0 * (n1 / n0) ** ((m - m0) / (m1 - m0))
    return ANCORAS[-1][1]


@dataclass(frozen=True)
class Cenario:
    nome: str
    pr: Premissas
    reserva: str = "payg"
    modo: str = "demanda"  # "demanda": dimensiona pelo volume do mês; "anual": pela meta do fim do ano
    clientes_no_fixo: int = 3  # quantos clientes dividem plataforma + não produção


def projetar(c: Cenario) -> list[dict]:
    linhas = []
    for m in MESES:
        n = ucs(m)
        ano = (m - 1) // 12 + 1
        n_dim = DEGRAUS[ano][1] if c.modo == "anual" else n
        stamp = total(stamp_dedicado(n_dim, c.pr, c.reserva))
        fixo = FIXO_MES / c.clientes_no_fixo
        linhas.append({"mes": m, "ano": ano, "ucs": n, "stamp": stamp, "fixo": fixo, "custo": stamp + fixo})
    return linhas


def equilibrio(linhas: list[dict]) -> float:
    """Valor único por UC-mês que paga a infra dos 60 meses."""
    return sum(l["custo"] for l in linhas) / sum(l["ucs"] for l in linhas)


def caixa(linhas: list[dict], receita) -> tuple[float, int | None]:
    """Déficit acumulado máximo e mês a partir do qual o acumulado fica >= 0 de vez."""
    saldo, pior, ultimo_negativo = 0.0, 0.0, 0
    for l in linhas:
        saldo += receita(l) - l["custo"]
        pior = min(pior, saldo)
        if saldo < -1.0:  # tolerância de R$ 1 (arredondamento)
            ultimo_negativo = l["mes"]
    if pior >= -1.0:
        return 0.0, None
    return pior, min(ultimo_negativo + 1, linhas[-1]["mes"])


CENARIOS = [
    Cenario("Base, 1 cliente paga o fixo", BASE, clientes_no_fixo=1),
    Cenario("Base, fixo ÷ 3 clientes", BASE),
    Cenario("Base + reserva 3a no SQL, fixo ÷ 3", BASE, reserva="ri3a"),
    Cenario("Conservador, fixo ÷ 3", CONSERVADOR),
]


def main(argv: list[str]) -> None:
    print(f"Fixo mensal (plataforma + não produção): R$ {brl(FIXO_MES)}. Pré-operação: stamp mínimo + fixo = "
          f"R$ {brl(total(stamp_dedicado(5_000, BASE)) + FIXO_MES)}/mês, sem UC faturando.\n")

    # 1. Custo por UC por ano, em cada cenário
    proj = {c.nome: projetar(c) for c in CENARIOS}
    print("### Custo de infraestrutura por UC/mês (R$), por ano\n")
    print("| Ano | UCs (início → fim) | " + " | ".join(c.nome for c in CENARIOS) + " |")
    print("|---|---|" + "---:|" * len(CENARIOS))
    for ano in range(1, 6):
        ini, fim = ucs(12 * ano - 11), ucs(12 * ano)
        cel = []
        for c in CENARIOS:
            ls = [l for l in proj[c.nome] if l["ano"] == ano]
            media = sum(l["custo"] for l in ls) / sum(l["ucs"] for l in ls)
            cel.append(f"{dec(ls[0]['custo'] / ls[0]['ucs'])} → {dec(ls[-1]['custo'] / ls[-1]['ucs'])} (méd. {dec(media)})")
        print(f"| {ano} | {brl(ini)} → {brl(fim)} | " + " | ".join(cel) + " |")
    print("| **Equilíbrio 60 meses** | | " + " | ".join(f"**{dec(equilibrio(proj[c.nome]))}**" for c in CENARIOS) + " |\n")

    # 2. Efeito do modo de dimensionamento
    print("### Dimensionar pela demanda × pela meta do ano (cenário base, fixo ÷ 3)\n")
    print("| Modo | Infra 60 meses (R$ mi) | Equilíbrio R$/UC-mês |")
    print("|---|---:|---:|")
    for modo, rotulo in (("demanda", "Acompanha a demanda (ajuste mensal de vCores)"), ("anual", "Meta do fim do ano desde o 1º mês (critério do e-mail)")):
        ls = projetar(Cenario("x", BASE, modo=modo))
        print(f"| {rotulo} | {dec(sum(l['custo'] for l in ls) / 1e6)} | {dec(equilibrio(ls))} |")
    print()

    # 3. Formatos de cobrança (só a parcela de infra), cenário base fixo ÷ 3
    ref = proj["Base, fixo ÷ 3 clientes"]
    eq = equilibrio(ref)
    piso = ref[0]["custo"]
    excedente = sum(l["custo"] - piso for l in ref) / sum(l["ucs"] for l in ref)
    medias_ano = {}
    for ano in range(1, 6):
        ls = [l for l in ref if l["ano"] == ano]
        medias_ano[ano] = sum(l["custo"] for l in ls) / sum(l["ucs"] for l in ls)
    # Faixas progressivas: o mínimo cobre o stamp de 5 mil UCs + o fixo rateado; cada UC acima
    # paga o custo marginal da sua faixa (diferença de custo entre degraus ÷ diferença de UCs).
    custo_degrau = {n: total(stamp_dedicado(n, BASE)) for _, n in DEGRAUS}
    minimo_c = custo_degrau[5_000] + FIXO_MES / 3
    marg = [(n0, n1, (custo_degrau[n1] - custo_degrau[n0]) / (n1 - n0))
            for (_, n0), (_, n1) in zip(DEGRAUS, DEGRAUS[1:])]

    def parcela_faixas(n: float) -> float:
        return sum(max(0.0, min(n, n1) - n0) * m for n0, n1, m in marg)

    # Fator único sobre as faixas para fechar o equilíbrio em 60 meses (o vCore sobe em degraus,
    # então o custo entre degraus fica acima da reta entre eles).
    fator = (sum(l["custo"] for l in ref) - minimo_c * len(ref)) / sum(parcela_faixas(l["ucs"]) for l in ref)
    marg = [(n0, n1, m * fator) for n0, n1, m in marg]

    def progressiva(n: float) -> float:
        return minimo_c + parcela_faixas(n)

    formatos = [
        ("A. Valor único por UC", f"R$ {dec(eq)} por UC/mês nos 60 meses", lambda l: eq * l["ucs"]),
        ("B. Mensalidade mínima + valor único por UC", f"R$ {brl(piso)}/mês + R$ {dec(excedente)} por UC/mês",
         lambda l: piso + excedente * l["ucs"]),
        ("C. Mensalidade mínima + faixas progressivas",
         f"R$ {brl(minimo_c)}/mês (até 5.000 UCs) + por UC adicional: "
         + " · ".join(f"{brl(n0)}–{brl(n1)}: {dec(m)}" for n0, n1, m in marg),
         lambda l: progressiva(l["ucs"])),
    ]
    print("### Formatos de cobrança da parcela de infra (cenário base, fixo ÷ 3)\n")
    print("| Formato | Valor (R$) | Déficit acumulado máximo | Acumulado fica positivo a partir do mês |")
    print("|---|---|---:|---:|")
    for nome, valor, receita in formatos:
        pior, volta = caixa(ref, receita)
        print(f"| {nome} | {valor} | R$ {brl(-pior)} | {volta if volta else 'sem déficit'} |")
    print(f"\nFormato C: faixas = custo marginal entre degraus × {dec(fator)} (fator que fecha os 60 meses).\n")

    # 4. Ilustração: preço se a infra for uma fração do preço
    print("### Ilustração: valor por UC se a infra for X% do preço (A CONFIRMAR com Comercial)\n")
    print("| Infra como % do preço | Ano 1 (méd.) | Ano 5 (méd.) | Valor único 60 meses |")
    print("|---|---:|---:|---:|")
    for frac in (0.10, 0.15, 0.20, 0.30):
        print(f"| {frac:.0%} | {dec(medias_ano[1] / frac)} | {dec(medias_ano[5] / frac)} | {dec(eq / frac)} |")

    if "--csv" in argv:
        destino = argv[argv.index("--csv") + 1]
        with open(destino, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["cenario", "mes", "ano", "ucs", "stamp_rs", "fixo_rateado_rs", "custo_rs", "custo_por_uc_rs"])
            for c in CENARIOS:
                for l in proj[c.nome]:
                    w.writerow([c.nome, l["mes"], l["ano"], round(l["ucs"]), round(l["stamp"], 2),
                                round(l["fixo"], 2), round(l["custo"], 2), round(l["custo"] / l["ucs"], 4)])


if __name__ == "__main__":
    main(sys.argv[1:])
