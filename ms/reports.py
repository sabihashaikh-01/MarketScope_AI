import io
from datetime import date
from xml.sax.saxutils import escape
import pandas as pd
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from openpyxl import Workbook
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.shapes import Drawing
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table
from ms.finance import analyse

NAVY, GOLD = HexColor("#101C2B"), HexColor("#C5A477")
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

def pdf(r):
    out, css = io.BytesIO(), getSampleStyleSheet()
    def cover(c, d):
        c.setFillColor(NAVY); c.rect(0,0,*c._pagesize,fill=1)
        c.setStrokeColor(GOLD); c.circle(100,690,28); c.setFillColor(GOLD)
        p = c.beginPath(); p.moveTo(100,715); p.lineTo(108,690); p.lineTo(100,665); p.lineTo(92,690); p.close(); c.drawPath(p,fill=1)
        c.setFont("Times-Roman",36); c.drawString(72,500,"MarketScope AI")
        c.setFillColor(HexColor("#F4EBDD")); c.setFont("Times-Roman",22); c.drawString(72,455,r["company"][:45])
        c.setFont("Helvetica",11); c.drawString(72,100,f"Intelligence report, {date.today()}")
    def number(c, d):
        c.drawRightString(520,30,f"Page {d.page}")
    story = [PageBreak()]
    for title, body in blocks(r):
        story.append(Paragraph(escape(title), css["Heading1"]))
        story += [Paragraph(escape(l), css["BodyText"]) for l in body.splitlines() if l.strip()]
    rows = [x for x in r["financials"] if pd.notna(x.get("revenue"))]
    if rows:
        d, ch = Drawing(440,200), VerticalBarChart()
        ch.x, ch.y, ch.width, ch.height = 50,30,370,150
        ch.data = [[x["revenue"] for x in rows]]; ch.categoryAxis.categoryNames = [str(x["year"]) for x in rows]
        ch.bars[0].fillColor = HexColor("#648B86"); ch.valueAxis.valueMin = 0; d.add(ch)
        story += [Spacer(1,20), Paragraph("Revenue by year", css["Heading2"]), d]
    SimpleDocTemplate(out).build(story, onFirstPage=cover, onLaterPages=number)
    return out.getvalue()

def docx(r):
    doc, out = Document(), io.BytesIO()
    doc.add_heading("MarketScope AI", 0); doc.add_heading(r["company"], 1); doc.add_page_break()
    for title, body in blocks(r):
        doc.add_heading(title, 1)
        for line in body.splitlines():
            if line.strip(): doc.add_paragraph("".join(ch for ch in line if ch >= " "))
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
