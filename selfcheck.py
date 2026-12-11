"""상담 전 자가점검: selfcheck/*.yaml → /check/ (시작 화면) + /check/<slug>/ (질문 → 정리 카드)

- 선택형 질문만 씁니다. 답과 검색어는 보는 사람 화면에서만 처리되고 저장·전송하지 않습니다.
- 정리 카드: 관련 법조문 · 확인할 쟁점 · 준비할 서류(체크) · 지금 할 일(순서) · 하지 말아야 할 일 · 관련 안내 · 상담 연결.
  형량·처분·가능성 같은 결과는 예측하지 않습니다.
- 같은 내용을 자바스크립트 없이도 읽히는 "상황별 확인 포인트"로 함께 싣습니다(검색·AI 수집용).
"""
import html
import json
from pathlib import Path

import yaml

CATS = {"criminal": "형사", "divorce": "이혼·가사"}

# 시작 화면 분야 목록: (분류, 이름, 준비된 slug 또는 None)
GROUPS = [
    ("형사", [("음주운전", "drunk-driving"), ("사기(고소당함·고소하려 함)", None), ("성범죄 조사", None),
             ("보이스피싱 연루", None), ("폭행", None), ("스토킹", None)]),
    ("이혼·가사", [("협의이혼", None), ("이혼소송", None), ("상간(청구·피소)", None),
                 ("양육비(산정·미지급·변경)", None), ("재산분할", None)]),
]

SECTIONS = [("laws", "관련 법조문"), ("issues", "확인할 쟁점"), ("docs", "준비할 서류·자료"),
            ("todo", "지금 할 일"), ("dont", "하지 말아야 할 일")]

HUB_FAQ = [
    ("상담 전 자가점검은 무엇인가요?",
     "분야를 고르고 보기 중에서 답을 고르면, 지금 상황에서 확인할 쟁점과 관련 법조문, 준비할 서류, 지금 할 일과 기한을 한 장으로 정리해 주는 안내입니다."),
    ("비용이 들거나 가입해야 하나요?", "비용이나 회원가입 없이 쓸 수 있습니다. 이름이나 연락처도 묻지 않습니다."),
    ("입력한 내용이 저장되나요?", "고른 답과 검색어는 보고 계신 화면에서만 처리되며 서버에 저장되거나 전송되지 않습니다."),
    ("정리 카드가 사건 결과를 알려 주나요?",
     "아닙니다. 확인할 내용과 준비할 것을 정리할 뿐, 처벌이나 판결 결과를 판단하거나 예측하지 않습니다. 구체적인 판단은 사실관계를 확인한 뒤 상담에서 받으셔야 합니다."),
    ("정리한 내용으로 상담을 받을 수 있나요?",
     "정리 카드를 인쇄하거나 화면을 캡처해 두셨다가 상담 때 보여 주시면 됩니다. 카드 아래의 상담 문의, 카카오톡, 전화로 바로 연락하실 수 있습니다."),
]


def _e(s):
    return html.escape(str(s), quote=True)


def load(root):
    out = []
    for f in sorted((Path(root) / "selfcheck").glob("*.yaml")):
        d = yaml.safe_load(f.read_text(encoding="utf-8"))
        d["path"] = f"/check/{d['slug']}/"
        out.append(d)
    return out


def _link(item, term_by):
    if isinstance(item, str) and item.startswith("term:"):
        t = term_by.get(item[5:])
        if not t:
            raise SystemExit(f"자가점검: 없는 용어 {item}")
        return {"t": f"용어: {t['term']}", "u": t["path"]}
    return {"t": item[0], "u": item[1]}


def _ok(cond, ans):
    return all(ans.get(k) in v for k, v in (cond or {}).items())


def compose(d, ans, term_by, specific_first=False):
    """답(ans)에 맞는 블록을 모아 칸별 목록으로 (화면 엔진과 같은 규칙)."""
    acc = {k: [] for k, _ in SECTIONS}
    acc["links"] = []
    seen = set()
    blocks = d["blocks"]
    if specific_first:
        blocks = [b for b in blocks if b.get("when")] + [b for b in blocks if not b.get("when")]
    for b in blocks:
        if not _ok(b.get("when"), ans):
            continue
        for k, _ in SECTIONS:
            for x in b.get(k, []):
                if x not in seen:
                    seen.add(x)
                    acc[k].append(x)
        for x in b.get("links", []):
            l = _link(x, term_by)
            if l["u"] not in seen:
                seen.add(l["u"])
                acc["links"].append(l)
    return acc


