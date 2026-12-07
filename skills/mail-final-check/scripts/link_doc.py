#!/usr/bin/env python3
"""글(txt)을 Word(docx)로 바꾼다. 주소는 눌리는 링크가 된다.
Gmail 연결 도구는 본문 주소를 google.com/url 우회 주소로 바꾸지만 첨부 파일 안은 건드리지 않는다.
그래서 링크가 꼭 필요한 메일은 본문에서 주소를 빼고 이 파일을 붙인다.

  python3 link_doc.py 글.txt 결과.docx   (pip install python-docx)

- 줄 전체가 주소면 그 줄이 링크가 된다. 줄 가운데 주소도 그 부분만 링크가 된다.
- 첫 줄(비어 있지 않은)은 제목, "1. " 로 시작하는 줄과 [한눈에] 같은 줄은 굵은 소제목.
- ===== 줄은 뺀다.
- 만든 뒤 글이 원본과 같은지 스스로 대조하고, 다르면 종료코드 1.
"""
import os, re, sys
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.opc.constants import RELATIONSHIP_TYPE as RT

FONT = os.environ.get('LINK_DOC_FONT', 'Apple SD Gothic Neo')  # 윈도우는 Malgun Gothic
URL = re.compile(r'https?://[^\s<>()"]+|(?<![\w@.-])(?:[a-z0-9-]+\.)+(?:kr|com|net|org|io|ai|me|co|app|dev)(?:/[^\s<>()"]*)?', re.I)


def run(p, text, bold=False, size=None):
    r = p.add_run(text); r.bold = bold
    r.font.name = FONT; r._element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), FONT)
    if size: r.font.size = Pt(size)


def link(p, url, text):
    rid = p.part.relate_to(url, RT.HYPERLINK, is_external=True)
    h = OxmlElement('w:hyperlink'); h.set(qn('r:id'), rid)
    r = OxmlElement('w:r'); rp = OxmlElement('w:rPr')
    f = OxmlElement('w:rFonts')
    for a in ('w:ascii', 'w:hAnsi', 'w:eastAsia'): f.set(qn(a), FONT)
    rp.append(f)
    c = OxmlElement('w:color'); c.set(qn('w:val'), '1155CC'); rp.append(c)
    u = OxmlElement('w:u'); u.set(qn('w:val'), 'single'); rp.append(u)
    r.append(rp); t = OxmlElement('w:t'); t.text = text; t.set(qn('xml:space'), 'preserve'); r.append(t)
    h.append(r); p._p.append(h)


def line_with_links(p, s, bold=False, size=None):
    pos = 0
    for m in URL.finditer(s):
        if m.start() > pos: run(p, s[pos:m.start()], bold, size)
        u = m.group(0).rstrip('.,')
        link(p, u if u.startswith('http') else 'https://' + u, u)
        pos = m.start() + len(u)
    if pos < len(s): run(p, s[pos:], bold, size)


def build(src, out):
    lines = [l.rstrip() for l in open(src, encoding='utf-8-sig').read().splitlines()]
    keep = [l for l in lines if not re.fullmatch(r'=+', l.strip())]
    doc = Document()
    st = doc.styles['Normal']; st.font.name = FONT; st.font.size = Pt(11)
    st.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), FONT)
    st.paragraph_format.space_after = Pt(4); st.paragraph_format.line_spacing = 1.3
    first, gap = True, False
    for l in keep:
        s = l.strip()
        if not s: gap = True; continue
        p = doc.add_paragraph()
        if first:
            line_with_links(p, s, True, 16); first = False
        elif re.match(r'^\d+\. ', s) or re.fullmatch(r'\[[^\]]+\]', s):
            p.paragraph_format.space_before = Pt(14); line_with_links(p, s, True, 13)
        elif re.match(r'^\[[^\]]+\] ', s):
            p.paragraph_format.space_before = Pt(8); line_with_links(p, s, True)
        else:
            if gap: p.paragraph_format.space_before = Pt(10)
            line_with_links(p, s)
        gap = False
    doc.save(out)
    got = [p.text for p in Document(out).paragraphs]
    want = [l.strip() for l in keep if l.strip()]
    if got != want:
        print('글이 원본과 다르다:', [(a, b) for a, b in zip(want, got) if a != b][:3]); return 1
    print(f'{out}: 문단 {len(got)}개, 원본과 같음')
    return 0


if __name__ == '__main__':
    sys.exit(build(sys.argv[1], sys.argv[2]))
