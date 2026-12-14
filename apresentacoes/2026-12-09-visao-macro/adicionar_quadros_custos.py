#!/usr/bin/env python3
"""Inclui na _v2.pptx dois slides depois do slide 10 (custos):
  1. Recursos Azure por degrau da rampa (configuração)
  2. Custo por recurso Azure e degrau (R$ mil/mês)

Uso:
    python3 adicionar_quadros_custos.py [saida.pptx]   # sem argumento, grava por cima da _v2
    FONTE_INTER=/caminho/Inter.ttf python3 adicionar_quadros_custos.py   # confere se o texto cabe

Grava por cima da _v2.pptx (versionada no git). Aborta se os slides já existem.
Números: estudos/infra-azure-custos-rampa/modelo_custos.py, cenário base, pay-as-you-go.
Moldura, layout e paleta: os mesmos do slide 13 da v2 e do gerar_deck.py.
"""
import copy
import os
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Inches, Pt

AQUI = Path(__file__).resolve().parent
DECK = AQUI / "UFO-2027-Arquitetura-de-Solucoes_v2.pptx"
sys.dont_write_bytecode = True
sys.path.insert(0, str(AQUI.parents[1] / "estudos" / "infra-azure-custos-rampa"))
import modelo_custos as M  # noqa: E402

BLUE, ORANGE_T, INK, NAVY, BODY, MUTED = "033AF0", "B84A0B", "1E343B", "0B1A3D", "46566A", "5E6B7D"
WHITE, ALT, TINT_BLUE, TINT_OR = "FFFFFF", "EEF2F8", "E8EEFF", "FDF0E8"
HEAD = "+mj-lt"
TAM = 11  # corpo das tabelas (pt)
MARG = 0.10  # margem lateral das células (pol.)

TITULO_1 = "Recursos Azure por degrau da rampa"
TITULO_2 = "Custo por recurso Azure e degrau"
FONTE = ("Fonte: estudos/infra-azure-custos-rampa.md · Azure Retail Prices API, Brazil South, 11/12/2026 · "
         "rampa: e-mail W. Machado (09/12/2026)")

# --------------------------------------------------------------------------- dados
CABEC = [("Implantação", "5 mil UCs"), ("Ano 1", "25 mil UCs"), ("Ano 2", "100 mil UCs"),
         ("Ano 3", "250 mil UCs"), ("Ano 4", "500 mil UCs"), ("Ano 5", "1 milhão UCs")]
L = [M.stamp_dedicado(n, M.BASE) for _, n in M.DEGRAUS]
FIXO = M.total(M.plataforma_compartilhada()) + M.total(M.nao_producao())
CLIENTES = 3


def gb(x):
    return f"{x / 1024:.1f} TB".replace(".", ",") if x >= 1024 else f"{x:.0f} GB"


# (camada, recurso, config(l), custo(l), evento(l, anterior) -> bool)
RECURSOS = [
    ("Banco de dados", "SQL Database Hyperscale",
     lambda l: f"{l['_vcores']} + {l['_vcores']} (T2)" if l["_replicas"] else f"{l['_vcores']} vCores",
     lambda l: l["SQL computo"] + l["SQL storage+backup"],
     lambda l, a: l["_replicas"] and not a["_replicas"]),
    ("Banco de dados", "DocumentDB (Mongo) · curvas", lambda l: f"{l['_docdb']} HA", lambda l: l["DocumentDB"],
     lambda l, a: l["_docdb"] != a["_docdb"]),
    ("Banco de dados", "Azure Cache for Redis", lambda l: l["_redis"], lambda l: l["Redis"],
     lambda l, a: l["_redis"] != a["_redis"]),
    ("Aplicação", "Container Apps · API e workers", lambda l: f"API {l['_api_vcpu']:g} vCPU",
     lambda l: l["Container Apps"], lambda l, a: False),
    ("Integração", "Service Bus · filas e tópicos",
     lambda l: "Premium 1 MU" if l["_sb"].startswith("Premium") else "Standard", lambda l: l["Service Bus"],
     lambda l, a: l["_sb"].startswith("Premium") and not a["_sb"].startswith("Premium")),
    ("Integração", "Web PubSub, App Config, Key Vault", lambda l: "Standard",
     lambda l: l["Web PubSub + App Config + Key Vault"], lambda l, a: False),
    ("Arquivos", "Data Lake Storage Gen2 / Blob", lambda l: gb(l["_storage_gb"]), lambda l: l["Storage (ADLS/Blob)"],
     lambda l, a: False),
    ("Borda e logs", "Front Door (WAF no Premium)",
     lambda l: "Premium" if l["_afd"].startswith("Premium") else "Standard", lambda l: l["Front Door"],
     lambda l, a: l["_afd"].startswith("Premium") and not a["_afd"].startswith("Premium")),
    ("Borda e logs", "Log Analytics / App Insights", lambda l: f"{l['_log_gb']:.0f} GB/mês",
     lambda l: l["Log Analytics"], lambda l, a: False),
]

