import xml.dom.minidom
from tracked import tracked_paragraph, accept_all, reject_all
RUNS = [("Pay within ", ""), ("30", "<w:rPr><w:b/></w:rPr>"), (" days.", "")]

def test_round_trip():
    x, _ = tracked_paragraph(RUNS, "Pay within 14 days.")
    assert accept_all(x) == "Pay within 14 days."
    assert reject_all(x) == "Pay within 30 days."

def test_only_changed_word_marked():
    _, s = tracked_paragraph(RUNS, "Pay within 14 days.")
    assert s["deleted"] == 1 and s["inserted"] == 1

def test_well_formed_xml_and_style_kept():
    x, _ = tracked_paragraph(RUNS, "Pay within 14 days.")
    xml.dom.minidom.parseString(x)
    assert '<w:ins w:id="2" w:author="AI reviewer" w:date="2026-12-16T00:00:00Z"><w:r><w:rPr><w:b/></w:rPr><w:t' in x

def test_no_change():
    x, s = tracked_paragraph(RUNS, "Pay within 30 days.")
    assert "<w:ins" not in x and "<w:del" not in x

def test_escaping():
    x, _ = tracked_paragraph([("A & B", "")], "A & C <x>")
    xml.dom.minidom.parseString(x)
