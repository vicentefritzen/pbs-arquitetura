#!/usr/bin/env python3
"""Gera o deck "UFO 2027 — Arquitetura de Soluções" sobre o template institucional Paradigma.

Uso:  python3 gerar_deck.py
Lê:   ../template-paradigma.pptx  e  notas.json (notas do apresentador)
Grava: UFO-2027-Arquitetura-de-Solucoes.pptx

Capa e encerramento são os slides do próprio template; os slides de conteúdo
reaproveitam a moldura em "L" do slide de exemplo. Diagramas são formas nativas.
"""
import copy
import json
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

AQUI = Path(__file__).resolve().parent
TEMPLATE = AQUI.parent / "template-paradigma.pptx"
SAIDA = AQUI / "UFO-2027-Arquitetura-de-Solucoes.pptx"
NOTAS = json.loads((AQUI / "notas.json").read_text(encoding="utf-8"))

# Paleta da marca (tema "Paradigma Cores") e tons de apoio
BLUE, SKY, ORANGE, ORANGE_T = "033AF0", "009DFF", "E8661B", "B84A0B"
INK, NAVY, BODY, MUTED = "1E343B", "0B1A3D", "46566A", "5E6B7D"
CARD, LINE, WHITE = "F5F7FB", "D6DEEA", "FFFFFF"
TINT_BLUE, TINT_OR, TINT_SKY, SKY_T = "E8EEFF", "FDF0E8", "E6F5FF", "00609E"
CODE_BG = "EEF2F8"
MONO = "Consolas"
HEAD = "+mj-lt"  # fonte de título do tema

prs = Presentation(TEMPLATE)
capa, exemplo, encerramento = list(prs.slides)
MOLDURA = [copy.deepcopy(s._element) for s in exemplo.shapes if s.name in ("Retângulo 27", "Retângulo 28")]
LAYOUT = exemplo.slide_layout


def rgb(h):
    return RGBColor.from_string(h)


# ---------- texto ----------
def _runs(p, runs, size, color, bold, font):
    for item in runs:
        text, o = (item, {}) if isinstance(item, str) else item
        r = p.add_run()
        r.text = text
        f = r.font
        f.size = Pt(o.get("size", size))
        f.bold = o.get("bold", bold)
        f.color.rgb = rgb(o.get("color", color))
        fn = o.get("font", font)
        if fn:
            f.name = fn


def _bullet(p, kind):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(Inches(0.24)))
    pPr.set("indent", str(-Inches(0.24)))
    if kind == "num":
        etree.SubElement(pPr, qn("a:buFont")).set("typeface", "+mj-lt")
        etree.SubElement(pPr, qn("a:buAutoNum")).set("type", "arabicPeriod")
    else:
        etree.SubElement(pPr, qn("a:buFont")).set("typeface", "Arial")
        etree.SubElement(pPr, qn("a:buChar")).set("char", "•")


def fill_tf(tf, paras, anchor=MSO_ANCHOR.TOP, margin=(0, 0, 0, 0)):
    """paras: lista de dicts {runs|text, size, color, bold, font, align, after, before, bullet}."""
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = anchor
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = (Inches(m) for m in margin)
    for i, pa in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = pa.get("align", PP_ALIGN.LEFT)
        p.space_after = Pt(pa.get("after", 0))
        p.space_before = Pt(pa.get("before", 0))
        if pa.get("line"):
            p.line_spacing = pa["line"]
        runs = pa.get("runs") or [pa.get("text", "")]
        _runs(p, runs, pa.get("size", 14), pa.get("color", BODY), pa.get("bold", False), pa.get("font"))
        if pa.get("bullet"):
            _bullet(p, pa["bullet"])


def text(sl, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, name=None):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    fill_tf(tb.text_frame, paras, anchor)
    if name:
        tb.name = name
    return tb


def P(t, size=14, color=BODY, bold=False, **kw):
    d = {"text": t, "size": size, "color": color, "bold": bold}
    d.update(kw)
    return d


# ---------- formas ----------
def box(sl, x, y, w, h, fill=None, line=None, lw=1.0, r=0.12, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
        dash=False, paras=None, anchor=MSO_ANCHOR.MIDDLE, margin=(0.14, 0.08, 0.14, 0.08), name=None):
    s = sl.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = min(0.5, r / min(w, h))
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(lw)
        if dash:
            s.line.dash_style = MSO_LINE.DASH
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    if name:
        s.name = name
    if paras:
        fill_tf(s.text_frame, paras, anchor, margin)
    return s


def card(sl, x, y, w, h, fill=CARD, line=LINE, **kw):
    return box(sl, x, y, w, h, fill=fill, line=line, lw=0.75, r=0.14, **kw)


def circle(sl, x, y, d, fill, label):
    return box(sl, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL,
               paras=[P(label, 13, WHITE, True, align=PP_ALIGN.CENTER, font=HEAD)], margin=(0, 0, 0, 0))