def _payload(d, term_by):
    blocks = []
    for b in d["blocks"]:
        nb = {k: b.get(k, []) for k, _ in SECTIONS}
        nb["when"] = b.get("when", {})
        nb["links"] = [_link(x, term_by) for x in b.get("links", [])]
        blocks.append(nb)
    return {"questions": d["questions"], "blocks": blocks}


def _contact(cfg, lead):
    tel = cfg.get("mobile") or cfg.get("phone")
    return (f'<div class="sc-contact"><p>{lead}</p>'
            f'<p class="sc-contact-btns"><a class="btn-calc" href="/contact/">상담 문의</a>'
            f'<a class="btn-line sc-kakao" href="{_e(cfg["kakao_url"])}" target="_blank" rel="noopener">카카오톡 상담</a>'
            f'<a class="btn-line" href="tel:{_e(tel)}">전화 {_e(tel)}</a></p></div>')


def page_dicts(items, brand):
    pages = {"selfcheck": {
        "path": "/check/",
        "title": f"상담 전 자가점검 | 선택형 질문으로 쟁점·법조문·준비서류·할 일 정리 | {brand}",
        "description": "분야를 고르고 보기만 고르면 지금 상황에서 확인할 쟁점, 관련 법조문, 준비할 서류, 지금 할 일과 기한을 한 장으로 정리해 드립니다. 가입 없음, 입력 내용 저장 없음.",
        "h1": "상담 전에<br>내 상황부터 정리해 보세요",
        "lead": "보기만 고르면 확인할 쟁점, 관련 법조문, 준비할 서류, 지금 할 일을 한 장으로 정리해 드립니다.",
        "body": "selfcheck",
        "faq": HUB_FAQ,
    }}
    for d in items:
        pages[f"selfcheck:{d['slug']}"] = {
            "path": d["path"],
            "title": f"{d['title']} | 확인할 쟁점·법조문·준비서류·기한 정리 | {brand}",
            "description": d["summary"],
            "h1": d["title"],
            "lead": d["summary"],
            "body": "selfcheck-field",
            "selfcheck": d,
            "crumbs": [("상담 전 자가점검", "/check/")],
        }
    return pages


def _mini_card(d, ex, term_by):
    acc = compose(d, ex["answers"], term_by, specific_first=True)
    laws = "".join(f"<li>{_e(x)}</li>" for x in acc["laws"][:3])
    docs = "".join(f"<li>{_e(x.split('(')[0])}</li>" for x in acc["docs"][:3])
    todo = "".join(f"<li>{_e(x.split('.')[0])}</li>" for x in acc["todo"][:3])
    q = "&".join(f"{k}={v}" for k, v in ex["answers"].items() if k == d["questions"][0]["id"])
    return (f'<article class="sc-ex"><p class="sc-ex-tag">{_e(d["name"])}</p><h3>“{_e(ex["title"])}”</h3>'
            f'<h4>관련 법조문</h4><ul class="sc-ex-laws">{laws}</ul>'
            f'<h4>준비할 자료</h4><ul class="sc-ex-docs">{docs}</ul>'
            f'<h4>지금 할 일</h4><ol>{todo}</ol>'
            f'<a class="btn-line" href="{d["path"]}?{q}">이 상황으로 정리해 보기 →</a></article>')


def hub_hero(index, cfg, items):
    first = items[0]["path"] if items else "/check/"
    tags = "".join(f"<li>{t}</li>" for t in ("보기만 고르는 선택형 질문", "가입·이름·연락처 없음", "입력 내용 저장 안 함"))
    return (f'<p class="sc-hero-cta"><a class="btn sc-start" href="#sc-fields">자가점검 시작하기</a></p>'
            f'<ul class="sc-tags">{tags}</ul>' + hub_search(index, cfg))


