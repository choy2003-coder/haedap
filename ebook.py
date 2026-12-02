"""칼럼·분야 안내를 모아 분야별 PDF 가이드북을 만듭니다.

build.py 가 사이트를 만들 때 호출합니다. 글이 늘면 다음 빌드에서 책도 자동으로 늘어납니다.
WeasyPrint(와 시스템 pango)가 없으면 조용히 건너뜁니다.
"""
import hashlib
import html
import json
import os
import re

BOOKS = {
    "divorce": {"category": "이혼", "parent": "divorce", "file": "divorce-guide.pdf",
                "title": "이혼 가이드북", "subtitle": "협의이혼·재판이혼·재산분할·양육권·양육비·상간소송"},
    "criminal": {"category": "형사", "parent": "criminal", "file": "criminal-guide.pdf",
                 "title": "형사 사건 가이드북", "subtitle": "경찰 조사·형사재판·성범죄·사기·음주운전"},
}

CSS = """
@page { size: A4; margin: 22mm 20mm 22mm 20mm;
  @bottom-center { content: counter(page); font-size: 9pt; color: #888; }
  @top-right { content: string(chapter); font-size: 8.5pt; color: #999; } }
@page:first { @bottom-center { content: none; } @top-right { content: none; } }
html { font-family: "Noto Sans CJK KR", "Noto Sans KR", sans-serif; font-size: 10.5pt; line-height: 1.75; color: #222; }
.cover { page-break-after: always; height: 240mm; display: flex; flex-direction: column; justify-content: center; }
.cover .band { height: 8px; background: #1d3f73; margin-bottom: 28mm; }
.cover h1 { font-size: 32pt; color: #1d3f73; margin: 0 0 6mm; line-height: 1.3; }
.cover .sub { font-size: 13pt; color: #555; margin-bottom: 30mm; }
.cover .who { font-size: 12pt; line-height: 1.9; }
.cover .who strong { font-size: 15pt; }
.cover .asof { margin-top: 18mm; font-size: 9.5pt; color: #777; }
.toc { page-break-after: always; }
.toc h2 { color: #1d3f73; }
.toc ol { padding-left: 1.2em; } .toc li { margin: 2mm 0; }
.toc a { color: #222; text-decoration: none; }
.toc a::after { content: leader('.') target-counter(attr(href), page); color: #888; }
.part { page-break-before: always; font-size: 20pt; color: #1d3f73; border-bottom: 2px solid #1d3f73; padding-bottom: 3mm; }
.chapter { page-break-before: always; }
.chapter h2.ct { string-set: chapter content(); font-size: 16pt; color: #1d3f73; margin: 0 0 2mm; line-height: 1.4; }
.meta { color: #888; font-size: 9pt; margin-bottom: 5mm; }
.answer { background: #f3f6fb; border-left: 4px solid #1d3f73; padding: 3mm 4mm; margin: 0 0 6mm; }
h2 { font-size: 13pt; color: #1d3f73; margin: 7mm 0 2mm; }
h3 { font-size: 11.5pt; margin: 5mm 0 2mm; }
table { border-collapse: collapse; width: 100%; margin: 4mm 0; font-size: 9.5pt; }
th, td { border: 1px solid #d5dbe5; padding: 1.8mm 2.5mm; text-align: left; vertical-align: top; }
th { background: #f3f6fb; }
a { color: #1d3f73; }
.faq dt { font-weight: 700; margin-top: 3mm; } .faq dd { margin: 1mm 0 0 0; }
.src { font-size: 9pt; color: #666; margin-top: 5mm; }
.back { page-break-before: always; }
.back h2 { margin-top: 0; }
.note { font-size: 9pt; color: #666; margin-top: 10mm; }
"""


def available():
    try:
        import weasyprint  # noqa: F401
        return True
    except Exception:
        return False


def _abs(body, domain):
    return re.sub(r'href="/', f'href="{domain}/', body)


def _esc(s):
    return html.escape(str(s), quote=True)


def _chapter(i, item, domain, kind):
    faq = item.get("faq") or []
    faq_html = ("<h3>자주 묻는 질문</h3><dl class='faq'>"
                + "".join(f"<dt>Q. {_esc(f['q'])}</dt><dd>{_esc(f['a'])}</dd>" for f in faq) + "</dl>") if faq else ""
    date = item.get("updated") or item.get("date")
    title = item.get("h1") if kind == "area" else item["title"]
    return (f'<section class="chapter" id="c{i}"><h2 class="ct">{_esc(title)}</h2>'
            f'<p class="meta">{_esc(item["category"])} · {_esc(date)} · 원문 {domain}{item["path"]}</p>'
            f'<p class="answer"><strong>핵심 요약</strong> {_esc(item["summary"])}</p>'
            + _abs(item["body_html"], domain) + faq_html + "</section>")