NOTA_1 = (
    "Fonte: estudos/infra-azure-custos-rampa.md (modelo_custos.py, cenário base), preços da Azure Retail Prices API "
    "em BRL, Brazil South, coletados em 11/12/2026, e rampa de UCs do e-mail de William Machado (09/12/2026). "
    "Cada coluna é um degrau da rampa; cada linha, um recurso Azure do ambiente dedicado do cliente (tiers T1 e T2 "
    "do slide 4). Em destaque, o que liga ou muda de tier no degrau: Service Bus Premium, Front Door Premium e "
    "DocumentDB M40 em 250 mil UCs; réplica do SQL (T2) e Redis em 500 mil; DocumentDB M50 em 1 milhão. "
    "Os vCores do SQL são hipótese, não medição: precisam sair do teste de carga com o volume do BEN Retail. "
    "Service Bus e Front Door Premium dependem da política de rede privada e WAF, a confirmar com a Infraestrutura. "
    "Cenário conservador (até 40 + 40 vCores, réplica desde 100 mil, DocumentDB até M60) no estudo."
)
NOTA_2 = (
    "Fonte: estudos/infra-azure-custos-rampa.md. Custo mensal em R$ mil, preço de lista sem desconto de contrato "
    "nem impostos. O ambiente do cliente vai de R$ 7,0 mil na implantação a R$ 98,1 mil com 1 milhão de UCs. "
    "O SQL Hyperscale é de 43% a 81% desse custo, conforme o degrau, e é onde a reserva atua: com 3 anos de reserva "
    "no SQL, o ambiente com 1 milhão de UCs cai para R$ 58,8 mil. O compartilhado (DataHub, Log Audit, Container "
    "Registry, homologação e QA) soma R$ 13,4 mil por mês e foi dividido por 3 clientes, pela fala da reunião de "
    "'3 ou 4 clientes'. O R$ por UC é o do mês em que o degrau é atingido; a média anual é maior porque a carteira "
    "cresce durante o ano. Módulo Analytics (Synapse serverless, R$ 52,83 por TB lido) fica fora do total."
)

# --------------------------------------------------------------------------- conferência de largura
_FONTE_INTER = os.environ.get("FONTE_INTER")
_avisos = []


def _medir(texto, pt, negrito):
    from PIL import ImageFont
    f = ImageFont.truetype(_FONTE_INTER, 200)
    f.set_variation_by_name("Bold" if negrito else "Regular")
    return f.getlength(texto) / 200 * pt / 72


def conferir(texto, pt, negrito, largura, altura=None, onde=""):
    """Simula a quebra de linha com a Inter; avisa se uma palavra não cabe ou se estoura a altura."""
    if not _FONTE_INTER:
        return
    linhas = 0
    for par in texto.split("\n"):
        atual = ""
        for palavra in par.split(" "):
            if _medir(palavra, pt, negrito) > largura:
                _avisos.append(f"{onde}: palavra '{palavra}' não cabe em {largura:.2f} pol.")
            teste = (atual + " " + palavra).strip()
            if _medir(teste, pt, negrito) <= largura:
                atual = teste
            else:
                linhas += 1
                atual = palavra
        linhas += 1
    if altura is not None and linhas * pt * 1.2 / 72 > altura + 1e-6:
        _avisos.append(f"{onde}: {linhas} linha(s) de {pt} pt não cabem em {altura:.2f} pol. ('{texto[:40]}')")
    return linhas