def hub_body(items, term_by, cfg):
    examples = "".join(_mini_card(d, ex, term_by) for d in items for ex in d.get("examples", []))
    quick = "".join(
        f'<a class="sc-chip" href="{d["path"]}?{d["questions"][0]["id"]}={o["v"]}">{_e(o["label"])}</a>'
        for d in items for o in d["questions"][0]["options"])
    ready = {d["slug"]: d for d in items}
    groups = ""
    for gname, fields in GROUPS:
        cells, soon = "", ""
        for name, slug in fields:
            if slug and slug in ready:
                d = ready[slug]
                cells += (f'<a class="sc-field" href="{d["path"]}"><strong>{_e(name)}</strong>'
                          f'<span>{_e(d["summary"])}</span><em>시작하기 →</em></a>')
            else:
                soon += f'<span class="sc-soon-item">{_e(name)}</span>'
        groups += (f'<h3 class="sc-group">{gname}</h3>' + (f'<div class="sc-fields">{cells}</div>' if cells else "")
                   + (f'<p class="sc-soon-row"><span class="sc-soon-label">준비 중</span>{soon}</p>' if soon else ""))
    why = "".join(
        f'<div class="sc-why-item"><span class="sc-why-icon">{i}</span><strong>{t}</strong><p>{b}</p></div>' for i, t, b in [
            ("⏱", "상담 시간이 짧아집니다", "무슨 일이 언제 있었는지, 어떤 서류를 받았는지 정리돼 있으면 첫 상담에서 핵심부터 이야기할 수 있습니다."),
            ("📅", "기한을 놓치지 않습니다", "정식재판 청구 7일, 면허 이의신청 60일처럼 짧은 기한은 지나면 되돌리기 어렵습니다. 미리 알면 준비할 시간이 생깁니다."),
            ("📋", "빠진 자료를 미리 챙깁니다", "통지서, 영수증, 블랙박스처럼 시간이 지나면 구하기 어려운 자료를 지금 확보할 수 있습니다."),
        ])
    return (
        f'<section class="sc-sec-block"><h2>이런 정리 카드를 받아요</h2><p class="sc-sub">아래는 예시입니다. 실제 카드는 고른 답에 맞춰 만들어집니다.</p>'
        f'<div class="sc-exs">{examples}</div></section>'
        f'<section class="sc-sec-block"><h2>많이 찾는 상황</h2><div class="sc-chips">{quick}</div></section>'
        f'<section class="sc-sec-block"><h2>상담 전에 정리하면 좋은 이유</h2><div class="sc-why">{why}</div></section>'
        f'<section class="sc-sec-block" id="sc-fields"><h2>분야 고르기</h2>{groups}</section>'
        + _contact(cfg, "<strong>정리하기 어렵거나 급한 일이라면</strong> 바로 물어보셔도 됩니다.")
        + '<p class="calc-note">자가점검은 상담 전에 상황을 정리하도록 돕는 안내입니다. 사건의 결과를 판단하거나 예측하지 않으며, '
        '고른 답과 검색어는 저장되거나 전송되지 않습니다.</p>')