def make(out_dir, posts, areas, *, lawyer, office, credentials, domain, address, phone, mobile, today):
    """docs/ebook/*.pdf 생성. 돌려주는 값: {key: {"path": "/ebook/x.pdf", "title": ..., "chapters": n}}"""
    if not available():
        print("ebook: WeasyPrint 없음 → 건너뜀")
        return {}
    from weasyprint import HTML
    out = out_dir / "ebook"
    out.mkdir(parents=True, exist_ok=True)
    made = {}
    manifest = {}
    edition = os.environ.get("EBOOK_EDITION", "").strip()  # 판 번호: GitHub Releases 워크플로가 넘겨줌
    for key, b in BOOKS.items():
        a_items = [a for a in areas if a["parent"] == b["parent"]]
        p_items = sorted([p for p in posts if p["category"] == b["category"]], key=lambda p: p["date"])
        if not a_items and not p_items:
            continue
        chapters, toc, n = [], [], 0
        parts = [("1부 분야별 안내", a_items, "area"), ("2부 법률 칼럼", p_items, "post")]
        for pname, items, kind in parts:
            if not items:
                continue
            chapters.append(f'<h1 class="part">{pname}</h1>')
            toc.append(f"<li><strong>{pname}</strong><ol>")
            for it in items:
                n += 1
                chapters.append(_chapter(n, it, domain, kind))
                t = it.get("h1") if kind == "area" else it["title"]
                toc.append(f'<li><a href="#c{n}">{_esc(t)}</a></li>')
            toc.append("</ol></li>")
        cover = (f'<section class="cover"><div class="band"></div><h1>{_esc(b["title"])}</h1>'
                 f'<div class="sub">{_esc(b["subtitle"])}</div>'
                 f'<div class="who"><strong>{_esc(lawyer)} 변호사</strong> · {_esc(office)}<br>'
                 + "<br>".join(_esc(c) for c in credentials) + "</div>"
                 f'<div class="asof">' + (f'제{_esc(edition)}판 · ' if edition else '') + f'{_esc(today)} 기준 · {n}개 장 · {domain}</div></section>')
        back = (f'<section class="back"><h2>상담 안내</h2><p><strong>{_esc(office)} {_esc(lawyer)} 변호사</strong><br>'
                f'{_esc(address)}<br>대표전화 {_esc(phone)}' + (f' · 휴대폰 {_esc(mobile)}' if mobile else "")
                + f'<br>{domain}/contact/</p>'
                f'<p>이 책은 {domain} 의 칼럼과 안내 페이지를 모아 자동으로 만든 것입니다. 새 글이 올라오면 다음 판에 함께 실립니다.</p>'
                '<p class="note">이 책의 내용은 일반적인 법률 정보이며, 구체적인 사건에 대한 법률 자문이 아닙니다. '
                '법령과 실무는 바뀔 수 있으므로 각 장의 원문 주소에서 최신 내용을 확인하시고, 실제 사건은 사실관계에 따라 '
                '결과가 달라질 수 있습니다.</p></section>')
        doc = (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{_esc(b["title"])} - {_esc(lawyer)} 변호사</title>'
               f'<meta name="author" content="{_esc(lawyer)} 변호사 ({_esc(office)})">'
               f'<meta name="description" content="{_esc(b["subtitle"])}">'
               f'<style>{CSS}</style></head><body>{cover}'
               f'<section class="toc"><h2>차례</h2><ol>{"".join(toc)}</ol></section>'
               + "".join(chapters) + back + "</body></html>")
        HTML(string=doc, base_url=domain).write_pdf(out / b["file"])
        made[key] = {"path": f"/ebook/{b['file']}", "title": b["title"], "chapters": n}
        manifest[key] = {"title": b["title"], "file": b["file"], "chapters": n,
                         "items": [[it.get("h1") or it["title"], str(it.get("updated") or it.get("date")),
                                    hashlib.sha256((it.get("body_html") or "").encode()).hexdigest()[:12]]
                                   for _, items, _k in parts for it in items]}
        print(f"ebook: {b['file']} ({n}개 장)")
    # 판 비교용: 책에 실린 글 목록과 본문 지문. 날짜 표기만 바뀐 빌드는 새 판으로 치지 않음.
    body = json.dumps(manifest, ensure_ascii=False, sort_keys=True)
    manifest_out = {"source_hash": hashlib.sha256(body.encode()).hexdigest()[:16], "books": manifest}
    (out / "manifest.json").write_text(json.dumps(manifest_out, ensure_ascii=False, indent=1), encoding="utf-8")
    return made