# --------------------------------------------------------------------------- helpers de forma
def rgb(h):
    return RGBColor.from_string(h)


def escrever(tf, paras, anchor=MSO_ANCHOR.TOP, margem=(0, 0, 0, 0)):
    """paras: lista de listas de runs (texto, tamanho, cor, negrito[, fonte]) com alinhamento opcional."""
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = anchor
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = (Inches(m) for m in margem)
    for i, (alinh, runs) in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = alinh
        p.space_before = p.space_after = Pt(0)
        for texto, tam, cor, negrito, *fonte in runs:
            r = p.add_run()
            r.text = texto
            r.font.size = Pt(tam)
            r.font.bold = negrito
            r.font.color.rgb = rgb(cor)
            if fonte:
                r.font.name = fonte[0]


def caixa_texto(sl, x, y, w, h, paras, nome, anchor=MSO_ANCHOR.TOP):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tb.name = nome
    escrever(tb.text_frame, paras, anchor)
    return tb


def novo_slide(prs, ref, titulo, rotulo, lead, nota):
    sl = prs.slides.add_slide(ref.slide_layout)
    for ph in list(sl.placeholders):
        ph._element.getparent().remove(ph._element)
    for sh in ref.shapes:
        if sh.name in ("Retângulo 27", "Retângulo 28"):
            sl.shapes._spTree.insert_element_before(copy.deepcopy(sh._element), "p:extLst")
    caixa_texto(sl, 0.55, 0.32, 11.9, 0.6, [(PP_ALIGN.LEFT, [(titulo, 26, BLUE, True, HEAD)])], "Título")
    caixa_texto(sl, 0.57, 0.93, 11.9, 0.4,
                [(PP_ALIGN.LEFT, [(rotulo + "   ", 12, ORANGE_T, True), (lead, 14, BODY, False)])], "Subtítulo")
    caixa_texto(sl, 0.6, 6.98, 10.2, 0.3, [(PP_ALIGN.LEFT, [(FONTE, 10, MUTED, False)])], "Fonte")
    conferir(titulo, 26, True, 11.9, 0.6, "título")
    conferir(rotulo + "   " + lead, 14, False, 11.9, 0.4, "subtítulo")
    conferir(FONTE, 10, False, 10.2, 0.3, "fonte")
    sl.notes_slide.notes_text_frame.text = nota
    return sl


def celula(c, paras, fill, anchor=MSO_ANCHOR.MIDDLE):
    c.fill.solid()
    c.fill.fore_color.rgb = rgb(fill)
    c.margin_left = c.margin_right = Inches(MARG)
    c.margin_top = c.margin_bottom = Inches(0.03)
    c.vertical_anchor = anchor
    escrever(c.text_frame, paras, anchor, (MARG, 0.03, MARG, 0.03))


LARG = [1.25, 3.10] + [1.30] * 6  # 12,15 pol., igual à tabela do slide 13
X0, Y0 = 0.60, 1.60  # mesmo topo da tabela do slide 13 (logo do master termina em 1,58)


def tabela(sl, linhas_h, nome):
    gt = sl.shapes.add_table(len(linhas_h), len(LARG), Inches(X0), Inches(Y0), Inches(sum(LARG)),
                             Inches(sum(linhas_h)))
    gt.name = nome
    t = gt.table
    t.first_row = True
    t.horz_banding = False
    for j, w in enumerate(LARG):
        t.columns[j].width = Inches(w)
    for i, h in enumerate(linhas_h):
        t.rows[i].height = Inches(h)
    return t


