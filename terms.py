"""법률 용어 사전: terms/*.yaml → /terms/ (색인) + /terms/<slug>/ (용어별 페이지)

용어 하나 = 페이지 하나. 첫 문장(short)이 "○○이란?" 질문에 대한 바로 쓰는 답이 되도록 씁니다.
build.py 가 load() 로 읽고, page_dicts() 로 페이지를 만들고, body()/index_body()/jsonld() 로 내용을 채웁니다.
"""
import html
from pathlib import Path

import yaml

CATS = {"divorce": "이혼·가사", "criminal": "형사"}


def _e(s):
    return html.escape(str(s), quote=True)


def load(root):
    terms = []
    for cat in CATS:
        f = Path(root) / "terms" / f"{cat}.yaml"
        if not f.exists():
            continue
        for t in yaml.safe_load(f.read_text(encoding="utf-8")) or []:
            t["cat"] = cat
            t.setdefault("aka", [])
            t.setdefault("links", [])
            t.setdefault("see", [])
            t.setdefault("examples", [])
            t["path"] = f"/terms/{t['slug']}/"
            terms.append(t)
    slugs = [t["slug"] for t in terms]
    dup = {s for s in slugs if slugs.count(s) > 1}
    if dup:
        raise SystemExit(f"용어 slug 중복: {sorted(dup)}")
    known = set(slugs)
    for t in terms:
        bad = [s for s in t["see"] if s not in known]
        if bad:
            raise SystemExit(f"{t['term']}: 없는 용어를 참조함 {bad}")
        for k in ("term", "slug", "short", "body", "law"):
            if not t.get(k):
                raise SystemExit(f"{t.get('term', t.get('slug'))}: '{k}' 없음")
        if t.get("trial") and (not t.get("trial_url") or t["trial"].count("[[") != 1 or t["trial"].count("]]") != 1):
            raise SystemExit(f"{t['term']}: trial 문장은 [[연결 문구]] 하나와 trial_url 이 있어야 합니다")
    return sorted(terms, key=lambda t: t["term"])


def _q(term):
    # 받침 유무에 맞춰 "이란/란"
    last = term.rstrip(")）")[-1]
    code = ord(last) - 0xAC00
    has_batchim = 0 <= code <= 11171 and code % 28 != 0
    return f"{term}{'이란' if has_batchim else '란'}?"


def page_dicts(terms, brand):
    pages = {}
    for t in terms:
        pages[f"term:{t['slug']}"] = {
            "path": t["path"],
            "title": f"{_q(t['term'])} 뜻·요건·근거 조문 정리 | {CATS[t['cat']]} 법률 용어 | {brand}",
            "description": t["short"][:155],
            "h1": _q(t["term"]),
            "lead": f"{CATS[t['cat']]} 법률 용어 사전 · {t['term']}" + (f" ({', '.join(t['aka'])})" if t["aka"] else ""),
            "body": "term",
            "term": t,
            "crumbs": [("법률 용어 사전", "/terms/")],
            "faq": [(f"{_q(t['term'])[:-1]} 무엇인가요?", t["short"])],
        }
    return pages


def _trial(t):
    """용어 본문 끝 한 줄: 소송에서 이 용어를 어떻게 다루는지 재판이혼.com(또는 사이트 안 글)으로 연결."""
    if not t.get("trial"):
        return ""
    pre, rest = t["trial"].split("[[", 1)
    label, post = rest.split("]]", 1)
    return (f'<section class="topic-block term-trial"><h2>소송에서는</h2>'
            f'<p>{_e(pre)}<a href="{_e(t["trial_url"])}">{_e(label)}</a>{_e(post)}</p></section>')


def _examples(t):
    """'이럴 때 해당돼요': 흔한 상황 예시와 상담 안내(변호사 소개·상담 문의)."""
    if not t["examples"]:
        return ""
    lis = "".join(f"<li>{_e(x)}</li>" for x in t["examples"])
    return (f'<section class="topic-block term-examples"><h2>이럴 때 해당돼요</h2><ul>{lis}</ul>'
            f'<p>같은 상황이라도 사실관계에 따라 적용되는 절차와 결과가 달라집니다. 내 사건에 어떻게 적용되는지는 '
            f'<a href="/lawyer/">최염 변호사 소개</a>를 보시고 <a href="/contact/">상담 문의</a>로 남겨 주세요.</p></section>')


