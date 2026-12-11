"""상담 전 자가점검: selfcheck/*.yaml → /check/ (분야 선택) + /check/<slug>/ (질문 → 결과 카드)

- 선택형 질문만 씁니다. 입력값은 보는 사람 화면에서만 처리되고 저장·전송하지 않습니다.
- 결과 카드는 확인할 쟁점·준비할 자료·지금 할 일·하지 말아야 할 일·관련 안내만 보여 주고,
  형량·처분·가능성 같은 결과는 예측하지 않습니다.
- 같은 내용을 자바스크립트 없이도 읽히는 "상황별 확인 포인트"로 페이지에 함께 싣습니다(검색·AI 수집용).
"""
import html
import json
from pathlib import Path

import yaml

CATS = {"criminal": "형사", "divorce": "이혼·가사"}

# 앞으로 만들 분야(시작 화면에 '준비 중'으로 표시)
PLANNED = [
    ("criminal", "사기(고소당함·고소하려 함)"), ("criminal", "성범죄 조사"), ("criminal", "보이스피싱 연루"),
    ("criminal", "폭행"), ("criminal", "스토킹"),
    ("divorce", "협의이혼"), ("divorce", "이혼소송"), ("divorce", "상간(청구·피소)"),
    ("divorce", "양육비(산정·미지급·변경)"), ("divorce", "재산분할"),
]

SECTIONS = [("issues", "확인할 쟁점"), ("docs", "준비할 서류·자료"), ("todo", "지금 할 일"),
            ("dont", "하지 말아야 할 일")]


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


def _payload(d, term_by):
    blocks = []
    for b in d["blocks"]:
        nb = {k: b.get(k, []) for k, _ in SECTIONS}
        nb["when"] = b.get("when", {})
        nb["links"] = [_link(x, term_by) for x in b.get("links", [])]
        blocks.append(nb)
    return {"questions": d["questions"], "blocks": blocks}


def page_dicts(items, brand):
    pages = {"selfcheck": {
        "path": "/check/",
        "title": f"상담 전 자가점검 | 음주운전·이혼 상황별 확인할 쟁점과 준비서류 | {brand}",
        "description": "분야를 고르고 몇 가지 질문에 답하면 지금 상황에서 확인할 쟁점, 준비할 서류, 지금 할 일과 기한을 정리해 드립니다. 입력한 내용은 저장되지 않습니다.",
        "h1": "상담 전 자가점검",
        "lead": "상담 전에 내 상황을 정리해 보세요. 질문에 답하면 확인할 쟁점과 준비할 자료, 지금 할 일을 한 장으로 정리해 드립니다.",
        "body": "selfcheck",
    }}
    for d in items:
        pages[f"selfcheck:{d['slug']}"] = {
            "path": d["path"],
            "title": f"{d['title']} | 확인할 쟁점·준비서류·기한 정리 | {brand}",
            "description": d["summary"],
            "h1": d["title"],
            "lead": d["summary"],
            "body": "selfcheck-field",
            "selfcheck": d,
            "crumbs": [("상담 전 자가점검", "/check/")],
        }
    return pages


def hub_body(items):
    cards = "".join(
        f'<a class="sc-field" href="{d["path"]}"><span class="sc-cat">{CATS[d["cat"]]}</span>'
        f'<strong>{_e(d["name"])}</strong><span>{_e(d["summary"])}</span><em>시작하기 →</em></a>' for d in items)
    soon = "".join(f'<span class="sc-soon-item"><span class="sc-cat">{CATS[c]}</span>{_e(n)}</span>' for c, n in PLANNED)
    return (
        '<section class="sc-how"><ol>'
        '<li><strong>분야 고르기</strong><span>지금 겪고 있는 일과 가장 가까운 분야를 고릅니다.</span></li>'
        '<li><strong>질문 4~5개</strong><span>보기 중에서 고르기만 하면 됩니다. 이름·연락처는 묻지 않습니다.</span></li>'
        '<li><strong>정리 카드</strong><span>확인할 쟁점, 준비할 자료, 지금 할 일과 기한을 한 장으로 받아 봅니다.</span></li>'
        '</ol></section>'
        f'<section><h2>분야 고르기</h2><div class="sc-fields">{cards}</div></section>'
        f'<section class="sc-soon"><h2>준비 중인 분야</h2><div>{soon}</div></section>'
        '<p class="calc-note">자가점검은 상담 전에 상황을 정리하도록 돕는 안내입니다. 사건의 결과를 판단하거나 예측하지 않으며, '
        '선택한 내용은 저장되거나 전송되지 않습니다. 구체적인 판단은 사실관계를 확인한 뒤 상담에서 받으세요.</p>')


