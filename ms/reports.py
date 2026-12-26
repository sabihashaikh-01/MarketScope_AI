import io
import re
import unicodedata
from datetime import date
from xml.sax.saxutils import escape
import pandas as pd
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from openpyxl import Workbook
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, CondPageBreak
from ms.finance import analyse

INK, CORAL, GOLD, PAPER, TEAL = (HexColor(c) for c in ("#14332E","#C4431F","#F2B134","#F3F7F2","#2F8F78"))
LIMITS = "MarketScope AI can make mistakes. Please double-check responses against original sources. AI text is interpretation and may contain errors. A citation shows a source was supplied, not that the claim is verified. Unavailable information is not estimated."
COLS = ["id","title","url","publisher","published","retrieved","category","claim","type","verification","link"]

def safe(v):
    return "'" + v if isinstance(v, str) and v.startswith(("=","+","-","@")) else v

def register(r):
    return pd.DataFrame(r["sources"], columns=COLS).map(safe)

def blocks(r):
    yield "Research scope", f"Period: {r['period']}. AI: {', '.join(r['providers']) or 'none'}. Generated {date.today()}."
    yield from r["sections"].items()
    if r["financials"]:
        ratios = analyse(pd.DataFrame(r["financials"])).set_index("year").T
        yield "Financial ratios (decimals)", "\n".join(f"{n}: " + "; ".join(f"{y} = " + ("unavailable" if pd.isna(v) else f"{v:.3f}") for y,v in row.items()) for n,row in ratios.iterrows())
        yield "Financial data provenance", r["fin_label"]
    yield "Research limitations", LIMITS
    yield "Source register", "\n".join(f"{s['id']} {s['title']} ({s['type']}, {s['retrieved']}) {s['url']}" for s in r["sources"]) or "No sources recorded."

def clean_text(t):
    t = unicodedata.normalize("NFKC", t)
    for a, b in (("\u2010","-"),("\u2011","-"),("\u2012","-"),("\u2212","-"),("\u2248","~"),("\u2265",">="),("\u2264","<="),("\u2192","->")):
        t = t.replace(a, b)
    return t.encode("cp1252", "replace").decode("cp1252")

def parse(text):
    """Turn simple Markdown into (kind, value) pieces."""
    table = []
    for raw in clean_text(text).splitlines() + [""]:
        line = raw.strip()
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", c) for c in cells if c):
                table.append(cells)
            continue
        if table:
            yield "table", table
            table = []
        if not line or re.fullmatch(r"[-*_]{3,}", line):
            continue
        if line.startswith("#"):
            yield "heading", line.lstrip("# ").replace("**", "")
        elif re.match(r"[-*\u2022]\s+", line):
            yield "bullet", re.sub(r"^[-*\u2022]\s+", "", line)
        else:
            yield "text", line

def rich(t):
    t = escape(re.sub(r"<br\s*/?>", "\n", t))
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<i>\1</i>", t)
    return t.replace("\n", "<br/>")

def styles():
    base = getSampleStyleSheet()
    make = lambda n, **k: ParagraphStyle(n, parent=base["BodyText"], **{"textColor": INK, **k})
    return {"text": make("t", fontSize=10, leading=15, spaceAfter=6),
        "bullet": make("b", fontSize=10, leading=15, leftIndent=14, bulletIndent=3, spaceAfter=3),
        "h1": make("h1", fontName="Times-Bold", fontSize=20, leading=25, spaceBefore=18, spaceAfter=4),
        "h2": make("h2", fontName="Helvetica-Bold", fontSize=12, leading=16, spaceBefore=12, spaceAfter=6, textColor=CORAL),
        "cell": make("c", fontSize=8.5, leading=11),
        "head": make("hd", fontName="Helvetica-Bold", fontSize=8.5, leading=11)}

def grid(rows, css, width=470):
    n = max(len(x) for x in rows)
    rows = [x + [""] * (n - len(x)) for x in rows]
    size = [min(max(max(len(x[i]) for x in rows), 7), 55) for i in range(n)]
    data = [[Paragraph(rich(c), css["head" if j == 0 else "cell"]) for c in x] for j, x in enumerate(rows)]
    t = Table(data, colWidths=[width * v / sum(size) for v in size], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),HexColor("#FDF0CC")), ("LINEABOVE",(0,0),(-1,0),1.5,INK),
        ("LINEBELOW",(0,0),(-1,-1),.4,HexColor("#B8C9C3")), ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("TOPPADDING",(0,0),(-1,-1),5), ("BOTTOMPADDING",(0,0),(-1,-1),5)]))
    return t

def bars(years, series):
    d, ch = Drawing(470, 210), VerticalBarChart()
    ch.x, ch.y, ch.width, ch.height = 50, 25, 405, 145
    ch.data = [v for _, v, _ in series]
    ch.categoryAxis.categoryNames = years
    lowest = min(x for v in ch.data for x in v)
    ch.valueAxis.valueMin = min(0, lowest * 1.1)
    for i, (name, _, color) in enumerate(series):
        ch.bars[i].fillColor = color
        d.add(Rect(50 + i * 140, 192, 9, 9, fillColor=color, strokeColor=None))
        d.add(String(64 + i * 140, 193, name, fontSize=9, fillColor=INK))
    d.add(ch)
    return d