def field_body(d, term_by, cfg):
    data = json.dumps(_payload(d, term_by), ensure_ascii=False).replace("</", "<\\/")
    contact = _contact(cfg, "<strong>정리한 내용으로 상담해 보세요.</strong> 이 카드를 인쇄하거나 캡처해 두시면 상담이 빨라집니다.")
    qlist = "".join(f'<li>{_e(q["q"])}<span>{" / ".join(_e(o["label"]) for o in q["options"])}</span></li>' for q in d["questions"])
    labels = {q["id"]: {o["v"]: o["label"] for o in q["options"]} for q in d["questions"]}
    static = []
    for b in d["blocks"]:
        when = b.get("when", {})
        head = "모든 경우" if not when else " · ".join(", ".join(labels[k][v] for v in vs) for k, vs in when.items())
        parts = "".join(
            f'<h4>{label}</h4><ul>{"".join(f"<li>{_e(x)}</li>" for x in b[key])}</ul>'
            for key, label in SECTIONS if b.get(key))
        if parts:
            static.append(f'<details class="sc-static-item"><summary>{_e(head)}</summary>{parts}</details>')
    return (
        f'<section class="calc sc" id="sc" data-field="{_e(d["slug"])}">'
        '<div class="sc-progress"><span id="sc-step"></span><div class="sc-bar"><i id="sc-bar"></i></div></div>'
        '<div id="sc-qbox"><h2 id="sc-q"></h2><div id="sc-opts" class="guide-opts"></div></div>'
        '<div id="sc-result" hidden></div>'
        '<p class="sc-nav"><button type="button" class="btn-line" id="sc-back" hidden>← 이전 질문</button> '
        '<button type="button" class="btn-line" id="sc-reset" hidden>처음부터 다시</button> '
        '<button type="button" class="btn-line" id="sc-print" hidden onclick="window.print()">인쇄·PDF 저장</button></p>'
        '<p class="calc-note">이 점검은 확인할 내용을 정리해 드리는 안내이며 사건의 결과를 판단하거나 예측하지 않습니다. '
        '고른 답은 저장되거나 전송되지 않습니다.</p>'
        f'<script type="application/json" id="sc-data">{data}</script>'
        f'<template id="sc-contact">{contact}</template>'
        f'<script>{ENGINE_JS}</script></section>'
        f'<section class="topic-block sc-static"><h2>{_e(d["name"])} 자가점검에서 묻는 질문</h2><ol class="sc-qlist">{qlist}</ol>'
        f'<h2>상황별 확인 포인트</h2>{"".join(static)}</section>'
        '<p class="more"><a href="/check/">다른 분야 자가점검 →</a> · <a href="/checklists/">준비서류 체크리스트 →</a> · <a href="/terms/">법률 용어 사전 →</a></p>')


ENGINE_JS = r"""
(function () {
  var D = JSON.parse(document.getElementById("sc-data").textContent);
  var SEC = [["laws", "관련 법조문"], ["issues", "확인할 쟁점"], ["docs", "준비할 서류·자료"], ["todo", "지금 할 일"], ["dont", "하지 말아야 할 일"]];
  var ans = {}, hist = [];
  var $ = function (id) { return document.getElementById(id); };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]; }); }
  function ok(cond) {
    if (!cond) return true;
    for (var k in cond) { if (cond[k].indexOf(ans[k]) < 0) return false; }
    return true;
  }
  function active() { return D.questions.filter(function (q) { return ok(q["if"]); }); }
  function next() {
    var qs = active();
    for (var i = 0; i < qs.length; i++) { if (!(qs[i].id in ans)) return qs[i]; }
    return null;
  }
  function render() {
    var q = next(), qs = active(), done = qs.filter(function (x) { return x.id in ans; }).length;
    $("sc-back").hidden = hist.length === 0;
    $("sc-reset").hidden = hist.length === 0;
    $("sc-bar").style.width = Math.round(100 * done / qs.length) + "%";
    if (!q) { return result(); }
    $("sc-step").textContent = "질문 " + (done + 1) + " / " + qs.length;
    $("sc-q").textContent = q.q;
    $("sc-qbox").hidden = false; $("sc-result").hidden = true; $("sc-print").hidden = true;
    $("sc-opts").innerHTML = q.options.map(function (o) {
      return '<button type="button" class="guide-opt" data-v="' + esc(o.v) + '">' + esc(o.label) + "</button>";
    }).join("");
    Array.prototype.forEach.call($("sc-opts").children, function (b) {
      b.onclick = function () { ans[q.id] = b.dataset.v; hist.push(q.id); render(); $("sc").scrollIntoView({behavior: "smooth", block: "start"}); };
    });
  }
  function list(key, items) {
    if (key === "docs") {
      return '<ul class="sc-check">' + items.map(function (x, i) {
        return '<li><label><input type="checkbox"> <span>' + esc(x) + "</span></label></li>";
      }).join("") + "</ul>";
    }
    var tag = key === "todo" ? "ol" : "ul";
    return "<" + tag + ">" + items.map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</" + tag + ">";
  }
  function result() {
    var acc = {laws: [], issues: [], docs: [], todo: [], dont: [], links: []}, seen = {};
    D.blocks.forEach(function (b) {
      if (!ok(b.when)) return;
      SEC.forEach(function (s) { (b[s[0]] || []).forEach(function (x) { if (!seen[x]) { seen[x] = 1; acc[s[0]].push(x); } }); });
      (b.links || []).forEach(function (l) { if (!seen[l.u]) { seen[l.u] = 1; acc.links.push(l); } });
    });
    var chosen = active().map(function (q) {
      var o = q.options.filter(function (x) { return x.v === ans[q.id]; })[0];
      return "<li><span>" + esc(q.q) + "</span><strong>" + esc(o ? o.label : "") + "</strong></li>";
    }).join("");
    var html = '<div class="sc-card"><p class="sc-card-label">나의 상황 정리</p><ul class="sc-chosen">' + chosen + "</ul>";
    SEC.forEach(function (s) {
      if (!acc[s[0]].length) return;
      html += '<div class="sc-sec sc-' + s[0] + '"><h3>' + s[1] + (s[0] === "docs" ? ' <small>가지고 있는 것에 체크해 보세요</small>' : "") + "</h3>" + list(s[0], acc[s[0]]) + "</div>";
    });
    if (acc.links.length) {
      html += '<div class="sc-sec sc-links"><h3>관련 안내·용어·계산기</h3><div class="term-chips">' +
        acc.links.map(function (l) { return '<a class="term-chip" href="' + esc(l.u) + '">' + esc(l.t) + "</a>"; }).join("") + "</div></div>";
    }
    html += "</div>" + $("sc-contact").innerHTML;
    $("sc-step").textContent = "정리 완료";
    $("sc-bar").style.width = "100%";
    $("sc-qbox").hidden = true; $("sc-print").hidden = false;
    $("sc-result").innerHTML = html; $("sc-result").hidden = false;
  }
  try {
    var qp = new URLSearchParams(location.search);
    D.questions.forEach(function (q) {
      var v = qp.get(q.id);
      if (v && q.options.some(function (o) { return o.v === v; }) && ok(q["if"])) { ans[q.id] = v; hist.push(q.id); }
    });
  } catch (e) {}
  $("sc-back").onclick = function () { var id = hist.pop(); delete ans[id]; render(); };
  $("sc-reset").onclick = function () { ans = {}; hist = []; render(); };
  render();
})();
"""


