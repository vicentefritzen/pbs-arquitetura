"""Atualiza o snapshot de preços pela Azure Retail Prices API (pública, sem autenticação).

Uso:
    python3 coletar_precos.py precos-azure-brazilsouth-2026-12-11.json novo.json

Relê cada item pelo meterId (e faixa mínima, quando houver) e grava um snapshot novo
com a data de hoje. Itens sem meterId (Container Apps Consumption, derivado da API
da calculadora) são mantidos e listados no final para revisão manual.
"""

from __future__ import annotations

import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://prices.azure.com/api/retail/prices"


def consultar(filtro: str) -> list[dict]:
    url = f"{API}?currencyCode='BRL'&$filter=" + urllib.parse.quote(filtro)
    itens: list[dict] = []
    while url:
        for tentativa in range(8):
            try:
                with urllib.request.urlopen(url, timeout=60) as r:
                    dados = json.load(r)
                break
            except urllib.error.HTTPError as e:
                if e.code != 429:
                    raise
                time.sleep(5 * (tentativa + 1))
        itens += dados["Items"]
        url = dados.get("NextPageLink")
    return itens


def main(origem: str, destino: str) -> None:
    snap = json.loads(open(origem, encoding="utf-8").read())
    sem_meter = []
    for chave, item in snap["itens"].items():
        if "meterId" not in item:
            sem_meter.append(chave)
            continue
        linhas = consultar(f"meterId eq '{item['meterId']}'")
        tipo = item.get("tipo", "Consumption")
        candidatos = [
            x for x in linhas
            if x["armRegionName"] == item.get("regiao", x["armRegionName"])
            and x["tierMinimumUnits"] == item.get("faixa_min", 0.0)
            and (x["type"] + (f" {x['reservationTerm']}" if x.get("reservationTerm") else "")) == tipo
        ]
        if not candidatos:
            print(f"AVISO: {chave} não encontrado; mantido o preço anterior")
            continue
        novo = candidatos[0]["retailPrice"]
        if abs(novo - item["preco"]) > 1e-9:
            print(f"{chave}: {item['preco']} -> {novo}")
        item["preco"] = novo
        time.sleep(0.5)
    snap["data_coleta"] = dt.date.today().isoformat()
    open(destino, "w", encoding="utf-8").write(json.dumps(snap, ensure_ascii=False, indent=1))
    if sem_meter:
        print("Revisar à mão (sem meterId):", ", ".join(sem_meter))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
