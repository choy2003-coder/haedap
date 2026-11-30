"""계산기·안내 페이지의 핵심 내용을 자바스크립트 없이도 읽히는 HTML로 만듭니다.

검색엔진(특히 네이버)은 자바스크립트 결과를 잘 읽지 못하므로, 같은 데이터를
src/*.html 의 스크립트에서 그대로 꺼내 정적 표·목록으로 출력합니다(데이터는 한 곳에서만 관리).
"""
import html
import json
import re
from pathlib import Path

SRC = Path(__file__).parent / "src"
UNIT = {"d": "일", "w": "주", "m": "개월", "y": "년"}


def e(s):
    return html.escape(str(s), quote=True)


def _js_array(text, name):
    m = re.search(rf"var {name} = (\[.*?\]);", text, re.S)
    return json.loads(m.group(1)) if m else []


def child_support():
    js = (SRC / "calculator.html").read_text(encoding="utf-8")
    return _js_array(js, "BANDS"), _js_array(js, "AGES"), _js_array(js, "T")


def child_support_html():
    bands, ages, t = child_support()
    if not t:
        return ""
    head = "".join(f"<th>{e(a)}</th>" for a in ages)
    rows = "".join(
        f"<tr><th>{e(b)}</th>" + "".join(f"<td>{v:.1f}{'+' if i == len(bands) - 1 else ''}</td>" for v in r) + "</tr>"
        for i, (b, r) in enumerate(zip(bands, t)))
    # 계산 예시: 부모 소득 250+450=700(700~799 구간), 만 7세 자녀 1명
    v = t[6][2]
    share = v * 450 / 700
    return f"""
<section class="topic-block" id="table">
  <h2>2021년 양육비 산정기준표 (자녀 1인 월 표준양육비)</h2>
  <p>단위: 만 원. 행은 부모 두 사람의 월 세전 소득을 합한 금액, 열은 자녀의 만 나이입니다. 1,200만 원 이상 구간은 표의 금액 이상입니다.</p>
  <div class="table-wrap"><table class="std-table"><thead><tr><th>부모 합산 소득</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>
  <p class="calc-note">출처: 서울가정법원 「2021년 양육비 산정기준표」(2021. 12. 22. 공표, 2022. 3. 1. 시행)</p>
</section>
<section class="topic-block">
  <h2>계산 예시</h2>
  <p>양육하는 부모의 월 소득이 250만 원, 양육비를 줄 부모가 450만 원이고 만 7세 자녀가 1명이라면, 합산 소득 700만 원은 「700~799만 원」 구간이고 6~8세 표준양육비는 월 {v:.1f}만 원입니다.
  양육비를 줄 부모의 분담 비율은 450 ÷ 700 = {450 / 700 * 100:.1f}%이므로, 예상 분담액은 월 약 {share:.1f}만 원({round(share * 10000):,}원)입니다.</p>
</section>"""


def deadline_items():
    js = (SRC / "deadline.html").read_text(encoding="utf-8")
    items = []
    for line in js.splitlines():
        if not line.strip().startswith("{ g:"):
            continue
        get = lambda k: (re.search(rf'\b{k}: "([^"]*)"', line) or [None, None])[1]
        n = re.search(r"\bn: (\d+)", line)
        items.append({"g": get("g"), "k": get("k"), "t": get("t"), "n": int(n.group(1)) if n else 0,
                      "u": get("u"), "label": get("label"), "law": get("law"), "note": get("note"), "link": get("link")})
    return items


def deadline_html():
    items = deadline_items()
    rows = "".join(
        f'<tr><td><a href="/tools/deadline-calculator/?type={e(i["k"])}">{e(i["t"])}</a></td><td>{i["n"]}{UNIT.get(i["u"], "")}</td>'
        f'<td>{e(i["label"])}</td><td>{e(i["law"])}</td></tr>' for i in items)
    return f"""
<section class="topic-block" id="list">
  <h2>법률 기한 한눈에 보기</h2>
  <div class="table-wrap"><table class="std-table"><thead><tr><th>기한</th><th>기간</th><th>언제부터</th><th>근거</th></tr></thead><tbody>{rows}</tbody></table></div>
  <p class="calc-note">기간은 기준일 다음 날부터 세고, 마지막 날이 토요일·일요일·공휴일이면 다음 날까지 늘어납니다.</p>
</section>
<section class="topic-block">
  <h2>계산 예시</h2>
  <ul>
    <li>형사 1심 판결을 2026년 12월 18일(금)에 선고받았다면, 7일째인 12월 25일이 성탄절이고 이어서 주말이라 항소 마감일은 <strong>2026년 12월 28일(월)</strong>입니다.</li>
    <li>2026년 3월 10일에 이혼했다면 재산분할 청구 마감일은 <strong>2028년 3월 10일</strong>입니다.</li>
    <li>2026년 11월 30일에 협의이혼 안내를 받고 미성년 자녀가 있다면, 숙려기간 3개월이 지나는 <strong>2027년 2월 28일</strong> 이후에 이혼의사 확인을 받을 수 있습니다.</li>
  </ul>
</section>"""


def guide_links():
    js = (SRC / "guide.html").read_text(encoding="utf-8")
    links = re.findall(r'\w+: \{ t: "([^"]+)", u: "([^"]+)" \}', js)
    return links


def guide_html():
    groups = {"이혼·가사": [], "형사": [], "도구": []}
    for t, u in guide_links():
        g = "이혼·가사" if u.startswith("/divorce") or "child-support" in u else "형사" if u.startswith("/criminal") or "police" in u else "도구"
        groups[g].append((t, u))
    groups["도구"] += [("법률 기한 계산기", "/tools/deadline-calculator/"), ("상담 문의", "/contact/")]
    out = '<section class="topic-block" id="all"><h2>상황별 안내 전체 보기</h2>'
    for g, items in groups.items():
        if items:
            out += f"<h3>{e(g)}</h3><ul>" + "".join(f'<li><a href="{e(u)}">{e(t)}</a></li>' for t, u in items) + "</ul>"
    return out + "</section>"


def webapp_jsonld(name, url, desc, author_id):
    return {
        "@context": "https://schema.org", "@type": "WebApplication",
        "name": name, "url": url, "description": desc,
        "applicationCategory": "UtilitiesApplication", "operatingSystem": "All",
        "inLanguage": "ko-KR", "isAccessibleForFree": True,
        "author": {"@id": author_id},
    }