def hub_search(index, cfg):
    idx = json.dumps(index, ensure_ascii=False).replace("</", "<\\/")
    tel = cfg.get("mobile") or cfg.get("phone")
    return (
        '<section class="sc-search"><label for="sc-sq">또는 어떤 일인지 직접 적어 보세요</label>'
        '<div class="sc-search-row"><input id="sc-sq" type="search" autocomplete="off" '
        'placeholder="예: 술 마시고 측정 거부했어요"></div>'
        '<p class="sc-search-tip">입력한 내용은 저장되지 않고, 이 화면에서 바로 찾기만 합니다.</p>'
        '<div id="sc-sres" hidden></div>'
        f'<template id="sc-ask"><div class="sc-ask"><p><strong>찾는 내용이 없거나 직접 물어보고 싶다면</strong></p>'
        f'<p class="sc-ask-btns"><a class="btn-line" href="/contact/">상담 문의</a>'
        f'<a class="btn-line" href="{_e(cfg["kakao_url"])}" target="_blank" rel="noopener">카카오톡</a>'
        f'<a class="btn-line" href="tel:{_e(tel)}">전화 {_e(tel)}</a></p></div></template>'
        f'<script type="application/json" id="sc-index">{idx}</script><script>{SEARCH_JS}</script></section>')


def index_entries(items, pages, posts, areas, terms):
    """검색창용 색인. 종류: 자가점검·안내·칼럼·용어·도구"""
    out = []
    for d in items:
        out.append({"k": "자가점검", "t": d["title"], "d": d["summary"], "u": d["path"], "w": d.get("keywords", "")})
        for q in d["questions"][:1]:
            for o in q["options"]:
                out.append({"k": "자가점검", "t": f'{d["name"]}: {o["label"]}', "d": f'{d["name"]} 자가점검을 이 상황으로 시작합니다.',
                            "u": f'{d["path"]}?{q["id"]}={o["v"]}', "w": d.get("keywords", "")})
    tools = {"/tools/child-support-calculator/", "/tools/deadline-calculator/", "/checklists/", "/guide/", "/widgets/"}
    for k, p in pages.items():
        if k.startswith(("term:", "selfcheck")) or p["path"] in ("/", "/check/"):
            continue
        out.append({"k": "도구" if p["path"] in tools else "안내", "t": p["h1"].replace("<br>", " "), "d": p["description"], "u": p["path"]})
    for a in areas:
        out.append({"k": "안내", "t": a.get("h1") or a["title"], "d": a.get("description", ""), "u": a["path"]})
    for p in posts:
        out.append({"k": "칼럼", "t": p["title"], "d": p.get("description", ""), "u": p["path"]})
    for t in terms:
        out.append({"k": "용어", "t": f'{t["term"]}', "d": t["short"], "u": t["path"], "w": " ".join(t.get("aka", []))})
    return out


