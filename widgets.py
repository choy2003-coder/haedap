"""계산기 퍼가기(위젯): 다른 블로그·홈페이지에 계산기를 붙일 수 있게 합니다.

- /embed/<이름>/  : 메뉴 없이 계산기만 있는 작은 페이지(iframe 안에 들어감, 검색 색인 제외)
- /embed.js       : 붙인 쪽에서 iframe 높이를 내용에 맞게 자동 조절
- /widgets/       : 붙여넣기 코드와 미리보기 안내 페이지

붙여넣기 코드에는 iframe 밖에 일반 링크 한 줄이 함께 들어갑니다.
(iframe 안의 링크는 붙인 사이트의 링크로 치지 않기 때문에, 출처 링크는 바깥에 둡니다.)
"""
import html

WIDGETS = {
    "child-support": {
        "src": "calculator.html", "name": "양육비 계산기",
        "tool": "/tools/child-support-calculator/", "height": 640,
        "desc": "부모 소득과 자녀 나이로 서울가정법원 2021년 양육비 산정기준표의 예상 양육비와 분담액을 계산합니다.",
        "link_text": "양육비 계산기 (최염 변호사)",
    },
    "deadline": {
        "src": "deadline.html", "name": "법률 기한 계산기",
        "tool": "/tools/deadline-calculator/", "height": 720,
        "desc": "항소·정식재판 청구·재산분할·상간소송 등 법률 기한의 마감일을 계산합니다.",
        "link_text": "법률 기한 계산기 (최염 변호사)",
    },
}

EMBED_JS = """/* 최염 변호사 계산기 위젯: iframe 높이 자동 조절 */
(function () {
  if (window.__haedapWidget) return; window.__haedapWidget = true;
  window.addEventListener("message", function (e) {
    if (e.origin !== "https://www.haedaplaw.com" || !e.data || !e.data.haedapWidget) return;
    var frames = document.querySelectorAll("iframe[data-haedap-widget]");
    for (var i = 0; i < frames.length; i++) {
      if (frames[i].contentWindow === e.source) frames[i].style.height = (e.data.h + 4) + "px";
    }
  });
})();
"""

_RESIZE = """<script>
(function () {
  function send() { parent.postMessage({ haedapWidget: true, h: document.documentElement.scrollHeight }, "*"); }
  window.addEventListener("load", send);
  if (window.ResizeObserver) new ResizeObserver(send).observe(document.body);
  document.addEventListener("click", function () { setTimeout(send, 50); });
})();
</script>"""


def _e(s):
    return html.escape(str(s), quote=True)


def code(key, domain):
    """붙여넣기 코드 (iframe + 바깥 출처 링크 + 높이 조절 스크립트)"""
    w = WIDGETS[key]
    return (f'<iframe src="{domain}/embed/{key}/" title="{w["name"]} - 최염 변호사" width="100%" height="{w["height"]}" '
            f'style="border:1px solid #e3e6ea;border-radius:12px;max-width:680px" loading="lazy" data-haedap-widget></iframe>\n'
            f'<p style="font-size:13px;margin:6px 0 0">출처: <a href="{domain}{w["tool"]}">{w["link_text"]}</a></p>\n'
            f'<script src="{domain}/embed.js" async></script>')