def seta(sl, x1, y1, x2, y2, color=BLUE, w=2.0, head=True, dash=False, kind=MSO_CONNECTOR.STRAIGHT):
    c = sl.shapes.add_connector(kind, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(w)
    if dash:
        c.line.dash_style = MSO_LINE.DASH
    if head:
        te = etree.SubElement(c.line._get_or_add_ln(), qn("a:tailEnd"))
        te.set("type", "triangle")
        te.set("w", "med")
        te.set("len", "med")
    return c


def tabela(sl, x, y, col_ws, rows, row_h=0.42, size=13, cores=None, alt=CODE_BG, head_h=0.42):
    cores = cores or {}
    gt = sl.shapes.add_table(len(rows), len(col_ws), Inches(x), Inches(y),
                             Inches(sum(col_ws)), Inches(row_h * len(rows)))
    t = gt.table
    t.first_row = True
    t.horz_banding = False
    for j, cw in enumerate(col_ws):
        t.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(head_h if i == 0 else row_h)
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.fill.solid()
            c.fill.fore_color.rgb = rgb(NAVY if i == 0 else (alt if i % 2 == 0 else WHITE))
            c.margin_left = c.margin_right = Inches(0.12)
            c.margin_top = c.margin_bottom = Inches(0.04)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            fill_tf(c.text_frame, [P(val, size, WHITE if i == 0 else cores.get((i, j), INK), i == 0)],
                    MSO_ANCHOR.MIDDLE, (0.12, 0.04, 0.12, 0.04))
    return gt


# ---------- moldura de slide ----------
def novo_slide(titulo, rotulo, lead, fonte, nota_id):
    sl = prs.slides.add_slide(LAYOUT)
    for ph in list(sl.placeholders):
        ph._element.getparent().remove(ph._element)
    for el in MOLDURA:
        sl.shapes._spTree.insert_element_before(copy.deepcopy(el), "p:extLst")
    text(sl, 0.55, 0.32, 11.9, 0.6, [P(titulo, 26, BLUE, True, font=HEAD)], name="Título")
    text(sl, 0.57, 0.93, 11.9, 0.4,
         [{"runs": [(rotulo + "   ", {"size": 12, "bold": True, "color": ORANGE_T}), lead], "size": 14,
           "color": BODY}], name="Subtítulo")
    if fonte:
        text(sl, 0.6, 6.98, 10.2, 0.3, [P(fonte, 10, MUTED)], name="Fonte")
    sl.notes_slide.notes_text_frame.text = NOTAS[nota_id]
    return sl


# =============== 1. Capa (slide do template) ===============
tb = next(s for s in capa.shapes if s.name == "CaixaDeTexto 6")
body = tb.text_frame._txBody
ps = body.findall(qn("a:p"))
pPr0 = ps[0].find(qn("a:pPr"))
for p in ps:
    body.remove(p)
linhas = [
    ("UNIDADE UFO · MERCADO DE ENERGIA", 11, True, "FFB07A", 10),
    ("Arquitetura", 32, True, WHITE, 0),
    ("de Soluções", 32, True, WHITE, 0),
    ("Visão 2027", 32, True, WHITE, 18),
    ("Aplicações · DataLake · IA · Analytics", 13, True, WHITE, 4),
    ("Revisada após a reunião de 09/12/2026", 12, False, "D6DEF5", 0),
]
for t, sz, b, cor, depois in linhas:
    p = etree.SubElement(body, qn("a:p"))
    if pPr0 is not None:
        p.append(copy.deepcopy(pPr0))
    pPr = p.find(qn("a:pPr")) if p.find(qn("a:pPr")) is not None else etree.SubElement(p, qn("a:pPr"))
    pPr.set("algn", "r")
    for old in pPr.findall(qn("a:spcAft")) + pPr.findall(qn("a:lnSpc")) + pPr.findall(qn("a:spcBef")):
        pPr.remove(old)
    spc = etree.Element(qn("a:spcAft"))
    etree.SubElement(spc, qn("a:spcPts")).set("val", str(depois * 100))
    pPr.insert(0, spc)
    if sz >= 30:
        ln = etree.Element(qn("a:lnSpc"))
        etree.SubElement(ln, qn("a:spcPct")).set("val", "90000")
        pPr.insert(0, ln)
    r = etree.SubElement(p, qn("a:r"))
    rPr = etree.SubElement(r, qn("a:rPr"), lang="pt-BR", sz=str(sz * 100), b="1" if b else "0", dirty="0")
    etree.SubElement(etree.SubElement(rPr, qn("a:solidFill")), qn("a:srgbClr")).set("val", cor)
    if sz >= 30:
        etree.SubElement(rPr, qn("a:latin")).set("typeface", HEAD)
    etree.SubElement(r, qn("a:t")).text = t
tb.left, tb.top, tb.width, tb.height = Inches(6.87), Inches(2.05), Inches(6.08), Inches(3.6)
capa.notes_slide.notes_text_frame.text = NOTAS["cover"]

# =============== 2. Contexto ===============
REUNIAO = "Fonte: reunião de planejamento 2027 (09/12/2026)"
sl = novo_slide("Por que mudar agora", "CONTEXTO",
                "O mercado abre, a carteira cresce em 5 anos e o legado já não aguenta o volume de hoje.",
                REUNIAO + "; BEN Retail, imersão técnica (out/2026)", "contexto")
itens = [
    ("MERCADO", "nov/2027", BLUE,
     "Abre a baixa tensão; operação real em 2028, começando com 10 a 20 mil UCs por cliente."),
    ("ESCALA", "1 milhão", BLUE,
     "de UCs no plano de 5 anos que clientes como Enel e Neoenergia já enviaram."),
    ("HOJE", "Silos", ORANGE_T,
     "InfoMercado inteiro em cada cliente, que usa ~10%; no ETRM, log e dado horário são 99,9% do espaço."),
]
for i, (k, big, cor, t) in enumerate(itens):
    x = 0.6 + i * 4.15
    card(sl, x, 1.65, 3.85, 2.65)
    text(sl, x + 0.28, 1.88, 3.3, 2.3, [
        P(k, 11, MUTED, True, after=6),
        P(big, 40, cor, True, font=HEAD, after=10),
        P(t, 14, BODY, line=1.1),
    ])
box(sl, 0.6, 4.6, 12.15, 0.85, fill=BLUE, r=0.14,
    paras=[P("Objetivo: buscar o dado uma vez, servir a todos e pagar infraestrutura na medida da carteira.",
             18, WHITE, True, align=PP_ALIGN.CENTER)], margin=(0.35, 0.05, 0.35, 0.05))

# =============== 3. Foco 2027 ===============
sl = novo_slide("Foco 2027: três frentes", "PRODUTOS",
                "BEN Retail e o novo ETRM sobre a mesma arquitetura, abastecidos pela plataforma de dados.",
                REUNIAO, "portfolio")
frentes = [
    ("NOVO", TINT_BLUE, BLUE, "BEN Retail", "Aplicações", [
        "Baixa tensão: abre em nov/2027, opera em 2028",
        "Enxuto e automático; contrato sem publicação",
        "Gatilhos e filas; tela única por competência",
        "v0 da nova arquitetura"]),
    ("REESCRITA", TINT_OR, ORANGE_T, "Novo ETRM", "Aplicações", [
        "Nasce do v0 do BEN Retail (fork em Y)",
        "Dados mais leves: hoje log e horário são 99,9% do espaço",
        "Aprovação só onde ela é necessária",
        "Importação e exportação em toda tela (Loader)"]),
    ("NOVO", TINT_SKY, SKY_T, "DataHub", "DataLake · plataforma de dados", [
        "Tarifas, PLD, empresas e siglas buscados uma vez",
        "Landing, Raw e Curated = Bronze, Silver e Gold",
        "Cada cliente acessa só a sua porção, como na CCEE",
        "Já em construção: Connector ponta a ponta"]),
]
for i, (tag, tf_, tc_, nome, pilar, lis) in enumerate(frentes):
    x = 0.6 + i * 4.15
    card(sl, x, 1.6, 3.85, 3.85)
    box(sl, x + 0.25, 1.82, 0.22 + 0.1 * len(tag), 0.3, fill=tf_, r=0.08,
        paras=[P(tag, 10, tc_, True, align=PP_ALIGN.CENTER)], margin=(0.03, 0, 0.03, 0))
    text(sl, x + 0.25, 2.25, 3.4, 0.75, [P(nome, 22, INK, True, font=HEAD), P(pilar, 12, MUTED, True)])
    text(sl, x + 0.25, 3.1, 3.4, 2.3, [P(li, 13, BODY, bullet="dot", after=5, line=1.05) for li in lis])
box(sl, 0.6, 5.65, 12.15, 0.55, fill=NAVY, r=0.12)
text(sl, 0.9, 5.65, 2.3, 0.55, [P("COMO CONSTRUÍMOS", 12, "FFB07A", True)], MSO_ANCHOR.MIDDLE)
text(sl, 3.2, 5.65, 9.4, 0.55,
     [P("Molde do arquiteto → fábrica de software com IA (piloto em jan/2027) → esteira de deploy", 15, WHITE)],
     MSO_ANCHOR.MIDDLE)

# =============== 4. Visão ===============
sl = novo_slide("Quatro pilares sobre uma base comum", "VISÃO MACRO",
                "Cada pilar tem padrão, stack e ritmo próprios; todos usam a mesma integração.",
                "Arquitetura de Soluções UFO · Visão 2027", "visao")
pilares = [
    ("01", BLUE, "Aplicações", "Sistemas de negócio", "Novo ETRM, BEN Retail e demais produtos",
     ".NET · React · Azure SQL · Service Bus"),
    ("02", SKY, "DataLake", "DataHub", "Plataforma de dados: tarifas, PLD, empresas, UCs e medição",
     ".NET · Container Apps · Parquet · DocumentDB"),
    ("03", ORANGE, "IA", "Avatar Studio", "Agentes e MCP sobre as APIs e os dados",
     "LangGraph · Azure OpenAI"),
    ("04", INK, "Analytics", "iDEA revisitado", "Indicadores e cruzamentos de mercado",
     "Parquet · Power BI"),
]
for i, (n, cor, nome, papel, t, stack) in enumerate(pilares):
    x = 0.6 + i * 3.1
    card(sl, x, 1.6, 2.85, 3.15)
    circle(sl, x + 0.25, 1.85, 0.55, cor, n)
    text(sl, x + 0.25, 2.55, 2.4, 1.4, [
        P(nome, 20, INK, True, font=HEAD, after=2),
        P(papel, 13, BLUE, True, after=6),
        P(t, 13, BODY, line=1.05),
    ])
    seta(sl, x + 0.25, 4.0, x + 2.6, 4.0, LINE, 0.75, head=False)
    text(sl, x + 0.25, 4.08, 2.4, 0.6, [P(stack, 12, INK, True)])
box(sl, 0.6, 4.98, 12.15, 0.55, fill=TINT_BLUE, line="8DA6F7", lw=1.25, dash=True, r=0.12)
text(sl, 0.9, 4.98, 2.0, 0.55, [P("INTEGRAÇÃO", 12, BLUE, True)], MSO_ANCHOR.MIDDLE)
text(sl, 2.9, 4.98, 9.7, 0.55,
     [P("APIs REST · Eventos (Service Bus) · MCP · serviços comuns: Log Audit, Loader, FlowCollector", 15, INK)],
     MSO_ANCHOR.MIDDLE)
box(sl, 0.6, 5.65, 12.15, 0.55, fill=NAVY, r=0.12)
text(sl, 0.9, 5.65, 2.0, 0.55, [P("BASE COMUM", 12, "FFB07A", True)], MSO_ANCHOR.MIDDLE)
text(sl, 2.9, 5.65, 9.7, 0.55,
     [P("Azure PaaS, sem VM · Entra ID · multi-tenant · observabilidade · esteira com IA · molde AI Studio", 15, WHITE)],
     MSO_ANCHOR.MIDDLE)

# =============== 5. Applications: gatilhos e filas ===============
sl = novo_slide("Gatilhos e filas no lugar de publicar", "PILAR 1 · APLICAÇÕES",
                "Azul: o comando vai. Laranja: o evento volta. A tela nunca espera.",
                REUNIAO + " · padrões: Async Request-Reply, Competing Consumers, Outbox", "apps")
cols = [0.6, 3.783, 6.966, 10.15]
W, H, Y1, Y2 = 2.6, 0.8, 1.65, 3.2
nos = [
    (0, Y1, "1 · Gatilho", "tela, integração, agenda", False), (1, Y1, "2 · API", "valida e responde 202", False),
    (2, Y1, "3 · Fila especializada", "reajuste, medição, ERP…", False), (3, Y1, "4 · Worker", "escala pela fila (KEDA)", False),
    (3, Y2, "5 · Banco + outbox", "transação curta no fim", True), (2, Y2, "6 · Evento publicado", "tópico do Service Bus", True),
    (1, Y2, "7 · Aviso na tela", "pendente, concluído", True), (0, Y2, "8 · Webhook", "sistemas do cliente", True),
]
for c, y, a, b, ev in nos:
    box(sl, cols[c], y, W, H, fill=TINT_OR if ev else WHITE, line=ORANGE if ev else BLUE, lw=1.75, r=0.12,
        paras=[{"runs": [(a, {"bold": True, "color": INK}), ("\n" + b, {})], "size": 13, "color": BODY,
                "align": PP_ALIGN.CENTER}],
        margin=(0.12, 0.04, 0.12, 0.04))
m1, m2 = Y1 + H / 2, Y2 + H / 2
for c in range(3):
    seta(sl, cols[c] + W, m1, cols[c + 1], m1, BLUE)
seta(sl, cols[3] + W / 2, Y1 + H, cols[3] + W / 2, Y2, BLUE)
for c in (3, 2, 1):
    seta(sl, cols[c], m2, cols[c - 1] + W, m2, ORANGE)
xg, xa, ymid = cols[1] + W / 2, cols[0] + W / 2, (Y1 + H + Y2) / 2
seta(sl, xg, Y2, xg, ymid, ORANGE, head=False)
seta(sl, xg, ymid, xa, ymid, ORANGE, head=False)
seta(sl, xa, ymid, xa, Y1 + H, ORANGE)
for i, (h3, t, hl) in enumerate([
    ("Dentro de cada processo", "Aloca o contrato, lê, calcula em tabela temporária, compara hash e grava só o que mudou.", False),
    ("Fila leve e painel de filas", "Cadastro simples não disputa com lote pesado. O suporte acompanha o tamanho de cada fila.", False),
    ("Ajuste: webhook não é tela", "Webhook serve sistema externo. Para o usuário, push em tempo real (SignalR ou Web PubSub).", True),
]):
    x = 0.6 + i * 4.15
    card(sl, x, 4.4, 3.85, 1.55, fill=TINT_OR if hl else CARD, line="F2B48D" if hl else LINE)
    text(sl, x + 0.25, 4.58, 3.4, 1.25, [P(h3, 15, ORANGE_T if hl else INK, True, font=HEAD, after=4),
                                          P(t, 13, BODY, line=1.05)])

# =============== 6. Dado comum × dado da aplicação ===============
sl = novo_slide("Comum no DataHub, específico na aplicação", "PILARES 1 + 2",
                "Consenso: tarifas, PLD, empresas e siglas buscados uma vez; cada cliente acessa só a sua porção.",
                REUNIAO + " · campos ilustrativos · padrão: Master Data Management", "dados")


def entidade(x, y, w, h, tag, idl, campos, dh=False):
    box(sl, x, y, w, h, fill=TINT_SKY if dh else WHITE, line=SKY if dh else BLUE, lw=1.75, r=0.14,
        anchor=MSO_ANCHOR.TOP, margin=(0.22, 0.16, 0.18, 0.12),
        paras=[P(tag, 12, SKY_T if dh else BLUE, True, after=6), P(idl, 12, BLUE, False, font=MONO, after=2)]
        + [P(c, 13, INK, after=2) for c in campos])


entidade(0.6, 2.6, 3.1, 2.0, "DATAHUB · EMPRESA", "id universal (GUID)",
         ["CNPJ e razão social (Receita)", "sigla e perfil CCEE", "atualizada pelos pipelines"], dh=True)
entidade(4.9, 1.6, 3.1, 1.75, "BEN RETAIL · CLIENTE", "correlationId → id", ["condição comercial", "ajuste local (ex.: sigla provisória)"])
entidade(4.9, 3.85, 3.1, 1.75, "ETRM · CONTRAPARTE", "correlationId → id", ["limite de crédito", "carteira de contratos"])
seta(sl, 3.7, 3.25, 4.9, 2.475, "0A84D6", kind=MSO_CONNECTOR.ELBOW)
seta(sl, 3.7, 3.95, 4.9, 4.725, "0A84D6", kind=MSO_CONNECTOR.ELBOW)
text(sl, 3.72, 3.37, 1.16, 0.48, [P("API e eventos", 11, MUTED, align=PP_ALIGN.CENTER)], MSO_ANCHOR.MIDDLE)
for i, (h3, f, ln, cor, lis) in enumerate([
    ("Fica no DataHub", TINT_SKY, "9CD3F7", SKY_T,
     ["Tarifas e PLD (menos a projeção)", "Empresas e siglas", "Medição e curvas de UC (proposta)"]),
    ("Fica na aplicação", TINT_BLUE, "AFC0FA", BLUE,
     ["Regra e configuração do negócio", "Contrato e operação do cliente", "Ajuste local sobre o dado comum"]),
]):
    y = 1.6 + i * 1.6
    card(sl, 8.4, y, 4.35, 1.45, fill=f, line=ln)
    text(sl, 8.62, y + 0.16, 3.95, 1.2, [P(h3, 15, cor, True, font=HEAD, after=4)]
         + [P(li, 13, BODY, bullet="dot", after=1) for li in lis])
card(sl, 8.4, 4.8, 4.35, 1.4, fill=TINT_OR, line="F2B48D")
text(sl, 8.62, 4.96, 3.95, 1.15, [
    P("Em aberto", 15, ORANGE_T, True, font=HEAD, after=4),
    P("Dono da informação, LGPD de pessoa física e isolamento: acesso com chave e certificado, como na CCEE.",
      13, BODY, line=1.05),
])

# =============== 7. DataHub: camadas ===============
sl = novo_slide("Landing, Raw e Curated: nosso Bronze, Silver e Gold", "PILAR 2 · DATALAKE",
                "Do original imutável ao dado pronto, cada camada com uma regra.",
                "Fonte: Paradigma DataHub (out/2026); mapeamento medalhão definido em 09/12/2026 · ODCS: Bitol",
                "datahub")
estagios = [
    ("ORIGEM", TINT_BLUE, BLUE, "Fontes", "CCEE, ANEEL, Receita, distribuidoras, FlowCollector"),
    ("BRONZE", "F3E6D8", "7A4A1E", "Landing", "original imutável; inválido vai à quarentena"),
    ("SILVER", "E7EBEF", "46525E", "Raw", "validado e padronizado, no formato da origem"),
    ("GOLD", "FFF1C2", "6E5300", "Curated", "regra do produto, última versão por chave"),
    ("ENTREGA", TINT_BLUE, BLUE, "Consumo", "API, Parquet para Analytics, agentes de IA"),
]
SW, GAP = 2.05, 0.475
for i, (tag, tf_, tc_, h3, t) in enumerate(estagios):
    x = 0.6 + i * (SW + GAP)
    card(sl, x, 1.6, SW, 1.75)
    box(sl, x + 0.16, 1.78, 0.22 + 0.105 * len(tag), 0.3, fill=tf_, r=0.08,
        paras=[P(tag, 11, tc_, True, align=PP_ALIGN.CENTER)], margin=(0.04, 0, 0.04, 0))
    text(sl, x + 0.16, 2.18, SW - 0.3, 1.1, [P(h3, 15, INK, True, font=HEAD, after=3), P(t, 12, BODY, line=1.05)])
    if i < 4:
        seta(sl, x + SW + 0.06, 2.475, x + SW + GAP - 0.06, 2.475, MUTED, 2.0)


def codigo(x, y, w, linhas, comentario=None):
    paras = []
    for i, ln in enumerate(linhas):
        runs = [(ln, {})]
        if i == 0 and comentario:
            runs.append(("  " + comentario, {"color": MUTED}))
        paras.append({"runs": runs, "size": 12, "color": INK, "font": MONO, "after": 1})
    h = 0.24 + 0.205 * len(linhas)
    box(sl, x, y, w, h, fill=CODE_BG, r=0.08, anchor=MSO_ANCHOR.MIDDLE, margin=(0.16, 0.06, 0.12, 0.06), paras=paras)
    return h


for i, (h3, linhas, com, legenda) in enumerate([
    ("Fonte / Grupo / Entidade",
     ["ccee_indices_pld", "landing/ccee/indices/pld/…", "curated: ccee_indices_pld → Parquet"], None,
     "Um nome do pipeline ao arquivo. Pipeline novo é um YAML, sem projeto nem worker novo."),
    ("Contrato da entidade",
     ["kind: DataContract", "id: ccee_indices_pld", "owner: time-datahub", "schema: [submercado, data, hora, valor]",
      "sla: { atualizacao: diaria }", "pii: false"], "# padrão ODCS v3",
     "Esquema, dono, SLA e LGPD num arquivo; o catálogo é gerado dos contratos."),
]):
    x = 0.6 + i * 6.2
    card(sl, x, 3.6, 5.95, 2.75)
    text(sl, x + 0.25, 3.76, 5.4, 0.35, [P(h3, 15, INK, True, font=HEAD)])
    h = codigo(x + 0.25, 4.17, 5.45, linhas, com)
    text(sl, x + 0.25, 4.17 + h + 0.1, 5.45, 0.55, [P(legenda, 13, BODY, line=1.05)])

# =============== 8. DataHub: versão e consumo ===============
sl = novo_slide("Versão publicada, rollback e entrega", "PILAR 2 · DATALAKE",
                "Cada carga do Curated publica uma versão em Parquet; o manifesto aponta a que vale.",
                "Padrões: Async Request-Reply e Valet Key (Azure Architecture Center) · Delta Lake, Apache Iceberg",
                "consumo")
text(sl, 0.6, 1.58, 5.9, 0.3, [P("curated/ccee/indices/pld/", 12, MUTED, font=MONO)])


def versao(x, y, w, a, b, fill, line):
    box(sl, x, y, w, 0.7, fill=fill, line=line, lw=1.75, r=0.1, margin=(0.16, 0.02, 0.1, 0.02),
        paras=[P(a, 12, INK, True, font=MONO), P(b, 12, MUTED)])


versao(0.6, 2.0, 2.6, "20261209141300/", "versão anterior", WHITE, LINE)
versao(0.6, 3.0, 2.6, "20261209141500/", "versão atual", TINT_BLUE, BLUE)
versao(4.2, 2.5, 2.3, "_manifest.json", "current: …141500", TINT_OR, ORANGE)
seta(sl, 4.2, 2.7, 3.2, 2.35, MUTED, dash=True, kind=MSO_CONNECTOR.ELBOW)
seta(sl, 4.2, 3.0, 3.2, 3.35, ORANGE, kind=MSO_CONNECTOR.ELBOW)
text(sl, 4.2, 3.28, 2.3, 0.45, [P("rollback: só o ponteiro muda", 11, MUTED, align=PP_ALIGN.CENTER)])
card(sl, 0.6, 4.0, 5.9, 1.8, fill=TINT_OR, line="F2B48D")
text(sl, 0.85, 4.16, 5.45, 1.55, [
    P("Recomendação", 15, ORANGE_T, True, font=HEAD, after=4),
    P("É o mesmo princípio do Delta Lake e do Iceberg: snapshot imutável e ponteiro atômico. Ajustes: versionar "
      "por partição (ex.: competência), não a entidade inteira; reter N versões; manter formato aberto para "
      "trocar de motor sem mover dado.", 13, BODY, line=1.05),
])
card(sl, 6.85, 1.6, 5.9, 1.6)
text(sl, 7.1, 1.76, 5.45, 1.35, [
    P("Consulta: última versão, em JSON", 15, INK, True, font=HEAD, after=4),
    P("Servida do Curated, que guarda a última versão por chave. Base transacional aqui não é problema: é a camada "
      "de serviço; o histórico fica no Parquet.", 13, BODY, line=1.05),
])
card(sl, 6.85, 3.4, 5.9, 2.4)
text(sl, 7.1, 3.56, 5.45, 2.1, [P("Extração grande: assíncrona", 15, INK, True, font=HEAD, after=6)] + [
    P(t, 13, BODY, bullet="num", after=3) for t in (
        "POST /exports responde 202 e um id",
        "job gera Parquet ou JSON em área restrita",
        "evento ou webhook avisa que está pronto",
        "link SAS com validade; a retenção apaga o arquivo",
    )])

# =============== 9. Base de leitura ===============
sl = novo_slide("Base de leitura: o ponto mais crítico", "PILAR 1 · APLICAÇÕES",
                "Três caminhos discutidos; a escolha sai de PoC com o volume do BEN Retail.",
                REUNIAO + " [00:20–01:18]", "leitura")
opcoes = [
    ("A", "Réplica do SQL", "Mesma estrutura; telas leem da réplica; fim do NOLOCK.",
     "nativo no Azure SQL (BC e Hyperscale), sem código", "2ª instância; defasagem de milissegundos"),
    ("B", "Base indexada por fila", "Evento grava documento pronto para grid, filtro e paginação (modelo Log Audit).",
     "leitura sem join e sem lock", "consultas modeladas antes; consistência eventual"),
    ("C", "Synapse / Parquet", "Histórico e análise em formato aberto, comprimido.",
     "barato e com SQL livre", "latência analítica: não serve à tela"),
]
for i, (letra, nome, como, pro, contra) in enumerate(opcoes):
    x = 0.6 + i * 4.15
    card(sl, x, 1.6, 3.85, 2.75)
    circle(sl, x + 0.25, 1.82, 0.5, [BLUE, SKY, INK][i], letra)
    text(sl, x + 0.9, 1.82, 2.8, 0.5, [P(nome, 16, INK, True, font=HEAD)], MSO_ANCHOR.MIDDLE)
    text(sl, x + 0.25, 2.45, 3.4, 1.85, [
        P(como, 13, BODY, line=1.05, after=6),
        {"runs": [("A favor: ", {"bold": True, "color": INK}), pro], "size": 13, "color": BODY, "after": 3},
        {"runs": [("Contra: ", {"bold": True, "color": ORANGE_T}), contra], "size": 13, "color": BODY},
    ])
card(sl, 0.6, 4.55, 12.15, 0.65)
text(sl, 0.85, 4.55, 11.7, 0.65, [{"runs": [("Consenso:  ", {"bold": True, "color": INK}),
     "curvas de 5 min e horárias em NoSQL (JSON por contrato e competência); histórico fechado (M-2) sai da base transacional."],
     "size": 13, "color": BODY}], MSO_ANCHOR.MIDDLE)
card(sl, 0.6, 5.35, 12.15, 0.85, fill=TINT_OR, line="F2B48D")
text(sl, 0.85, 5.35, 11.7, 0.85, [{"runs": [("Recomendação:  ", {"bold": True, "color": ORANGE_T}),
     "combinar por modalidade. SQL único com RCSI e índices no início; réplica gerenciada quando o volume pedir; "
     "base indexada para grids pesados; Synapse/Parquet para histórico e Analytics."],
     "size": 13, "color": BODY, "line": 1.05}], MSO_ANCHOR.MIDDLE)

# =============== 10. Modalidades de implantação ===============
sl = novo_slide("Uma arquitetura, cinco modalidades", "PILAR 1 · APLICAÇÕES",
                "O produto nasce preparado; cada recurso liga por configuração conforme a carteira cresce.",
                "Fonte: e-mail de W. Machado (09/12/2026) e reunião [01:20–01:40] · padrão: Deployment Stamps",
                "modalidades")
degraus = [
    ("1", "Multi-tenant", "Clientes menores: autoimplantação e ativação"),
    ("2", "Dedicado sem réplica", "Início da operação, 5 a 20 mil UCs"),
    ("3", "Dedicado com réplica", "Carteira em crescimento"),
    ("4", "Dedicado, várias réplicas", "Processamento segregado; grandes comercializadoras"),
    ("5", "Base indexada", "Grids e consultas, como alternativa ou complemento à réplica"),
]
BASE_Y, DW, DG = 4.45, 2.3, 0.1125
cores_deg = [TINT_BLUE, "D9E3FF", "C6D4FF", "B3C5FF", TINT_OR]
for i, (n, nome, t) in enumerate(degraus):
    h = 1.5 + i * 0.27
    x = 0.6 + i * (DW + DG)
    box(sl, x, BASE_Y - h, DW, h, fill=cores_deg[i], line="F2B48D" if i == 4 else "AFC0FA", lw=1.0, r=0.14,
        anchor=MSO_ANCHOR.TOP, margin=(0.18, 0.14, 0.14, 0.1),
        paras=[P(n, 20, ORANGE_T if i == 4 else BLUE, True, font=HEAD, after=2),
               P(nome, 14, INK, True, after=4, line=1.0), P(t, 12, BODY, line=1.05)])
seta(sl, 0.6, BASE_Y + 0.2, 12.75, BASE_Y + 0.2, MUTED, 1.5)
text(sl, 0.6, BASE_Y + 0.27, 12.15, 0.3, [P("mais UCs, mais recursos ligados — sem refatorar a aplicação", 11, MUTED, align=PP_ALIGN.RIGHT)])
for i, (h3, t, hl) in enumerate([
    ("Isolamento no núcleo",
     "Multi-tenant não pode depender do WHERE do desenvolvedor: o tenant é aplicado pela camada de dados e garantido "
     "no banco (Row-Level Security).", True),
    ("Liga por configuração",
     "Interfaces de escrita, leitura, busca e cache; o App Configuration escolhe o recurso por cliente. Limite para "
     "ligar a réplica: medir (500 mil foi estimativa).", False),
]):
    x = 0.6 + i * 6.2
    card(sl, x, 5.0, 5.95, 1.25, fill=TINT_OR if hl else CARD, line="F2B48D" if hl else LINE)
    text(sl, x + 0.25, 5.12, 5.45, 1.05, [P(h3, 14, ORANGE_T if hl else INK, True, font=HEAD, after=3),
                                           P(t, 12, BODY, line=1.05)])

# =============== 11. Custos (e-mail) ===============
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_MARKER_STYLE, XL_LABEL_POSITION

sl = novo_slide("O custo acompanha a carteira", "ESTIMATIVA",
                "Custo mensal de infraestrutura de produção por alternativa, em R$ mil (referencial).",
                "Fonte: e-mail de W. Machado (09/12/2026): estimativa preliminar com apoio de IA, sem licenciamento Paradigma",
                "custos")
cats = ["Implant.\n5 mil", "Ano 1\n25 mil", "Ano 2\n100 mil", "Ano 3\n250 mil", "Ano 4\n500 mil", "Ano 5\n1 milhão"]
series = [  # (nome, valores R$ mil, cor, espessura, destaque)
    ("SQL Enterprise + Always On", [20.8, 23.0, 46.1, 72.5, 123.3, 167.0], "C2CAD4", 1.5, False),
    ("Business Critical", [10.8, 20.6, 41.3, 80.5, 126.4, 182.5], "8A97A8", 1.5, False),
    ("SQL Standard + replicação", [12.1, 14.3, 28.7, 46.5, 80.0, 115.0], "5E6B7D", 1.5, False),
    ("Base única (General Purpose)", [6.2, 11.4, 22.9, 43.8, 71.0, 108.0], ORANGE, 2.25, True),
    ("Evolutiva (GP → Hyperscale)", [6.2, 11.4, 31.9, 61.8, 112.5, 172.9], BLUE, 3.0, True),
]
cd = CategoryChartData()
cd.categories = cats
for nome, vals, *_ in series:
    cd.add_series(nome, vals)
gf = sl.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(0.6), Inches(1.8), Inches(7.9), Inches(4.5), cd)
ch = gf.chart
ch.font.size = Pt(11)
ch.font.color.rgb = rgb(MUTED)
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.BOTTOM
ch.legend.include_in_layout = False
ch.legend.font.size = Pt(11)
va = ch.value_axis
va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = rgb("E3E8EF")
va.major_gridlines.format.line.width = Pt(0.75)
va.format.line.fill.background()
va.tick_labels.font.size = Pt(11)
va.tick_labels.number_format = '#,##0'
va.tick_labels.number_format_is_linked = False
ca = ch.category_axis
ca.format.line.color.rgb = rgb(LINE)
ca.tick_labels.font.size = Pt(11)
for s, (nome, vals, cor, lw, dest) in zip(ch.plots[0].series, series):
    s.smooth = False
    s.format.line.color.rgb = rgb(cor)
    s.format.line.width = Pt(lw)
    s.marker.style = XL_MARKER_STYLE.CIRCLE
    s.marker.size = 7 if dest else 5
    s.marker.format.fill.solid()
    s.marker.format.fill.fore_color.rgb = rgb(cor)
    s.marker.format.line.color.rgb = rgb(WHITE)
    if dest:
        dl = s.points[len(vals) - 1].data_label
        dl.has_text_frame = True
        dl.position = XL_LABEL_POSITION.ABOVE if cor == BLUE else XL_LABEL_POSITION.BELOW
        r_ = dl.text_frame.paragraphs[0].add_run()
        r_.text = f"{vals[-1]:.0f}".replace(".", ",")
        r_.font.size = Pt(12)
        r_.font.bold = True
        r_.font.color.rgb = rgb(cor)
