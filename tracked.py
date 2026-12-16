"""Write an AI edit back into a Word paragraph as real tracked changes (w:ins / w:del),
touching only the words that changed and keeping each run's formatting."""
import difflib, re
from xml.sax.saxutils import escape

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def tokens(text):
    return re.findall(r"\s+|[^\s]+", text)


def runs_to_chars(runs):
    """runs: list of (text, rPr_xml). Return per-character rPr so formatting survives."""
    chars = []
    for text, rpr in runs:
        chars += [(c, rpr) for c in text]
    return chars


def _run(text, rpr, deleted=False):
    tag = "w:delText" if deleted else "w:t"
    return f'<w:r>{rpr}<{tag} xml:space="preserve">{escape(text)}</{tag}></w:r>'


def _group(chars, deleted=False):
    out, buf, cur = [], "", None
    for c, rpr in chars:
        if rpr != cur and buf:
            out.append(_run(buf, cur, deleted)); buf = ""
        buf += c; cur = rpr
    if buf:
        out.append(_run(buf, cur, deleted))
    return "".join(out)


def tracked_paragraph(runs, new_text, author="AI reviewer", date="2026-12-16T00:00:00Z"):
    old_chars = runs_to_chars(runs)
    old_text = "".join(c for c, _ in old_chars)
    a, b = tokens(old_text), tokens(new_text)
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    pos = [0]
    for t in a:
        pos.append(pos[-1] + len(t))
    xml, rid, stats = [], 1, {"inserted": 0, "deleted": 0, "kept": 0}
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        seg = old_chars[pos[i1]:pos[i2]]
        if op == "equal":
            xml.append(_group(seg)); stats["kept"] += i2 - i1
            continue
        if op in ("delete", "replace"):
            xml.append(f'<w:del w:id="{rid}" w:author="{author}" w:date="{date}">{_group(seg, True)}</w:del>'); rid += 1
            stats["deleted"] += i2 - i1
        if op in ("insert", "replace"):
            style = seg[0][1] if seg else (old_chars[pos[i1] - 1][1] if pos[i1] else (runs[0][1] if runs else ""))
            ins = "".join(b[j1:j2])
            xml.append(f'<w:ins w:id="{rid}" w:author="{author}" w:date="{date}">{_run(ins, style)}</w:ins>'); rid += 1
            stats["inserted"] += j2 - j1
    return f"<w:p {W}>" + "".join(xml) + "</w:p>", stats


def accept_all(p_xml):
    p = re.sub(r"<w:del .*?</w:del>", "", p_xml, flags=re.S)
    return "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", p))


def reject_all(p_xml):
    p = re.sub(r"<w:ins .*?</w:ins>", "", p_xml, flags=re.S)
    return "".join(re.findall(r"<w:(?:t|delText)[^>]*>(.*?)</w:(?:t|delText)>", p))