def embed_page(key, src_html, domain, lawyer, office):
    w = WIDGETS[key]
    tool_url = domain + w["tool"]
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_e(w["name"])} - {_e(lawyer)} 변호사</title>
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="{tool_url}">
<base href="{domain}/" target="_blank">
<link rel="stylesheet" href="{domain}/style.css">
<style>
body {{ margin: 0; background: #fff; }}
.embed {{ padding: 4px; }}
.embed .calc {{ margin: 0; }}
.embed-foot {{ display: flex; justify-content: space-between; gap: 8px; flex-wrap: wrap; font-size: 12.5px; color: #667; padding: 10px 6px 6px; }}
.embed-foot a {{ color: inherit; }}
</style>
</head>
<body>
<div class="embed">
{src_html}
<div class="embed-foot"><span>제공·광고책임: <a href="{domain}/lawyer/">{_e(lawyer)} 변호사</a> ({_e(office)}) · 대한변협 등록 이혼·형사법 전문변호사</span>
<a href="{tool_url}">전체 화면으로 보기 →</a></div>
</div>
{_RESIZE}
</body>
</html>
"""


def page_body(domain):
    """/widgets/ 본문"""
    out = ['<section class="topic-block"><h2>이렇게 쓰세요</h2>'
           '<ol><li>아래에서 원하는 계산기의 코드를 <strong>복사</strong>합니다.</li>'
           '<li>블로그나 홈페이지 글쓰기 화면을 <strong>HTML 모드</strong>로 바꾸고 붙여넣습니다.</li>'
           '<li>저장하면 계산기가 그 자리에 나타납니다. 사용료는 없고, 내용은 법원 기준이 바뀌면 자동으로 갱신됩니다.</li></ol>'
           '<p>티스토리, 워드프레스, 윅스·아임웹 같은 홈페이지 빌더처럼 HTML을 넣을 수 있는 곳이면 됩니다. '
           '네이버 블로그·카페는 외부 계산기를 넣을 수 없어서, 아래의 <a href="#link">링크로 소개하기</a>를 쓰시면 됩니다.</p></section>']
    for key, w in WIDGETS.items():
        c = code(key, domain)
        out.append(
            f'<section class="topic-block widget-block" id="{key}"><h2>{_e(w["name"])}</h2><p>{_e(w["desc"])}</p>'
            f'<label for="code-{key}"><strong>붙여넣기 코드</strong></label>'
            f'<textarea id="code-{key}" class="widget-code" rows="5" readonly onclick="this.select()">{_e(c)}</textarea>'
            f'<p><button type="button" class="btn-calc" data-copy="code-{key}">코드 복사</button></p>'
            f'<details><summary>미리보기</summary>{c}</details></section>')
    links = "".join(f'<li><a href="{domain}{w["tool"]}">{_e(w["link_text"])}</a> — {domain}{w["tool"]}</li>' for w in WIDGETS.values())
    out.append(f'<section class="topic-block" id="link"><h2>링크로 소개하기 (네이버 블로그·카페)</h2>'
               f'<p>글에 아래 주소를 붙여넣으면 미리보기 카드로 나타납니다.</p><ul>{links}</ul></section>')
    out.append('<section class="topic-block"><h2>알아두실 점</h2><ul>'
               '<li>계산 결과는 참고용이며, 실제 양육비나 기한 판단은 사건마다 다를 수 있습니다.</li>'
               '<li>입력한 값은 보는 사람의 화면에서만 계산되고 어디에도 저장되지 않습니다.</li>'
               '<li>위젯 아래의 출처 링크는 지우지 말고 그대로 두어 주세요.</li></ul></section>')
    out.append("""<script>
document.querySelectorAll("[data-copy]").forEach(function (b) {
  b.addEventListener("click", function () {
    var t = document.getElementById(b.dataset.copy); t.select();
    (navigator.clipboard ? navigator.clipboard.writeText(t.value) : Promise.reject()).catch(function () { document.execCommand("copy"); });
    b.textContent = "복사했습니다"; setTimeout(function () { b.textContent = "코드 복사"; }, 2000);
  });
});
</script>""")
    return "".join(out)


def write(out_dir, src_dir, domain, lawyer, office):
    for key, w in WIDGETS.items():
        d = out_dir / "embed" / key
        d.mkdir(parents=True, exist_ok=True)
        src_html = (src_dir / w["src"]).read_text(encoding="utf-8")
        (d / "index.html").write_text(embed_page(key, src_html, domain, lawyer, office), encoding="utf-8")
    (out_dir / "embed.js").write_text(EMBED_JS, encoding="utf-8")