text(sl, 0.62, 1.5, 3.0, 0.3, [P("R$ mil por mês", 11, MUTED)])
card(sl, 8.8, 1.6, 3.95, 2.75)
text(sl, 9.02, 1.75, 3.55, 0.35, [P("Acumulado em 5 anos", 15, INK, True, font=HEAD)])
acum = [("Base única (GP)", "R$ 3,09 mi", False), ("SQL Standard + replicação", "R$ 3,41 mi", False),
        ("Evolutiva (GP → Hyperscale)", "R$ 4,69 mi", True), ("SQL Enterprise + Always On", "R$ 5,18 mi", False),
        ("Business Critical", "R$ 5,42 mi", False)]
for i, (nome, val, dest) in enumerate(acum):
    y = 2.2 + i * 0.4
    if dest:
        box(sl, 8.95, y - 0.03, 3.65, 0.38, fill=TINT_BLUE, r=0.08)
    text(sl, 9.05, y, 2.45, 0.32, [P(nome, 12, BLUE if dest else BODY, dest)], MSO_ANCHOR.MIDDLE)
    text(sl, 11.45, y, 1.1, 0.32, [P(val, 12, BLUE if dest else INK, True, align=PP_ALIGN.RIGHT)], MSO_ANCHOR.MIDDLE)