SEARCH_JS = r"""
(function () {
  var IDX = JSON.parse(document.getElementById("sc-index").textContent);
  // 일상 표현 → 사이트에서 쓰는 말
  var SYN = [
    [["술", "음주", "만취", "취해", "대리"], "음주운전"], [["측정", "불어", "불지", "음주측정"], "측정거부"],
    [["외도", "바람", "불륜", "상간"], "상간"], [["애 ", "아이", "자녀", "애들"], "양육"],
    [["양육비", "애 키우는 돈", "생활비"], "양육비"], [["집", "아파트", "재산", "퇴직금", "연금"], "재산분할"],
    [["빌려", "안 갚", "떼였", "투자", "속았"], "사기"], [["경찰", "출석", "조사", "소환", "연락"], "출석요구"],
    [["벌금", "약식"], "약식명령"], [["재판", "공소장", "법원"], "형사재판"], [["때렸", "맞았", "폭행", "상해"], "폭행"],
    [["성추행", "추행", "성범죄", "몰카", "촬영"], "성범죄"], [["이혼", "헤어"], "이혼"], [["합의", "공탁"], "합의"],
    [["기한", "마감", "며칠", "언제까지"], "기한"], [["면허", "취소", "정지"], "면허"], [["스토킹", "따라다", "접근금지"], "스토킹"]
  ];
  var q = document.getElementById("sc-sq"), box = document.getElementById("sc-sres"), ask = document.getElementById("sc-ask").innerHTML;
  function grams(s) { s = s.replace(/\s+/g, ""); var g = {}; for (var i = 0; i < s.length - 1; i++) g[s.substr(i, 2)] = 1; return Object.keys(g); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]; }); }
  function search(v) {
    var extra = [];
    SYN.forEach(function (p) { if (p[0].some(function (w) { return v.indexOf(w.trim()) >= 0; })) extra.push(p[1]); });
    var gs = grams(v), n = 0;
    return IDX.map(function (it) {
      var title = it.t, hay = it.t + " " + (it.d || "") + " " + (it.w || ""), sc = 0;
      gs.forEach(function (g) { if (title.indexOf(g) >= 0) sc += 2; else if (hay.indexOf(g) >= 0) sc += 1; });
      extra.forEach(function (w) { if (title.indexOf(w) >= 0) sc += 5; else if (hay.indexOf(w) >= 0) sc += 2; });
      if (it.k === "자가점검") sc *= 1.3;
      return [sc, it];
    }).filter(function (x) { return x[0] >= 3; }).sort(function (a, b) { return b[0] - a[0]; }).filter(function (x) { if (x[1].k !== "자가점검") return true; n = (n || 0) + 1; return n <= 2; }).slice(0, 8).map(function (x) { return x[1]; });
  }
  var timer;
  q.addEventListener("input", function () {
    clearTimeout(timer);
    timer = setTimeout(function () {
      var v = q.value.trim();
      if (v.length < 2) { box.hidden = true; return; }
      var r = search(v);
      box.innerHTML = (r.length ? '<ul class="sc-sres-list">' + r.map(function (it) {
        return '<li><a href="' + esc(it.u) + '"><span class="sc-kind">' + esc(it.k) + "</span><strong>" + esc(it.t) +
          "</strong><span>" + esc(it.d || "") + "</span></a></li>";
      }).join("") + "</ul>" : '<p class="sc-none">딱 맞는 안내를 찾지 못했습니다. 다른 말로 적어 보시거나 아래 분야에서 골라 보세요.</p>') + ask;
      box.hidden = false;
    }, 150);
  });
})();
"""