def charts(r, css):
    if not r["financials"]:
        return []
    df = pd.DataFrame(r["financials"]).sort_values("year")
    ratios = analyse(df)
    out = [CondPageBreak(330), Paragraph("Financial picture", css["h1"])]
    sets = (("Revenue and net income", df, (("Revenue","revenue",TEAL), ("Net income","net_income",GOLD)), 1),
            ("Margins (%)", ratios, (("Gross","Gross margin",TEAL), ("Operating","Operating margin",GOLD), ("Net","Net margin",CORAL)), 100))
    for title, frame, cols, scale in sets:
        use = [c for c in cols if c[1] in frame and frame[c[1]].notna().all()]
        if use:
            series = [(n, [float(v) * scale for v in frame[c]], color) for n, c, color in use]
            out += [CondPageBreak(250), Paragraph(title, css["h2"]), bars([str(int(y)) for y in frame.year], series)]
    pct = {"Gross margin","Operating margin","Net margin","Return on assets","Return on equity","Revenue growth","Net income growth"}
    rows = [["Ratio"] + [str(int(y)) for y in ratios.year]]
    for n in ratios.columns[1:]:
        rows.append([n] + ["n/a" if pd.isna(v) else f"{v:.1%}" if n in pct else f"{v:.2f}x" for v in ratios[n]])
    return out + [Paragraph("Ratio table", css["h2"]), grid(rows, css), Paragraph(escape(r["fin_label"]), css["text"])]

def pdf(r):
    out, css = io.BytesIO(), styles()
    def cover(c, d):
        w, h = c._pagesize
        c.setFillColor(PAPER); c.rect(0, 0, w, h, fill=1, stroke=0)
        c.setFillColor(INK); c.rect(0, h - 18, w, 18, fill=1, stroke=0)
        c.setStrokeColor(TEAL); c.setLineWidth(1)
        for radius in range(40, 240, 32): c.circle(w - 60, h - 110, radius)
        c.setFillColor(INK); c.setFont("Times-Bold", 17); c.drawString(60, h - 90, "MarketScope AI")
        p = Paragraph(escape(clean_text(r["company"])), ParagraphStyle("title", fontName="Times-Bold", fontSize=40, leading=46, textColor=INK))
        _, ph = p.wrap(w - 120, 300); p.drawOn(c, 60, 420)
        c.setFillColor(GOLD); c.rect(60, 395, 120, 8, fill=1, stroke=0)
        c.setFillColor(INK); c.setFont("Helvetica", 13); c.drawString(60, 365, "Company and market intelligence report")
        c.setFont("Helvetica", 10); c.drawString(60, 90, f"Generated {date.today():%d %B %Y}. Period: {clean_text(r['period'])}")
        c.drawString(60, 72, "MarketScope AI can make mistakes. Please double-check against original sources.")
    def page(c, d):
        w, h = c._pagesize
        c.setStrokeColor(INK); c.line(60, 45, w - 60, 45)
        c.setFillColor(INK); c.setFont("Helvetica", 8)
        c.drawString(60, 32, "MarketScope AI. Double-check important information.")
        c.drawRightString(w - 60, 32, f"Page {d.page}")
    story = [PageBreak()]
    for title, text in blocks(r):
        if title.startswith("Financial"):
            continue
        if title == "Research limitations":
            story += charts(r, css)
        story += [CondPageBreak(110), Paragraph(escape(clean_text(title)), css["h1"])]
        if title == "Source register":
            rows = [["ID","Source","Status"]] + [[s["id"], s["title"][:90], f"{s['type']}, {s['verification']}"] for s in r["sources"]]
            story.append(grid(rows, css))
            for s in r["sources"]:
                url = escape(s["url"], {'"': "&quot;"})
                story.append(Paragraph(f'{s["id"]}: <link href="{url}" color="#C4431F">{url}</link>', css["cell"]))
            continue
        for kind, value in parse(text):
            if kind == "table": story += [grid(value, css), Spacer(1, 8)]
            elif kind == "heading": story.append(Paragraph(rich(value), css["h2"]))
            elif kind == "bullet": story.append(Paragraph(rich(value), css["bullet"], bulletText="\u2022"))
            else: story.append(Paragraph(rich(value), css["text"]))
    SimpleDocTemplate(out, leftMargin=60, rightMargin=60, topMargin=55, bottomMargin=65).build(story, onFirstPage=cover, onLaterPages=page)
    return out.getvalue()

def docx(r):
    doc, out = Document(), io.BytesIO()
    doc.add_heading("MarketScope AI", 0); doc.add_heading(clean_text(r["company"]), 1); doc.add_page_break()
    plain = lambda t: "".join(ch for ch in re.sub(r"<br\s*/?>", " ", t).replace("**", "") if ch >= " ")
    for title, text in blocks(r):
        doc.add_heading(title, 1)
        for kind, value in parse(text):
            if kind == "table":
                t = doc.add_table(rows=len(value), cols=max(map(len, value)))
                t.style = "Light Grid Accent 1"
                for i, row in enumerate(value):
                    for j, cell in enumerate(row): t.cell(i, j).text = plain(cell)
            elif kind == "heading": doc.add_heading(plain(value), 2)
            else: doc.add_paragraph(plain(value), style="List Bullet" if kind == "bullet" else None)
    field = OxmlElement("w:fldSimple"); field.set(qn("w:instr"), "PAGE")
    doc.sections[0].footer.paragraphs[0]._p.append(field)
    doc.save(out); return out.getvalue()

def xlsx(r):
    wb, out = Workbook(), io.BytesIO()
    wb.active.title = "Report"
    for title, body in blocks(r):
        for line in body.splitlines():
            wb.active.append([title, safe("".join(ch for ch in line if ch >= " "))])
    for name, df in (("Financials", pd.DataFrame(r["financials"])), ("Sources", register(r))):
        ws = wb.create_sheet(name); ws.append(list(df.columns))
        for row in df.astype(object).where(df.notna(), None).values.tolist(): ws.append(row)
    for ws in wb:
        ws.column_dimensions["A"].width = 24; ws.column_dimensions["B"].width = 90
    wb.save(out); return out.getvalue()