card(sl, 8.8, 4.5, 3.95, 1.8, fill=TINT_OR, line="F2B48D")
text(sl, 9.02, 4.62, 3.55, 1.6, [
    P("Leitura", 14, ORANGE_T, True, font=HEAD, after=3),
    P("A evolutiva custa o mesmo que a base única até 25 mil UCs e só sobe com a carteira. As alternativas não têm "
      "capacidade equivalente: validar com a Infra antes do CTO.", 12, BODY, line=1.05),
])

# =============== 13. Engenharia ===============
sl = novo_slide("Nasce no molde, segue pela esteira", "BASE COMUM · ENGENHARIA",
                "Cada recurso do Azure tem equivalente local; produção só pela esteira.",
                REUNIAO + " [01:18–01:54] · Paradigma AI Studio · Microsoft Learn: Aspire", "engenharia")
etapas = [("1 · Molde do arquiteto", "API, Worker, React, DACPAC, RBAC"),
          ("2 · Fábrica com IA", "issue → código → pull request"),
          ("3 · Esteira de deploy", "padrão direto; Synapse e afins com aprovação")]
for i, (a, b) in enumerate(etapas):
    x = 0.6 + i * 4.15
    box(sl, x, 1.6, 3.85, 0.9, fill=WHITE, line=BLUE, lw=1.75, r=0.12,
        paras=[{"runs": [(a, {"bold": True, "color": INK}), ("\n" + b, {})], "size": 13, "color": BODY,
                "align": PP_ALIGN.CENTER}], margin=(0.12, 0.04, 0.12, 0.04))
    if i < 2:
        seta(sl, x + 3.85, 2.05, x + 4.15, 2.05, BLUE)