def cabecalho(t, h):
    celula(t.cell(0, 0), [(PP_ALIGN.LEFT, [("Camada", TAM, WHITE, True)])], NAVY)
    celula(t.cell(0, 1), [(PP_ALIGN.LEFT, [("Recurso Azure", TAM, WHITE, True)])], NAVY)
    for j, (a, b) in enumerate(CABEC):
        celula(t.cell(0, 2 + j), [(PP_ALIGN.CENTER, [(a, TAM, WHITE, True)]),
                                  (PP_ALIGN.CENTER, [(b, TAM, WHITE, False)])], NAVY)
        conferir(a, TAM, True, LARG[2 + j] - 2 * MARG, None, "cabeçalho")
        conferir(b, TAM, False, LARG[2 + j] - 2 * MARG, None, "cabeçalho")
    conferir("x\nx", TAM, True, 1, h - 0.06, "altura do cabeçalho")


def camadas(t, h_linha):
    """Mescla a coluna Camada por grupo de recursos e escreve o nome do grupo."""
    i = 0
    while i < len(RECURSOS):
        k = i
        while k + 1 < len(RECURSOS) and RECURSOS[k + 1][0] == RECURSOS[i][0]:
            k += 1
        origem = t.cell(1 + i, 0)
        if k > i:
            origem.merge(t.cell(1 + k, 0))
        celula(origem, [(PP_ALIGN.LEFT, [(RECURSOS[i][0], TAM, BLUE, True)])], TINT_BLUE)
        conferir(RECURSOS[i][0], TAM, True, LARG[0] - 2 * MARG, h_linha * (k - i + 1) - 0.06, "camada")
        i = k + 1


# --------------------------------------------------------------------------- slides
def slide_configuracao(prs, ref):
    sl = novo_slide(prs, ref, TITULO_1, "ESTIMATIVA",
                    "Cenário base: o que cada degrau liga, da implantação a 1 milhão de UCs.", NOTA_1)
    h_cab, h = 0.55, 0.40
    t = tabela(sl, [h_cab] + [h] * len(RECURSOS), "Quadro recursos")
    cabecalho(t, h_cab)
    camadas(t, h)
    for i, (_, recurso, cfg, _, evento) in enumerate(RECURSOS, start=1):
        fundo = WHITE if i % 2 else ALT
        celula(t.cell(i, 1), [(PP_ALIGN.LEFT, [(recurso, TAM, INK, False)])], fundo)
        conferir(recurso, TAM, False, LARG[1] - 2 * MARG, h - 0.06, "recurso")
        for j, l in enumerate(L):
            ant = L[j - 1] if j else l
            destaque = bool(j and evento(l, ant))
            texto = cfg(l)
            celula(t.cell(i, 2 + j), [(PP_ALIGN.CENTER, [(texto, TAM, ORANGE_T if destaque else INK, destaque)])],
                   TINT_OR if destaque else fundo)
            conferir(texto, TAM, destaque, LARG[2 + j] - 2 * MARG, h - 0.06, f"config {recurso}")
    y_tab = Y0 + h_cab + h * len(RECURSOS)
    msg = ("Em destaque, o que liga no degrau: Service Bus e Front Door Premium e DocumentDB M40 em 250 mil UCs; "
           "réplica do SQL (T2) e Redis em 500 mil.")
    y_box, h_box = y_tab + 0.22, 0.72
    s = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(X0), Inches(y_box), Inches(sum(LARG)), Inches(h_box))
    s.name = "Mensagem"
    s.adjustments[0] = 0.175
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(BLUE)
    s.line.fill.background()
    s.shadow.inherit = False
    escrever(s.text_frame, [(PP_ALIGN.CENTER, [(msg, 15, WHITE, True)])], MSO_ANCHOR.MIDDLE, (0.35, 0.05, 0.35, 0.05))
    conferir(msg, 15, True, sum(LARG) - 0.7, h_box - 0.1, "mensagem")
    assert y_box + h_box <= 6.9, "mensagem invade a linha de fonte"
    return sl


