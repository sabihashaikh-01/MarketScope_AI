import io, json
from pathlib import Path
import pytest
from docx import Document
from openpyxl import load_workbook
from streamlit.testing.v1 import AppTest
from ms import dossier, reports
from ms.research import add_sources, generate, valid_url

def test_sources():
    s = []
    add_sources(s, [{"url":"https://example.com/a"},{"url":"https://example.com/a/"},{"url":"ftp://x.y"}], "x")
    assert len(s) == 1 and not valid_url("javascript:alert(1)")

def test_fallback():
    def fail(p): raise TimeoutError
    assert generate("x", [("Gemini",fail),("Groq",lambda p:"ok")]) == ("ok","Groq")
    with pytest.raises(RuntimeError): generate("x", [("Gemini",fail)])

def test_exports_and_roundtrip():
    r = dossier.demo()
    assert dossier.restore(json.dumps(r)) == r
    assert reports.pdf(r).startswith(b"%PDF")
    assert Document(io.BytesIO(reports.docx(r))).paragraphs
    assert load_workbook(io.BytesIO(reports.xlsx(r)))["Sources"].max_row == 3
    with pytest.raises(ValueError): dossier.restore('{"company":1}')

def test_app_starts():
    a = AppTest.from_file(str(Path(__file__).parents[1]/"app.py")).run(timeout=30)
    assert not a.exception and any("can make mistakes" in m.value for m in a.markdown)

@pytest.mark.parametrize("name", ["brief","gather","quantify","verify","publish"])
def test_screen(name):
    a = AppTest.from_string(f"import streamlit as st\nfrom ms import dossier, screens\nst.session_state.setdefault('r', dossier.demo())\nscreens.{name}()").run(timeout=30)
    assert not a.exception and not a.error