tabela(sl, 0.6, 2.8, [2.6, 4.0], [
    ["No Azure", "Na máquina do dev"],
    ["Azure SQL", "SQL Server em container + DACPAC"],
    ["Service Bus", "Service Bus Emulator oficial"],
    ["Blob / Data Lake", "Azurite"],
    ["Synapse / Fabric", "DuckDB sobre o mesmo Parquet"],
    ["NoSQL, Meilisearch, Redis", "containers oficiais"],
], row_h=0.44, cores={(r, 0): MUTED for r in range(1, 6)})
card(sl, 7.55, 2.8, 5.2, 2.64)
text(sl, 7.8, 2.96, 4.7, 2.4, [P("Regras da base comum", 15, INK, True, font=HEAD, after=6)] + [
    P(t, 13, BODY, bullet="dot", after=4, line=1.05) for t in (
        "Nada novo em VM: Azure SQL e PaaS",
        "Ninguém mexe em produção à mão",
        "Banco como código e massa de teste por funcionalidade",
        "Um comando sobe tudo local (.NET Aspire ou compose)",
    )])

# =============== 14. Transição ===============
sl = novo_slide("Do legado ao novo, sem big bang", "TRANSIÇÃO",
                "Uns nascem do zero, outros se ajustam; o legado convive até a virada.",
                REUNIAO + " · padrões: Strangler Fig e Anti-Corruption Layer", "transicao")