def field_body(d, term_by, cfg):
    data = json.dumps(_payload(d, term_by), ensure_ascii=False).replace("</", "<\\/")
    tel = cfg.get("mobile") or cfg.get("phone")
    contact = (f'<div class="sc-contact"><p><strong>정리한 내용을 들고 상담해 보세요.</strong> '
               f'이 화면을 캡처하거나 인쇄해서 보여 주시면 상담이 빨라집니다.</p>'
               f'<p class="sc-contact-btns"><a class="btn-calc" href="{_e(cfg["kakao_url"])}" target="_blank" rel="noopener">카카오톡 상담</a>'
               f'<a class="btn-line" href="tel:{_e(tel)}">전화 {_e(tel)}</a>'
               f'<button type="button" class="btn-line" onclick="window.print()">인쇄·PDF 저장</button></p></div>')
    # 자바스크립트 없이도 읽히는 정리(검색·AI 수집용)
    qlist = "".join(f'<li>{_e(q["q"])}<span>{" / ".join(_e(o["label"]) for o in q["options"])}</span></li>' for q in d["questions"])
    labels = {q["id"]: {o["v"]: o["label"] for o in q["options"]} for q in d["questions"]}
    qnames = {q["id"]: q["q"] for q in d["questions"]}
    static = []
    for b in d["blocks"]:
        when = b.get("when", {})
        head = ("모든 경우" if not when else " · ".join(
            f'{", ".join(labels[k][v] for v in vs)}' for k, vs in when.items()))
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
        '<button type="button" class="btn-line" id="sc-reset" hidden>처음부터 다시</button></p>'
        '<p class="calc-note">이 점검은 확인할 내용을 정리해 드리는 안내이며 사건의 결과를 판단하거나 예측하지 않습니다. '
        '선택한 내용은 저장되거나 전송되지 않습니다.</p>'
        f'<script type="application/json" id="sc-data">{data}</script>'
        f'<template id="sc-contact">{contact}</template>'
        f'<script>{ENGINE_JS}</script></section>'
        f'<section class="topic-block sc-static"><h2>{_e(d["name"])} 자가점검에서 묻는 질문</h2><ol class="sc-qlist">{qlist}</ol>'
        f'<h2>상황별 확인 포인트</h2>{"".join(static)}</section>'
        '<p class="more"><a href="/check/">다른 분야 자가점검 →</a> · <a href="/checklists/">준비서류 체크리스트 →</a> · <a href="/terms/">법률 용어 사전 →</a></p>')


ENGINE_JS = r"""
(function () {
  var D = JSON.parse(document.getElementById("sc-data").textContent);
  var SEC = [["issues", "확인할 쟁점"], ["docs", "준비할 서류·자료"], ["todo", "지금 할 일"], ["dont", "하지 말아야 할 일"]];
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
    $("sc-qbox").hidden = false; $("sc-result").hidden = true;
    $("sc-opts").innerHTML = q.options.map(function (o) {
      return '<button type="button" class="guide-opt" data-v="' + esc(o.v) + '">' + esc(o.label) + "</button>";
    }).join("");
    Array.prototype.forEach.call($("sc-opts").children, function (b) {
      b.onclick = function () { ans[q.id] = b.dataset.v; hist.push(q.id); render(); $("sc").scrollIntoView({behavior: "smooth", block: "start"}); };
    });
  }
  function result() {
    var acc = {issues: [], docs: [], todo: [], dont: [], links: []}, seen = {};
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
      html += '<div class="sc-sec sc-' + s[0] + '"><h3>' + s[1] + "</h3><ul>" +
        acc[s[0]].map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul></div>";
    });
    if (acc.links.length) {
      html += '<div class="sc-sec sc-links"><h3>관련 안내·용어·계산기</h3><div class="term-chips">' +
        acc.links.map(function (l) { return '<a class="term-chip" href="' + esc(l.u) + '">' + esc(l.t) + "</a>"; }).join("") + "</div></div>";
    }
    html += "</div>" + $("sc-contact").innerHTML;
    $("sc-step").textContent = "정리 완료";
    $("sc-bar").style.width = "100%";
    $("sc-qbox").hidden = true;
    $("sc-result").innerHTML = html; $("sc-result").hidden = false;
  }
  $("sc-back").onclick = function () { var id = hist.pop(); delete ans[id];
    // 앞 답이 바뀌면 조건부 질문 답도 정리
    active(); render(); };
  $("sc-reset").onclick = function () { ans = {}; hist = []; render(); };
  render();
})();
"""