def slide_custos(prs, ref):
    sl = novo_slide(prs, ref, TITULO_2, "ESTIMATIVA",
                    "R$ mil por mês, preço de lista Brazil South; referencial, a validar com a Infraestrutura.", NOTA_2)
    h_cab, h, h_res = 0.55, 0.31, 0.33
    resumo = [
        ("Ambiente do cliente (produção)", [M.total(l) for l in L], TINT_BLUE, BLUE, True),
        (f"Compartilhado ÷ {CLIENTES} clientes", [FIXO / CLIENTES] * len(L), WHITE, INK, False),
        ("Total", [M.total(l) + FIXO / CLIENTES for l in L], BLUE, WHITE, True),
        ("R$ por UC/mês no degrau", [(M.total(l) + FIXO / CLIENTES) / n for l, (_, n) in zip(L, M.DEGRAUS)],
         TINT_OR, ORANGE_T, True),
    ]
    t = tabela(sl, [h_cab] + [h] * len(RECURSOS) + [h_res] * len(resumo), "Quadro custos")
    cabecalho(t, h_cab)
    camadas(t, h)
    for i, (_, recurso, _, custo, _) in enumerate(RECURSOS, start=1):
        fundo = WHITE if i % 2 else ALT
        celula(t.cell(i, 1), [(PP_ALIGN.LEFT, [(recurso, TAM, INK, False)])], fundo)
        conferir(recurso, TAM, False, LARG[1] - 2 * MARG, h - 0.06, "recurso")
        for j, l in enumerate(L):
            v = custo(l)
            celula(t.cell(i, 2 + j), [(PP_ALIGN.RIGHT, [(M.brl_k(v) if v > 0 else "—", TAM, INK, False)])], fundo)
    base = 1 + len(RECURSOS)
    for k, (rotulo, vals, fundo, cor, negrito) in enumerate(resumo):
        i = base + k
        t.cell(i, 0).merge(t.cell(i, 1))
        celula(t.cell(i, 0), [(PP_ALIGN.LEFT, [(rotulo, TAM, cor, negrito)])], fundo)
        conferir(rotulo, TAM, negrito, LARG[0] + LARG[1] - 2 * MARG, h_res - 0.06, "resumo")
        for j, v in enumerate(vals):
            txt = M.dec(v) if rotulo.startswith("R$") else M.brl_k(v)
            celula(t.cell(i, 2 + j), [(PP_ALIGN.RIGHT, [(txt, TAM, cor, negrito)])], fundo)
    y_tab = Y0 + h_cab + h * len(RECURSOS) + h_res * len(resumo)
    nota = ("Compartilhado: DataHub, Log Audit, Container Registry e homologação/QA, R$ 13,4 mil/mês. "
            "Sem desconto de contrato nem impostos. Módulo Analytics (Synapse serverless, R$ 52,83/TB lido) fora do total.")
    caixa_texto(sl, X0, y_tab + 0.12, sum(LARG), 0.45, [(PP_ALIGN.LEFT, [(nota, 11, MUTED, False)])], "Nota")
    conferir(nota, 11, False, sum(LARG), 0.45, "nota")
    assert y_tab + 0.12 + 0.45 <= 6.95, "nota invade a linha de fonte"
    return sl


def main():
    prs = Presentation(DECK)
    titulos = [sh.text_frame.text for s in prs.slides for sh in s.shapes if sh.name == "Título" and sh.has_text_frame]
    if TITULO_1 in titulos or TITULO_2 in titulos:
        sys.exit("Os quadros já estão na apresentação; nada a fazer.")
    slides = list(prs.slides)
    ref = slides[12]  # slide 13 (tabela), moldura e layout de referência
    assert any(sh.has_table for sh in ref.shapes), "slide 13 mudou; revisar a referência"
    assert any(sh.name == "Título" and "Custo" in sh.text_frame.text for sh in slides[9].shapes), \
        "slide 10 não é o de custos; revisar a posição"
    novos = [slide_configuracao(prs, ref), slide_custos(prs, ref)]
    if _avisos:
        print("\n".join(_avisos))
        sys.exit("Texto não cabe; nada foi gravado.")
    # move os dois slides novos para depois do slide 10
    lst = prs.slides._sldIdLst
    ids = list(lst)
    for k, el in enumerate(ids[-2:]):
        lst.remove(el)
        lst.insert(10 + k, el)
    destino = Path(sys.argv[1]) if len(sys.argv) > 1 else DECK
    prs.save(destino)
    print(f"Gravado: {destino} ({len(prs.slides)} slides; novos em 11 e 12)")


if __name__ == "__main__":
    main()