tabela(sl, 0.6, 1.6, [1.75, 1.6, 3.75], [
    ["Produto", "Estratégia", "O que muda"],
    ["BEN Retail", "Novo", "v0 da nova arquitetura e 1º consumidor do DataHub"],
    ["Novo ETRM", "Reescrita", "fork em Y a partir do v0; dados mais leves"],
    ["DataHub", "Novo", "tarifas, PLD, empresas e siglas num lugar só"],
    ["BEN4U", "Ajuste", "consome do novo ETRM; o que é dele fica nele"],
    ["FlowCollector", "Ajuste", "integração CCEE e UCs publicam no DataHub"],
], row_h=0.6, head_h=0.45,
    cores={(1, 1): BLUE, (2, 1): ORANGE_T, (3, 1): BLUE, (4, 1): BODY, (5, 1): BODY})
text(sl, 8.0, 1.6, 4.75, 0.3, [P("PRIMEIRO CASO: LOG DO ETRM → LOG AUDIT", 11, MUTED, True)])
passos = ["1 · Flag liga/desliga grava nos dois", "2 · Compara os registros por um período",
          "3 · Desliga o log no ETRM", "4 · Mesmo roteiro em cada funcionalidade"]
for i, t in enumerate(passos):
    y = 1.95 + i * 0.75
    ultimo = i == len(passos) - 1
    box(sl, 8.0, y, 4.75, 0.48, fill=WHITE, line="8A97A8" if ultimo else BLUE, lw=1.5, r=0.1,
        paras=[P(t, 13, MUTED if ultimo else INK, True, align=PP_ALIGN.CENTER)], margin=(0.18, 0.02, 0.1, 0.02))
    if not ultimo:
        seta(sl, 10.375, y + 0.5, 10.375, y + 0.73, BLUE, 2.0)