def body(t, by_slug):
    paras = "".join(f"<p>{_e(p.strip())}</p>" for p in t["body"].strip().split("\n\n") if p.strip())
    links = "".join(f'<li><a href="{_e(u)}">{_e(n)}</a></li>' for n, u in t["links"])
    see = "".join(f'<a class="term-chip" href="{by_slug[s]["path"]}">{_e(by_slug[s]["term"])}</a>' for s in t["see"])
    aka = f'<p class="term-aka">같은 뜻·관련 표현: {_e(", ".join(t["aka"]))}</p>' if t["aka"] else ""
    return (f'<p class="answer-box"><strong>한 줄 정의</strong> {_e(t["short"])}</p>'
            + aka
            + f'<article class="post term-body"><h2>자세히 알아보기</h2>{paras}'
            + f'<h2>근거 법령</h2><p class="term-law">{_e(t["law"])}</p></article>'
            + _examples(t)
            + _trial(t)
            + (f'<section class="topic-block"><h2>관련 안내와 도구</h2><ul>{links}</ul></section>' if links else "")
            + (f'<section class="topic-block"><h2>함께 알아두면 좋은 용어</h2><div class="term-chips">{see}</div></section>' if see else "")
            + '<p class="more"><a href="/terms/">법률 용어 사전 전체 보기 →</a> · <a href="/contact/">상담 문의 →</a></p>')


def index_body(terms):
    out = ['<div class="term-search"><label for="term-q">용어 찾기</label>'
           '<input id="term-q" type="search" placeholder="예: 재산분할, 기소유예" autocomplete="off"></div>']
    for cat, label in CATS.items():
        items = [t for t in terms if t["cat"] == cat]
        if not items:
            continue
        lis = "".join(
            f'<li data-k="{_e(" ".join([t["term"], *t["aka"]]))}"><a href="{t["path"]}"><strong>{_e(t["term"])}</strong>'
            f'<span>{_e(t["short"])}</span></a></li>' for t in items)
        out.append(f'<section class="term-group" id="{cat}"><h2>{label} 용어 <small>{len(items)}개</small></h2><ul class="term-list">{lis}</ul></section>')
    out.append("""<p class="term-none" hidden>찾는 용어가 없습니다. <a href="/contact/">상담 문의</a>로 물어보셔도 됩니다.</p>
<script>
(function () {
  var q = document.getElementById("term-q"), none = document.querySelector(".term-none");
  q.addEventListener("input", function () {
    var v = q.value.trim(), shown = 0;
    document.querySelectorAll(".term-list li").forEach(function (li) {
      var ok = !v || li.dataset.k.indexOf(v) >= 0 || li.textContent.indexOf(v) >= 0;
      li.hidden = !ok; if (ok) shown++;
    });
    document.querySelectorAll(".term-group").forEach(function (g) {
      g.hidden = !g.querySelector("li:not([hidden])");
    });
    none.hidden = shown > 0;
  });
})();
</script>""")
    return "".join(out)


def jsonld_term(t, domain, author_id):
    return {
        "@context": "https://schema.org", "@type": "DefinedTerm",
        "name": t["term"], "alternateName": t["aka"] or None,
        "description": t["short"], "url": domain + t["path"],
        "termCode": t["slug"], "inLanguage": "ko-KR",
        "inDefinedTermSet": {"@type": "DefinedTermSet", "@id": f"{domain}/terms/#set",
                             "name": "최염 변호사의 이혼·형사 법률 용어 사전", "url": f"{domain}/terms/"},
        "subjectOf": {"@type": "WebPage", "url": domain + t["path"], "author": {"@id": author_id}},
    }


def jsonld_set(terms, domain, author_id):
    return {
        "@context": "https://schema.org", "@type": "DefinedTermSet", "@id": f"{domain}/terms/#set",
        "name": "최염 변호사의 이혼·형사 법률 용어 사전", "url": f"{domain}/terms/", "inLanguage": "ko-KR",
        "creator": {"@id": author_id},
        "hasDefinedTerm": [{"@type": "DefinedTerm", "name": t["term"], "url": domain + t["path"]} for t in terms],
    }