card(sl, 8.0, 5.0, 4.75, 1.3, fill=TINT_OR, line="F2B48D")
text(sl, 8.22, 5.13, 4.35, 1.1, [
    P("Ajuste: sem batelada única", 14, ORANGE_T, True, font=HEAD, after=3),
    P("Migrador por funcionalidade, ensaio contínuo e virada por onda de clientes, com volta pela flag.",
      13, BODY, line=1.05),
])

# =============== 15. Decisões e próximos passos ===============
sl = novo_slide("Decisões e próximos passos", "PARA DECIDIR",
                "O levantamento com a Infraestrutura alimenta a conversa com o CTO.",
                "Fontes: reunião e e-mail de W. Machado (09/12/2026)", "decisoes")
tabela(sl, 0.6, 1.6, [0.55, 3.6, 8.0], [
    ["#", "Tema", "Como decidir"],
    ["1", "Base de leitura", "PoC: réplica gerenciada × base indexada, com o volume do BEN Retail"],
    ["2", "Modalidades e réplica", "Testes de capacidade por volume; definir o limite para ligar a réplica"],
    ["3", "Custos", "Validar com Infra: licenciamento, VM × Azure SQL (GP, BC, Hyperscale), custo por UC"],
    ["4", "Multi-tenant", "Isolamento no núcleo (Row-Level Security) antes do 1º cliente compartilhado"],
    ["5", "Plataforma de dados", "DataHub com tarifas, PLD, empresas e siglas; definir dono e LGPD"],
    ["6", "Fronteiras de produto", "BEN Retail × ETRM × BEN e o fork em Y para o novo ETRM"],
    ["7", "Novo ETRM", "Elencar o escopo e o ponto de partida a partir do v0 do BEN Retail"],
], cores={(r, 0): MUTED for r in range(1, 8)})
box(sl, 0.6, 5.25, 12.15, 0.8, fill=BLUE, r=0.14,
    paras=[P("Próximo passo: consolidar custos e alternativas com a Infraestrutura e levar ao CTO.",
             17, WHITE, True, align=PP_ALIGN.CENTER)], margin=(0.35, 0.05, 0.35, 0.05))

# =============== ordem final: capa, conteúdo, encerramento; sem o slide de exemplo ===============
lst = prs.slides._sldIdLst
for sid in list(lst):
    part = prs.part.related_part(sid.rId)
    if part is exemplo.part:
        prs.part.drop_rel(sid.rId)
        lst.remove(sid)
    elif part is encerramento.part:
        lst.remove(sid)
        lst.append(sid)

prs.save(SAIDA)
print(f"ok: {SAIDA} ({len(prs.slides)} slides)")
