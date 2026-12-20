"""haedap.com 정적 사이트 생성기.

사무소 정보는 site.json, 페이지 내용은 아래 PAGES에서 고칩니다.
실행: python3 build.py  →  docs/ 폴더에 완성된 사이트가 만들어집니다.
GitHub Pages는 main 브랜치의 /docs 폴더를 공개합니다.
"""
import datetime as dt
import html
import json
import shutil
from pathlib import Path

import markdown
import yaml

import images
import ebook
import widgets
import terms as termdict
import selfcheck
import static_tools

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
CFG = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))

DOMAIN = CFG["domain"].rstrip("/")
LAWYER = CFG["lawyer"]
BRAND = CFG["brand"]
OFFICE = CFG["office_name"] or f"변호사 {LAWYER}"
UPDATED = CFG["updated"]

CREDENTIALS = [
    "대한변호사협회 등록 이혼 전문변호사",
    "대한변호사협회 등록 형사법 전문변호사",
    "제55회 사법시험 합격",
    "사법연수원 제45기 수료",
    "변리사 자격 보유",
]

DISCLAIMER = (
    "이 사이트의 글은 일반적인 법률 정보이며, 개별 사건에 대한 법률 자문이 아닙니다. "
    "사건의 결과는 사실관계와 증거에 따라 달라지므로 구체적인 판단은 상담을 통해 받으시기 바랍니다."
)

# ---------------------------------------------------------------- FAQ
DIVORCE_FAQ = [
    ("협의이혼은 신청부터 이혼까지 얼마나 걸리나요?",
     "가정법원에 협의이혼 의사확인을 신청한 뒤 숙려기간을 거쳐야 합니다. "
     "미성년 자녀가 있으면 3개월, 없으면 1개월이 원칙입니다(민법 제836조의2). "
     "가정폭력처럼 급박한 사정이 있으면 기간이 줄거나 면제될 수 있습니다."),
    ("상대방이 이혼을 거부하면 어떻게 하나요?",
     "협의가 안 되면 가정법원에 재판상 이혼을 청구합니다. "
     "배우자의 부정행위, 악의의 유기, 심히 부당한 대우, 3년 이상 생사불명, "
     "그 밖에 혼인을 계속하기 어려운 중대한 사유가 법이 정한 이혼 사유입니다(민법 제840조)."),
    ("재산분할은 언제까지 청구할 수 있나요?",
     "이혼한 날부터 2년 안에 청구해야 하며, 이 기간이 지나면 권리가 사라집니다(민법 제839조의2). "
     "혼인 중 함께 형성하거나 유지한 재산이 대상이고, 각자의 기여도에 따라 비율이 정해집니다."),
    ("양육비는 어떻게 정해지나요?",
     "법원은 부모의 소득과 자녀의 나이 등을 반영한 양육비 산정기준표를 참고해 정합니다. "
     "정해진 양육비를 주지 않으면 이행명령, 직접지급명령 같은 절차로 받아낼 수 있습니다."),
    ("배우자의 외도 상대방에게도 위자료를 청구할 수 있나요?",
     "부정행위로 혼인생활이 침해되었다면 배우자뿐 아니라 그 상대방에게도 손해배상(위자료)을 청구할 수 있습니다. "
     "이혼을 하지 않는 경우에도 청구할 수 있으며, 증거를 적법하게 확보하는 것이 중요합니다."),
]

CRIMINAL_FAQ = [
    ("경찰에서 출석 요구를 받았는데 혼자 가도 되나요?",
     "갈 수는 있지만, 첫 조사에서 한 진술은 이후 수사와 재판에서 계속 근거로 쓰입니다. "
     "피의자는 조사에 변호인을 참여시킬 권리가 있으므로(형사소송법 제243조의2), "
     "출석 전에 사실관계를 정리하고 변호인과 함께 가는 것을 권합니다."),
    ("조사에서 진술을 거부해도 불이익이 없나요?",
     "피의자에게는 진술거부권이 있고, 수사기관은 조사 전에 이를 알려야 합니다. "
     "다만 언제 어떤 부분을 진술할지는 사건마다 전략이 다르므로 변호인과 상의해 정하는 것이 좋습니다."),
    ("구속영장이 청구되면 어떻게 되나요?",
     "판사가 피의자를 직접 심문하는 영장실질심사가 열립니다. "
     "도주나 증거인멸 우려가 없다는 점, 주거와 직업이 일정하다는 점 등을 자료로 보여주는 것이 핵심입니다."),
    ("피해자와 합의하면 사건이 끝나나요?",
     "피해자가 처벌을 원하지 않으면 공소를 제기할 수 없는 반의사불벌죄나, 고소가 있어야 하는 친고죄는 합의로 사건이 끝날 수 있습니다. "
     "그 밖의 범죄는 합의해도 처벌이 면제되지는 않지만, 처분과 양형에 중요한 사정으로 반영됩니다."),
    ("범죄 피해를 입었는데 고소는 어떻게 하나요?",
     "경찰서에 고소장을 제출합니다(2026년 10월 2일부터 고소는 사법경찰관에게 하도록 바뀌어 공소청에는 낼 수 없습니다, 형사소송법 제237조). "
     "피해 사실, 가해자, 증거를 정리해 제출해야 수사가 빠르게 진행되며, 변호사가 고소 대리와 피해자 조사 동석을 맡을 수 있습니다."),
]

# ---------------------------------------------------------------- PAGES
PAGES = {
    "index": {
        "path": "/",
        "title": f"이혼·형사 자가점검과 양육비·기한 계산기, 법률 용어 사전 | {BRAND}",
        "description": (f"대한변협 등록 이혼 전문변호사·형사법 전문변호사 {LAWYER}. "
                        "협의이혼, 재판상 이혼, 재산분할, 양육권부터 경찰 조사, 구속, 형사재판까지 상담합니다."),
        "h1": "이혼과 형사 사건,<br>처음부터 끝까지 함께합니다",
        "lead": (f"대한변호사협회에 이혼 전문변호사와 형사법 전문변호사로 등록된 {LAWYER} 변호사가 "
                 "직접 상담하고 사건을 맡습니다."),
        "body": "home",
    },
    "divorce": {
        "path": "/divorce/",
        "title": f"이혼 정보 정리 | 협의이혼 절차·재산분할 기한·양육비 계산 | {BRAND}",
        "description": ("협의이혼 절차, 재판상 이혼 사유, 재산분할 청구기간, 양육비 산정, 상간자 위자료까지. "
                        f"대한변협 등록 이혼 전문변호사 {LAWYER} 변호사가 정리했습니다."),
        "h1": "이혼 절차·재산분할·양육비 안내",
        "crumb": "이혼",
        "lead": "이혼은 감정과 재산, 자녀의 미래가 함께 걸린 문제입니다. 지금 단계에서 무엇을 준비해야 하는지부터 정리해 드립니다.",
        "sections": [
            ("협의이혼", "부부가 이혼과 자녀 문제에 합의했다면 가정법원의 의사확인을 거쳐 이혼할 수 있습니다. "
                       "재산분할과 양육 조건을 서면으로 정리해 두어야 이혼 뒤 분쟁을 막을 수 있습니다.",
                       ("협의이혼과 재판이혼 비교 (재판이혼.com)", "https://xn--hu5b1dm87a38c.com/column/mutual-vs-judicial.php")),
            ("재판상 이혼", "상대방이 이혼을 거부하거나 조건이 맞지 않으면 소송으로 진행합니다. "
                         "법이 정한 이혼 사유를 증거로 입증하는 것이 핵심입니다.",
                         ("재판이혼 절차와 기간 (재판이혼.com)", "https://xn--hu5b1dm87a38c.com/guide/process.php")),
            ("재산분할", "부동산, 예금, 주식, 퇴직금, 사업체 등 혼인 중 형성한 재산을 기여도에 따라 나눕니다. "
                       "상대방의 재산을 파악하기 어렵다면 법원의 재산명시·조회 절차를 활용합니다.",
                       ("재산분할 대상과 기여도 (재판이혼.com)", "https://xn--hu5b1dm87a38c.com/guide/property.php")),
            ("양육권·양육비·면접교섭", "법원은 자녀의 복리를 기준으로 친권자와 양육자를 정합니다. "
                                 "양육비와 면접교섭 방법도 구체적으로 정해 두는 것이 좋습니다.",
                                 ("친권·양육권·양육비 기준 (재판이혼.com)", "https://xn--hu5b1dm87a38c.com/guide/custody.php")),
            ("위자료·상간자 소송", "배우자의 부정행위나 부당한 대우로 받은 정신적 손해를 청구합니다. "
                              "외도 상대방을 상대로 한 소송도 함께 검토합니다.",
                              ("이혼 위자료 청구 기준 (재판이혼.com)", "https://xn--hu5b1dm87a38c.com/guide/alimony.php")),
        ],
        "faq": DIVORCE_FAQ,
    },
    "criminal": {
        "path": "/criminal/",
        "title": f"형사법 전문변호사 {LAWYER} | 경찰조사·구속·형사재판",
        "description": ("경찰 출석 요구, 피의자 조사 변호인 참여, 구속영장실질심사, 합의, 형사재판, 고소 대리까지. "
                        f"대한변협 등록 형사법 전문변호사 {LAWYER} 변호사가 정리했습니다."),
        "h1": "형사 사건 대응: 경찰 조사부터 형사재판까지",
        "crumb": "형사",
        "lead": "형사 사건은 첫 조사의 대응이 결과를 크게 좌우합니다. 수사 단계부터 재판까지 단계별로 함께 대응합니다.",
        "sections": [
            ("수사 단계 대응", "경찰 등 수사기관 출석 전 사실관계와 증거를 정리하고, 피의자 조사에 변호인으로 참여합니다."),
            ("구속 대응", "영장실질심사 준비, 구속적부심, 보석 청구로 신병 확보에 대응합니다."),
            ("형사재판", "공소사실을 다투는 사건은 증거와 법리로 무죄를 다투고, "
                       "인정하는 사건은 양형 자료를 충실히 준비합니다."),
            ("피해자 고소 대리", "고소장 작성과 제출, 피해자 조사 동석, 손해배상 청구까지 피해자 편에서 진행합니다."),
            ("주요 사건 유형", "성범죄, 사기·횡령 등 재산범죄, 폭행·상해, 음주운전·교통사고, 가정폭력 사건 등."),
        ],
        "faq": CRIMINAL_FAQ,
    },
    "lawyer": {
        "path": "/lawyer/",
        "title": f"{LAWYER} 변호사 | 대한변협 등록 이혼·형사법 전문변호사 | {OFFICE}",
        "description": (f"{LAWYER} 변호사 약력. 제55회 사법시험 합격, 사법연수원 제45기 수료, "
                        "대한변호사협회 등록 이혼 전문변호사·형사법 전문변호사."),
        "h1": f"{LAWYER} 변호사",
        "lead": "의뢰인의 이야기를 끝까지 듣고, 지금 할 수 있는 가장 현실적인 방법을 함께 찾습니다.",
        "body": "lawyer",
        "og": ["lawyer-choi-yeom.jpg", f"{LAWYER} 변호사 프로필 사진", 720, 1080],
    },
    "faq": {
        "path": "/faq/",
        "title": f"자주 묻는 질문 | 이혼·형사 | {BRAND}",
        "description": "협의이혼 기간, 이혼 거부 시 대처, 재산분할 기한, 양육비 기준부터 경찰 출석요구, 진술거부권, 구속까지. 이혼과 형사 사건에서 가장 많이 묻는 질문을 법 조항과 함께 정리했습니다.",
        "h1": "자주 묻는 질문",
        "lead": "상담에서 가장 많이 받는 질문을 짧게 정리했습니다.",
        "body": "faq",
    },
}

NAV = [("selfcheck", "자가점검"), ("divorce", "이혼"), ("criminal", "형사"), ("column", "칼럼"), ("calculator", "양육비 계산기"), ("lawyer", "변호사 소개"), ("contact", "상담 문의")]
NAV_PATH = {"calculator": "/tools/child-support-calculator/", "selfcheck": "/check/"}


KST = dt.timezone(dt.timedelta(hours=9))
TODAY = dt.datetime.now(KST).date()


def load_posts():
    """posts/*.md 를 읽어 오늘(KST) 이전 날짜 글만 최신순으로 돌려줍니다. 미래 날짜 글은 예약 게시."""
    posts = []
    for f in sorted((ROOT / "posts").glob("*.md")):
        raw = f.read_text(encoding="utf-8")
        _, fm, body = raw.split("---", 2)
        meta = yaml.safe_load(fm)
        date = meta["date"] if isinstance(meta["date"], dt.date) else dt.date.fromisoformat(str(meta["date"]))
        if date > TODAY:
            continue
        meta["date"] = date
        meta["body_md"] = body
        meta["body_html"] = markdown.markdown(body, extensions=["tables"])
        meta["images"] = []
        meta["path"] = f"/column/{meta['slug']}/"
        meta.setdefault("faq", [])
        posts.append(meta)
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    return posts


POSTS = load_posts()
EBOOKS = {}  # build() 에서 채움: {"divorce": {"path", "title", "chapters"}, ...}


def load_areas():
    """pages/*.md 세부 분야 페이지 → /divorce/<slug>/, /criminal/<slug>/"""
    areas = []
    for f in sorted((ROOT / "pages").glob("*.md")):
        _, fm, body = f.read_text(encoding="utf-8").split("---", 2)
        meta = yaml.safe_load(fm)
        meta["date"] = dt.date.fromisoformat(UPDATED)
        if meta.get("updated"):
            meta["updated"] = str(meta["updated"])
        meta["body_md"] = body
        meta["body_html"] = markdown.markdown(body, extensions=["tables"])
        meta["path"] = f"/{meta['parent']}/{meta['slug']}/"
        meta["images"] = []
        meta.setdefault("faq", [])
        areas.append(meta)
    areas.sort(key=lambda a: (a["parent"] != "divorce", a.get("order", 99)))
    return areas


AREAS = load_areas()
TERMS = termdict.load(ROOT)
TERM_BY = {t["slug"]: t for t in TERMS}
SELFCHECK = selfcheck.load(ROOT)


def autolink_terms(body_html, cat=None, limit=8):
    """본문에서 용어가 처음 나오는 곳 하나씩을 용어 사전 페이지로 연결합니다.
    제목·표 머리·굵은 글씨·기존 링크 안은 건드리지 않고, 한 페이지에 최대 limit 개."""
    import re
    names = sorted(((n, t) for t in TERMS if cat in (None, t["cat"]) for n in [t["term"], *t["aka"]] if len(n) >= 2), key=lambda x: -len(x[0]))
    parts = re.split(r"(<[^>]+>)", body_html)
    depth, used, links = 0, set(), []
    for i, part in enumerate(parts):
        if part.startswith("<"):
            m = re.match(r"<(/?)\s*([a-zA-Z0-9]+)", part)
            if m and m.group(2).lower() in ("a", "h1", "h2", "h3", "h4", "th", "strong", "code"):
                depth = max(depth + (-1 if m.group(1) else 1), 0)
            continue
        if depth:
            continue
        for n, t in names:
            if len(links) >= limit:
                break
            if t["slug"] in used or n not in part:
                continue
            # 단어 중간(앞 글자가 한글)에 걸린 경우는 건너뜀: 수사기관의 '사기', 불기소의 '기소'
            # 더 긴 용어의 앞부분인 경우도 건너뜀: 기소유예의 '기소'
            longer = [m for m, _ in names if len(m) > len(n) and m.startswith(n)]
            j = next((mm.start() for mm in re.finditer(re.escape(n), part)
                      if (mm.start() == 0 or not ("가" <= part[mm.start() - 1] <= "힣"))
                      and not any(part.startswith(m, mm.start()) for m in longer)), -1)
            if j < 0:
                continue
            token = f"\x00{len(links)}\x00"
            links.append(f'<a class="term-link" href="{t["path"]}">{n}</a>')
            part = part[:j] + token + part[j + len(n):]
            used.add(t["slug"])
        parts[i] = part
    out = "".join(parts)
    for k, link in enumerate(links):
        out = out.replace(f"\x00{k}\x00", link)
    return out


for _item in POSTS + AREAS:
    _cat = _item.get("parent") or {"이혼": "divorce", "형사": "criminal"}.get(_item.get("category"))
    _item["body_html"] = autolink_terms(_item["body_html"], _cat)

CALC_FAQ = [
    ("양육비 산정기준표는 언제 기준인가요?",
     "현재 법원 실무에서 쓰는 기준표는 서울가정법원이 2021년 12월 22일 공표하고 2022년 3월 1일부터 시행 중인 「2021년 양육비 산정기준표」입니다."),
    ("소득은 세전인가요, 세후인가요?",
     "2021년 기준표는 부모 각자의 세전 소득을 합산해 구간을 정합니다. 영업소득이 있다면 그 금액도 포함합니다."),
    ("계산 결과대로 양육비가 정해지나요?",
     "기준표는 법원이 참고하는 기준일 뿐 법적 구속력이 있는 금액은 아닙니다. 법원은 자녀 수, 거주 지역, 학비·의료비, 부모의 재산 등을 고려해 가산하거나 감산합니다."),
]
CATEGORY_PATH = {"이혼": "/divorce/", "형사": "/criminal/"}
JAEPAN = "https://xn--hu5b1dm87a38c.com"


def trial_links(items, heading="소송으로 다툴 때"):
    """머리말 trial: [[제목, 주소], ...] → 소송 단계 안내(재판이혼.com)로 가는 짧은 연결 목록."""
    if not items:
        return ""
    lis = "".join(f'<li><a href="{html.escape(u, quote=True)}">{html.escape(n)}</a></li>' for n, u in items)
    return f'<section class="topic-block trial-links"><h2>{html.escape(heading)}</h2><ul>{lis}</ul></section>'


PAGES["calculator"] = {
    "path": "/tools/child-support-calculator/",
    "title": f"양육비 계산기 (2021년 산정기준표 기준) | {BRAND}",
    "description": "부모 소득과 자녀 나이를 넣으면 서울가정법원 양육비 산정기준표로 예상 양육비와 분담액을 계산합니다. 이혼 전문변호사 최염이 만든 계산 도구입니다.",
    "h1": "양육비 계산기",
    "lead": "부모의 월 소득과 자녀 나이만 넣으면 법원 기준표로 예상 양육비를 바로 계산해 드립니다.",
    "body": "calculator",
    "faq": CALC_FAQ,
}

PAGES["deadline"] = {
    "path": "/tools/deadline-calculator/",
    "title": f"법률 기한 계산기 (항소·정식재판·재산분할·상간소송) | {BRAND}",
    "description": "약식명령 정식재판 청구, 형사·가사·민사 항소, 재산분할 청구 2년, 상간자 위자료 3년, 협의이혼 숙려기간 등 법률 기한의 마감일을 민법·형사소송법 계산 방식으로 계산합니다.",
    "h1": "법률 기한 계산기",
    "lead": "기준일만 넣으면 항소, 정식재판 청구, 재산분할 청구 같은 법률 기한의 마감일을 바로 알려드립니다.",
    "body": "deadline",
    "faq": [
        ("기간은 어떻게 세나요?", "민법과 형사소송법은 기간의 첫날을 빼고 계산합니다. 예를 들어 7일 안에 항소해야 한다면 판결을 선고받은 다음 날부터 7일째 되는 날이 마지막 날입니다(민법 제157조, 형사소송법 제66조)."),
        ("마지막 날이 주말이면요?", "기간의 마지막 날이 토요일이나 공휴일이면 그다음 날까지 기간이 늘어납니다(민법 제161조, 형사소송법 제66조 제3항). 이 계산기는 주말, 양력 공휴일과 그 대체공휴일은 자동 반영하지만, 설날·추석·부처님오신날(음력)과 임시공휴일은 직접 확인해야 합니다."),
        ("기한을 넘기면 어떻게 되나요?", "항소·정식재판 청구 기간이나 재산분할 청구 기간 같은 기한을 넘기면 원칙적으로 그 권리를 행사할 수 없습니다. 본인의 책임 없는 사유로 늦었다면 예외 절차가 있을 수 있으니 바로 상담을 받아 보세요."),
    ],
}

PAGES["guide"] = {
    "path": "/guide/",
    "title": f"내 상황 찾기 | 이혼·형사 어디서부터 시작할까 | {BRAND}",
    "description": "질문 몇 개에 답하면 이혼, 양육비, 외도, 경찰 조사, 형사재판, 범죄 피해 등 내 상황에 맞는 안내 페이지와 기한 계산기를 찾아 드립니다.",
    "h1": "내 상황 찾기",
    "lead": "어디서부터 알아봐야 할지 막막하다면, 질문 몇 개로 지금 필요한 안내를 찾아 드립니다.",
    "body": "guide",
}

CHECKLIST_PRINT_JS = ("<script>function printList(id){document.body.classList.add('print-one');"
                      "document.querySelectorAll('.checklist-block').forEach(function(s){s.classList.toggle('print-target',s.id===id);});"
                      "window.print();setTimeout(function(){document.body.classList.remove('print-one');},500);}</script>")

# 체크리스트별 독립 페이지(/checklists/<id>/): 검색 제목과 함께 쓸 도구
CHECKLIST_EXTRA = {
    "consensual-divorce": {"title": "협의이혼 준비서류 체크리스트 (신청서·증명서·양육 협의서)",
                           "links": [("협의이혼 상담 전 자가점검", "/check/consensual-divorce/"),
                                     ("숙려기간 끝나는 날 계산", "/tools/deadline-calculator/?type=cool3"),
                                     ("양육비 계산기", "/tools/child-support-calculator/"),
                                     ("용어: 협의이혼", "/terms/consensual-divorce/")]},
    "divorce-lawsuit": {"title": "이혼소송 준비 자료 체크리스트 (증거·재산·양육 자료)",
                        "links": [("이혼소송 상담 전 자가점검", "/check/divorce-lawsuit/"),
                                  ("재산분할 상담 전 자가점검", "/check/property-division/"),
                                  ("재산분할 청구 기한 계산", "/tools/deadline-calculator/?type=property"),
                                  ("용어: 재판상 이혼", "/terms/judicial-divorce/")]},
    "police-investigation": {"title": "경찰 조사 출석 전 준비물 체크리스트 (피의자·참고인)",
                             "links": [("경찰 출석요구를 받았을 때", "/column/police-summons/"),
                                       ("상담 전 자가점검(음주운전·사기·성범죄 등)", "/check/"),
                                       ("용어: 진술거부권", "/terms/right-to-silence/"),
                                       ("용어: 피의자신문조서", "/terms/interrogation-record/")]},
    "criminal-complaint": {"title": "고소장 제출 준비서류 체크리스트 (피해자)",
                           "links": [("사기 상담 전 자가점검", "/check/fraud/"),
                                     ("고소 기간 계산", "/tools/deadline-calculator/?type=complaint"),
                                     ("용어: 고소", "/terms/criminal-complaint/"),
                                     ("용어: 배상명령", "/terms/compensation-order/")]},
}


def checklist_block(c, link_self=True):
    n, groups = 0, ""
    for g in c["groups"]:
        items = ""
        for it in g["items"]:
            n += 1
            items += f'<li><label><input type="checkbox"> <span>{e(it)}</span></label></li>'
        groups += f'<h3>{e(g["name"])}</h3><ul class="checklist">{items}</ul>'
    head = (f'<a href="/checklists/{c["id"]}/">{e(c["title"])}</a>' if link_self else e(c["title"]))
    return (f'<section class="topic-block checklist-block" id="{c["id"]}"><h2>{head} <small>{n}개 항목</small></h2>'
            f'<p>{e(c["intro"])}</p>{groups}'
            f'<p class="no-print"><button type="button" class="btn-line" onclick="printList(\'{c["id"]}\')">이 목록만 인쇄</button> '
            f'<a href="{c["link"]}">관련 안내 보기 →</a></p></section>')


def checklist_pages():
    pages = {}
    for c in json.loads((ROOT / "src" / "checklists.json").read_text(encoding="utf-8")):
        x = CHECKLIST_EXTRA.get(c["id"], {})
        title = x.get("title", f'{c["title"]} 준비서류 체크리스트')
        pages[f"checklist:{c['id']}"] = {
            "path": f"/checklists/{c['id']}/",
            "title": f"{title} | {BRAND}",
            "description": c["intro"][:155],
            "h1": title,
            "lead": c["intro"],
            "body": "checklist-one",
            "checklist": c,
            "crumbs": [("준비서류 체크리스트", "/checklists/")],
        }
    return pages


PAGES["checklists"] = {
    "path": "/checklists/",
    "title": f"사건별 준비서류 체크리스트 (협의이혼·이혼소송·경찰조사·고소) | {BRAND}",
    "description": "협의이혼 신청 서류, 이혼소송 준비 자료, 경찰 등 수사기관 조사 출석 전 준비물, 고소장 제출 서류를 체크하면서 확인하고 인쇄할 수 있습니다.",
    "h1": "준비서류 체크리스트",
    "lead": "사건별로 챙겨야 할 서류와 자료를 하나씩 체크하고, 필요하면 인쇄해서 가져가세요.",
    "body": "checklists",
    "faq": [
        ("협의이혼 서류는 어디서 발급받나요?", "가족관계증명서·혼인관계증명서는 주민센터, 정부24, 대법원 전자가족관계등록시스템에서 발급받을 수 있고, 협의이혼의사확인신청서와 양육 협의서 양식은 가정법원이나 대법원 전자민원센터에서 받을 수 있습니다."),
        ("증명서는 일반과 상세 중 무엇으로 떼야 하나요?", "협의이혼 신청에는 보통 상세 증명서를 주민등록번호 뒷자리까지 공개해서 발급받습니다. 법원마다 요구가 조금 다를 수 있으니 접수 전에 관할 법원 안내를 확인하세요."),
        ("상담 받을 때도 이 서류를 다 가져가야 하나요?", "모두 준비하지 않아도 상담은 가능합니다. 다만 사건 경위 메모와 핵심 증거를 미리 정리해 오시면 짧은 시간에 더 정확한 안내를 받을 수 있습니다."),
    ],
}

PAGES["widgets"] = {
    "path": "/widgets/",
    "title": f"양육비·기한 계산기 퍼가기 (블로그·홈페이지용 무료 위젯) | {BRAND}",
    "description": "양육비 계산기와 법률 기한 계산기를 블로그나 홈페이지에 그대로 붙일 수 있는 무료 위젯 코드입니다. 법원 기준이 바뀌면 자동으로 갱신됩니다.",
    "h1": "계산기 퍼가기",
    "lead": "양육비 계산기와 법률 기한 계산기를 내 블로그·홈페이지에 무료로 붙일 수 있습니다.",
    "body": "widgets",
}

PAGES["terms"] = {
    "path": "/terms/",
    "title": f"이혼·형사 법률 용어 사전 (재산분할·양육비·기소유예·집행유예 뜻 정리) | {BRAND}",
    "description": "재산분할, 양육비, 숙려기간, 상간소송, 기소유예, 집행유예, 약식명령 등 이혼·가사와 형사 사건에서 자주 쓰는 법률 용어의 뜻과 근거 조문을 쉽게 정리했습니다.",
    "h1": "법률 용어 사전",
    "lead": "이혼·가사와 형사 사건에서 자주 듣는 법률 용어를 한 줄 정의와 근거 조문으로 쉽게 풀었습니다.",
    "body": "terms",
}

PAGES["contact"] = {
    "path": "/contact/",
    "title": f"상담 문의 | {BRAND}",
    "description": "이혼·형사 사건 상담 문의. 서울 서초동 BK법률사무소 최염 변호사가 직접 상담합니다. 전화 02-584-7977, 카카오톡, 문자로 24시간 상담 신청을 받습니다.",
    "h1": "상담 문의",
    "lead": "편한 방법으로 연락 주세요. 24시간 상담 신청을 받습니다.",
    "body": "contact",
}

PAGES["column"] = {
    "path": "/column/",
    "title": f"법률 칼럼 | 이혼·형사 | {BRAND}",
    "description": "이혼과 형사 사건에서 실제로 많이 묻는 질문을 최염 변호사가 법 조항과 함께 정리한 칼럼입니다.",
    "h1": "법률 칼럼",
    "lead": "의뢰인들이 가장 많이 묻는 내용을 하나씩 정리합니다.",
    "body": "column",
}


def e(s):
    return html.escape(s, quote=True)


def home_quick_contact():
    """홈 자가점검 버튼 밑 '바로 상담하기' 아이콘 줄."""
    phone = CFG.get("mobile") or CFG["phone"]
    ic_tel = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>'
    ic_talk = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3C6.5 3 2 6.6 2 11c0 2.8 1.8 5.3 4.6 6.7l-1 3.6 4.1-2.7c.8.1 1.5.2 2.3.2 5.5 0 10-3.6 10-8S17.5 3 12 3z"/></svg>'
    ic_mail = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2zm0 2v.4l8 5 8-5V7H4zm16 2.8-8 5-8-5V17h16V9.8z"/></svg>'
    items = [
        (f'tel:{phone.replace("-", "")}', ic_tel, "전화", "qc-tel", ""),
        (CFG["kakao_url"], ic_talk, "카카오톡", "qc-kakao", ' target="_blank" rel="noopener"'),
        ("/contact/", ic_mail, "상담 문의", "qc-form", ""),
    ]
    links = "".join(f'<a class="qc {c}" href="{e(u)}"{x}>{ic}<span>{t}</span></a>' for u, ic, t, c, x in items)
    return f'<div class="quick-contact"><span class="qc-label">바로 상담하기</span><div class="qc-row">{links}</div></div>'


def hero_slot(page):
    """제목 아래 칸: 자가점검 시작 화면은 검색창, 자가점검 분야 화면은 비움, 나머지는 상담 버튼."""
    if page.get("body") == "selfcheck":
        return selfcheck.hub_hero(selfcheck.index_entries(SELFCHECK, PAGES, POSTS, AREAS, TERMS), CFG, SELFCHECK)
    if page.get("body") == "selfcheck-field":
        return ""
    if page.get("path") == "/contact/":
        return ""
    if page.get("path") == "/":
        # 홈: 위에는 자가점검, 상담 버튼은 아래 '상담 연결' 칸으로
        return ('<a class="sc-home-start" href="/check/"><strong>상담 전 자가점검 시작하기</strong>'
                '<span>보기만 고르면 관련 법조문·준비 서류·지금 할 일을 정리해 드립니다</span></a>'
                + home_quick_contact())
    return f'<div class="cta">{contact_items()}</div>'


def contact_items():
    items = []
    if CFG["phone"]:
        items.append(f'<a class="btn btn-primary" href="tel:{e(CFG["phone"].replace("-", ""))}">전화 상담 {e(CFG["phone"])}</a>')
    if CFG.get("mobile"):
        items.append(f'<a class="btn" href="tel:{e(CFG["mobile"].replace("-", ""))}">휴대폰 {e(CFG["mobile"])}</a>')
    if CFG["kakao_url"]:
        items.append(f'<a class="btn btn-kakao" href="{e(CFG["kakao_url"])}" rel="noopener">카카오톡 상담</a>')
    if CFG["email"]:
        items.append(f'<a class="btn" href="mailto:{e(CFG["email"])}">이메일 문의</a>')
    if not items:
        items.append('<span class="btn btn-disabled">상담 연락처 준비 중</span>')
    return "\n".join(items)


def office_lines():
    rows = [("사무소", OFFICE)]
    if CFG["address"]:
        rows.append(("주소", CFG["address"]))
    if CFG["phone"]:
        rows.append(("대표전화", CFG["phone"]))
    if CFG.get("mobile"):
        rows.append(("휴대폰", CFG["mobile"]))
    if CFG["hours"]:
        rows.append(("상담 시간", CFG["hours"]))
    out = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in rows)
    out += '<div><dt>공식 홈페이지</dt><dd><a href="https://bk-lawoffice.com/">bk-lawoffice.com</a></dd></div>'
    return out


def jsonld_business():
    data = {
        "@context": "https://schema.org",
        "@type": "LegalService",
        "@id": f"{DOMAIN}/#office",
        "name": OFFICE,
                "url": f"{DOMAIN}/",
        "description": PAGES["index"]["description"],
        "areaServed": {"@type": "Country", "name": "대한민국"},
        "knowsAbout": ["이혼", "재산분할", "양육권", "양육비", "위자료", "상간자 소송",
                       "형사소송", "경찰조사", "구속영장실질심사", "고소 대리"],
        "employee": {"@id": f"{DOMAIN}/#lawyer"},
    }
    if CFG["phone"]:
        data["telephone"] = CFG["phone"]
    if CFG["email"]:
        data["email"] = CFG["email"]
    if CFG["address"]:
        data["address"] = {"@type": "PostalAddress", "streetAddress": "서초대로56길 22, 2층",
                           "addressLocality": "서초구", "addressRegion": "서울특별시", "addressCountry": "KR"}
    same = ([CFG["kakao_url"]] if CFG["kakao_url"] else []) + CFG.get("office_same_as", [])
    if same:
        data["sameAs"] = same
    if CFG["hours"].startswith("24"):
        data["openingHoursSpecification"] = {
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": "00:00", "closes": "23:59"}
    return data


def jsonld_person():
    return {
        "@context": "https://schema.org",
        "@type": "Person",
        "@id": f"{DOMAIN}/#lawyer",
        "name": LAWYER,
        "alternateName": ["최염 변호사", f"최염 변호사({OFFICE})", "Choi Yeom", "Yeom Choi", "Yum Choi"],
        "jobTitle": ["변호사", "변리사"],
        "url": f"{DOMAIN}/lawyer/",
        "image": {"@type": "ImageObject", "url": f"{DOMAIN}/lawyer-choi-yeom.jpg", "width": 720, "height": 1080,
                  "caption": f"{LAWYER} 변호사"},
        "worksFor": {"@id": f"{DOMAIN}/#office"},
        "knowsAbout": ["이혼", "가사소송", "형사법", "형사소송"],
        "hasCredential": [
            {"@type": "EducationalOccupationalCredential", "name": c,
             "recognizedBy": {"@type": "Organization", "name": "대한변호사협회"}}
            for c in CREDENTIALS[:2]
        ] + [{"@type": "EducationalOccupationalCredential", "name": "변리사 자격",
              "credentialCategory": "professional license"}],
        "alumniOf": {"@type": "Organization", "name": "사법연수원"},
        "memberOf": {"@type": "Organization", "name": "서울지방변호사회"},
        "knowsLanguage": ["ko", "en"],
        "description": CFG.get("profile", {}).get("intro", ""),
        "hasOccupation": {"@type": "Occupation", "name": "변호사", "occupationLocation": {"@type": "City", "name": "서울"}},
        "sameAs": CFG.get("person_same_as", []),
    }


def jsonld_faq(faq):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faq
        ],
    }


def jsonld_breadcrumb(page):
    if page["path"] == "/":
        return None
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": BRAND, "item": f"{DOMAIN}/"},
            *[{"@type": "ListItem", "position": 2 + i, "name": n, "item": f"{DOMAIN}{u}"}
              for i, (n, u) in enumerate(page.get("crumbs", []))],
            {"@type": "ListItem", "position": 2 + len(page.get("crumbs", [])), "name": page.get("crumb") or page["h1"].replace("<br>", " "),
             "item": f"{DOMAIN}{page['path']}"},
        ],
    }


def channel_label(u):
    """외부 프로필 주소를 사람이 읽기 좋은 이름으로."""
    from urllib.parse import urlparse
    host = urlparse(u).netloc.lower().removeprefix("www.")
    path = urlparse(u).path.strip("/")
    by_path = {"choy2003-coder": "GitHub 프로필",
               "choy2003-coder/korea-family-criminal-law-data": "양육비·법정 기한 공개 데이터 (GitHub)",
               "choy2003-coder/korean-criminal-family-law-faq": "법률 Q&A 공개 데이터 (GitHub)"}
    if host == "github.com" and path in by_path:
        return by_path[path]
    names = {"lawtalk.co.kr": "로톡 프로필", "lawandgood.com": "로앤굿 프로필", "linkedin.com": "링크드인",
             "blog.naver.com": "네이버 블로그", "choiyeom-lawyer.blogspot.com": "보이스피싱·형사 법률정보 블로그", "bk-lawoffice.com": "BK법률사무소 공식 홈페이지", "sangpyolaw.com": "상표로 (변호사·변리사 최염의 상표 출원·분쟁 안내)",
             "brunch.co.kr": "브런치",
             "github.com": "법률 Q&A 공개 데이터 (GitHub)", "huggingface.co": "법률 Q&A 공개 데이터 (Hugging Face)",
             "orcid.org": "ORCID"}
    if host in names:
        return names[host]
    try:
        return host.encode().decode("idna")
    except Exception:
        return host


def faq_html(faq, heading="자주 묻는 질문"):
    items = "".join(
        f'<details class="faq-item"><summary><h3>{e(q)}</h3></summary><p>{e(a)}</p></details>'
        for q, a in faq
    )
    return f'<section class="faq"><h2>{e(heading)}</h2>{items}</section>'


def post_cards(posts):
    if not posts:
        return '<p class="muted">곧 첫 칼럼이 올라옵니다.</p>'
    return '<ul class="post-list">' + "".join(
        f'<li><a href="{p["path"]}">'
        + (f'<img class="thumb" src="{p["path"]}{p["images"][0][0]}" alt="{e(p["images"][0][1])}" width="240" height="126" loading="lazy">' if p["images"] else "")
        + f'<span class="tag">{e(p["category"])}{" · 판례 해설" if p.get("case") else ""}</span>'
        f'<strong>{e(p["title"])}</strong><span class="excerpt">{e(p["description"])}</span>'
        f'<time datetime="{p["date"]}">{p["date"]}</time></a></li>'
        for p in posts) + "</ul>"


def body_for(key, page):
    kind = page.get("body")
    if kind == "home":
        cards = [
            ("divorce", "이혼", "협의이혼 · 재판상 이혼 · 재산분할 · 양육권 · 양육비 · 위자료 · 상간자 소송"),
            ("criminal", "형사", "경찰 등 수사기관 조사 동행 · 구속 대응 · 형사재판 · 합의 · 피해자 고소 대리"),
        ]
        card_html = "".join(
            f'<a class="card" href="/{k}/"><h2>{e(t)}</h2><p>{e(d)}</p><span class="more">자세히 보기 →</span></a>'
            for k, t, d in cards
        )
        steps = [
            ("상담 예약", "전화나 메시지로 사건 개요와 가능한 시간을 남겨 주세요."),
            ("사건 검토", "자료를 함께 보며 쟁점과 예상되는 절차를 설명드립니다."),
            ("대응 방향 결정", "비용과 일정, 선택할 수 있는 방법을 비교해 함께 정합니다."),
        ]
        step_html = "".join(f"<li><strong>{e(t)}</strong><span>{e(d)}</span></li>" for t, d in steps)
        mixed = DIVORCE_FAQ[:2] + CRIMINAL_FAQ[:2]
        return (
            f'<section class="cards">{card_html}</section>'
            '<section class="subs"><h2>자주 찾는 안내</h2><div class="sub-grid">'
            '<a class="sub-card tool" href="/check/"><strong>상담 전 자가점검</strong><span>보기만 골라 쟁점·서류·할 일 정리</span></a>'
            '<a class="sub-card tool" href="/guide/"><strong>내 상황 찾기</strong><span>질문 몇 개로 필요한 안내 찾기</span></a>'
            '<a class="sub-card tool" href="/tools/deadline-calculator/"><strong>법률 기한 계산기</strong><span>항소·정식재판·재산분할 마감일 계산</span></a>'
            '<a class="sub-card tool" href="/tools/child-support-calculator/"><strong>양육비 계산기</strong><span>소득과 자녀 나이로 예상 양육비 계산</span></a>'
            '<a class="sub-card tool" href="/checklists/"><strong>준비서류 체크리스트</strong><span>협의이혼·이혼소송·경찰 조사·고소</span></a>'
            + "".join(f'<a class="sub-card" href="{a["path"]}"><strong>{e(a["h1"])}</strong><span>{e(a["category"])} · {e(a["title"])}</span></a>' for a in AREAS)
            + '<a class="sub-card" href="/contact/"><strong>상담 문의</strong><span>문자·전화·카카오톡으로 24시간 신청</span></a>'
            + '</div></section>'
            f'<section class="creds"><img class="creds-photo" src="/lawyer-choi-yeom-square.jpg" width="400" height="400" alt="{e(LAWYER)} 변호사" loading="lazy"><h2>{e(LAWYER)} 변호사</h2><ul>'
            + "".join(f"<li>{e(c)}</li>" for c in CREDENTIALS)
            + '</ul><a class="more" href="/lawyer/">변호사 소개 →</a></section>'
            f'<section class="steps"><h2>상담은 이렇게 진행됩니다</h2><ol>{step_html}</ol></section>'
            + f'<section class="contact-now" id="contact-now"><h2>지금 상담하기</h2><p>24시간 전화·문자·카카오톡으로 상담을 신청하실 수 있습니다.</p><div class="cta">{contact_items()}</div></section>'
            + f'<section class="latest"><h2>최근 칼럼</h2>{post_cards(POSTS[:4])}'
            + '<a class="more" href="/column/">칼럼 전체 보기 →</a></section>'
            + faq_html(mixed)
            + '<p class="more-faq"><a href="/faq/">질문 전체 보기 →</a></p>'
        )
    if kind == "lawyer":
        pf = CFG.get("profile", {})

        def ul(items):
            return "<ul>" + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>"
        return (
            f'<figure class="lawyer-photo"><img src="/lawyer-choi-yeom.jpg" width="720" height="1080" alt="{e(LAWYER)} 변호사 프로필 사진" fetchpriority="high"></figure>'
            + (f'<p class="answer-box"><strong>{e(LAWYER)} 변호사</strong> {e(pf["intro"])}</p>' if pf.get("intro") else "")
            + '<section class="profile"><h2>자격·전문분야</h2>' + ul(pf.get("qualifications", CREDENTIALS)) + "</section>"
            + ('<section class="profile"><h2>경력·활동</h2>' + ul(pf["career"]) + "</section>" if pf.get("career") else "")
            + '<section class="profile"><h2>주요 업무</h2><ul>'
            '<li>이혼·가사: <a href="/divorce/seoul-family-court/">협의이혼·재판상 이혼</a>, <a href="/divorce/property-division/">재산분할</a>, '
            '<a href="/divorce/custody/">친권·양육권</a>, 양육비, 위자료, <a href="/divorce/adultery-lawsuit/">상간소송</a></li>'
            '<li>형사: <a href="/column/police-summons/">수사 단계 변호</a>, 구속 대응, <a href="/criminal/seoul-central-court/">형사재판</a>, '
            '<a href="/criminal/sex-crime/">성범죄</a>, <a href="/criminal/fraud/">사기·재산범죄</a>, <a href="/criminal/drunk-driving/">음주운전</a>, 피해자 고소 대리</li>'
            "</ul></section>"
            + ('<section class="profile"><h2>방송·언론</h2>' + ul(pf["media"]) + "</section>" if pf.get("media") else "")
            + ('<section class="profile"><h2>상담 언어</h2>' + ul(pf["languages"]) + "</section>" if pf.get("languages") else "")
            + ('<section class="profile"><h2>다른 공식 채널</h2><ul>'
               + "".join(f'<li><a href="{e(u)}" rel="me noopener">{e(channel_label(u))}</a></li>' for u in CFG.get("person_same_as", []) if not any(x in u for x in ("wikidata", "github.com", "huggingface.co", "orcid.org", "zenodo.org", "doi.org")))
               + "</ul></section>" if CFG.get("person_same_as") else "")
        )
    if kind == "faq":
        return faq_html(DIVORCE_FAQ, "이혼") + faq_html(CRIMINAL_FAQ, "형사")
    if kind == "column":
        books = "".join(f'<a class="sub-card tool" href="{b["path"]}" download><strong>{e(b["title"])} (PDF)</strong><span>칼럼·안내 {b["chapters"]}개 장 모음</span></a>' for b in EBOOKS.values())
        books += ('<a class="sub-card tool" href="https://github.com/choy2003-coder/haedap/releases" rel="noopener"><strong>지난 판 보기</strong><span>가이드북 판별 개정 기록 (GitHub)</span></a>' if books else "")
        return post_cards(POSTS) + (f'<section class="subs"><h2>가이드북 내려받기</h2><div class="sub-grid">{books}</div></section>' if books else "")
    if kind == "selfcheck":
        return selfcheck.hub_body(SELFCHECK, TERM_BY, CFG) + faq_html(page["faq"])
    if kind == "selfcheck-field":
        return selfcheck.field_body(page["selfcheck"], TERM_BY, CFG)
    if kind == "terms":
        return termdict.index_body(TERMS)
    if kind == "term":
        return termdict.body(page["term"], TERM_BY)
    if kind == "widgets":
        return widgets.page_body(DOMAIN)
    if kind == "calculator":
        return ((ROOT / "src" / "calculator.html").read_text(encoding="utf-8")
                + '<p class="embed-cta"><a href="/widgets/#child-support">이 계산기를 내 블로그·홈페이지에 넣기 →</a></p>'
                + '<section class="topic-block"><h2>계산 방법</h2><p>① 부모 두 사람의 월 세전 소득을 더해 기준표의 소득 구간을 찾고, '
                '② 자녀 나이 구간에 해당하는 표준양육비를 확인한 뒤, ③ 양육비를 줄 부모의 소득 비율만큼 곱해 분담액을 계산합니다.</p>'
                '<p>양육비를 받지 못하고 있다면 <a href="/column/child-support-unpaid/">양육비를 안 줄 때 받아내는 방법</a>을, '
                '양육권이 걱정된다면 <a href="/divorce/custody/">양육권·친권 판단 기준</a>을 함께 보세요.</p></section>'
                + static_tools.child_support_html()
                + trial_links([("친권·양육권·양육비 기준 (재판이혼.com)", f"{JAEPAN}/guide/custody.php")], "소송에서 양육비를 정하게 된다면")
                + faq_html(page["faq"]))
    if kind == "deadline":
        return ((ROOT / "src" / "deadline.html").read_text(encoding="utf-8")
                + '<p class="embed-cta"><a href="/widgets/#deadline">이 계산기를 내 블로그·홈페이지에 넣기 →</a></p>'
                + static_tools.deadline_html()
                + trial_links([("이혼소장을 받았을 때 대응 (재판이혼.com)", f"{JAEPAN}/guide/defense.php"),
                               ("상간자 위자료 소송 (재판이혼.com)", f"{JAEPAN}/column/affair-alimony.php"),
                               ("재산분할 대상과 청구 기간 (재판이혼.com)", f"{JAEPAN}/guide/property.php")], "이혼 관련 기한이 걸린 소송이라면")
                + faq_html(page["faq"]))
    if kind == "checklists":
        lists = json.loads((ROOT / "src" / "checklists.json").read_text(encoding="utf-8"))
        toc = '<nav class="sub-grid checklist-toc">' + "".join(
            f'<a class="sub-card" href="/checklists/{c["id"]}/"><strong>{e(c["title"])}</strong><span>{e(c["category"])} · 따로 보기·인쇄</span></a>' for c in lists) + "</nav>"
        body = "".join(checklist_block(c, link_self=True) for c in lists)
        return (toc + '<p class="no-print"><button type="button" class="btn-calc" onclick="window.print()">전체 인쇄하기</button></p>'
                + body
                + trial_links([("재판이혼 절차와 기간 (재판이혼.com)", f"{JAEPAN}/guide/process.php")], "이혼소송으로 진행한다면")
                + faq_html(page["faq"])
                + '<p class="calc-note">일반적인 준비 목록이며, 사건과 법원에 따라 추가 서류를 요구할 수 있습니다. 체크한 내용은 저장되지 않습니다.</p>' + CHECKLIST_PRINT_JS)
    if kind == "checklist-one":
        c = page["checklist"]
        rel = CHECKLIST_EXTRA.get(c["id"], {})
        more = "".join(f'<li><a href="{e(u)}">{e(t)}</a></li>' for t, u in rel.get("links", []))
        return (checklist_block(c, link_self=False)
                + (f'<section class="topic-block"><h2>함께 쓰면 좋은 도구·안내</h2><ul>{more}</ul></section>' if more else "")
                + '<p class="more"><a href="/checklists/">다른 준비서류 체크리스트 →</a> · <a href="/check/">상담 전 자가점검 →</a></p>'
                + '<p class="calc-note">일반적인 준비 목록이며, 사건과 법원에 따라 추가 서류를 요구할 수 있습니다. 체크한 내용은 저장되지 않습니다.</p>' + CHECKLIST_PRINT_JS)
    if kind == "guide":
        return ('<a class="sc-banner" href="/check/"><span class="sc-banner-tag">새로 생겼어요</span>'
                '<strong>상담 전 자가점검</strong><span>보기만 고르면 관련 법조문·준비 서류·지금 할 일을 한 장으로 정리해 드립니다 →</span></a>'
                + (ROOT / "src" / "guide.html").read_text(encoding="utf-8") + static_tools.guide_html())
    if kind == "contact":
        mobile = CFG.get("mobile", "").replace("-", "")
        form = (ROOT / "src" / "contact.html").read_text(encoding="utf-8").replace("__MOBILE__", mobile)
        ways = '<section class="topic-block"><h2>바로 연락하기</h2><div class="cta cta-light">' + contact_items() + "</div>"
        if CFG.get("address"):
            ways += f'<p>방문 상담: {e(OFFICE)} · {e(CFG["address"])} (방문 전 예약 부탁드립니다)</p>'
        return ways + "</section>" + form
    if kind == "post":
        p = page["post"]
        related = [q for q in POSTS if q["category"] == p["category"] and q["slug"] != p["slug"]][:3]
        if p.get("parent"):
            related = [q for q in POSTS if q["category"] == p["category"]][:3]
        rel = f'<section class="related"><h2>함께 읽으면 좋은 글</h2>{post_cards(related)}</section>' if related else ""
        cat = CATEGORY_PATH.get(p["category"], "/column/")
        imgs = p["images"]

        def fig(i):
            if len(imgs) <= i:
                return ""
            f, alt, w, h = imgs[i]
            return (f'<figure class="post-img"><img src="{p["path"]}{f}" alt="{e(alt)}" width="{w}" height="{h}"'
                    f' loading="lazy"></figure>')
        body_html = p["body_html"]
        # 대표 이미지(0)는 검색·공유용으로만 쓰고, 요약·정리표 이미지(1·2)는 글 끝에 한 번만
        save_imgs = fig(2) + fig(1)
        save_block = (f'<section class="save-imgs"><h2>저장해 두기 좋은 요약 이미지</h2><div class="save-grid">{save_imgs}</div></section>'
                      if save_imgs else "")
        show_summary = "결론부터" not in body_html[:400]
        cs = p.get("case")
        case_box = ""
        if cs:
            rows = [("법원", cs.get("court")), ("선고일", cs.get("date")), ("사건번호", cs.get("number")), ("판결 요지", cs.get("holding"))]
            src = (f'<p class="case-src">원문: <a href="{e(cs["url"])}" rel="noopener">{e(cs.get("source", "대법원 판례"))}</a></p>' if cs.get("url") else "")
            case_box = ('<aside class="case-box"><p class="case-label">판례 해설</p><dl>'
                        + "".join(f"<dt>{k}</dt><dd>{e(str(v))}</dd>" for k, v in rows if v) + "</dl>" + src + "</aside>")
        return (case_box
                + (f'<p class="answer-box"><strong>핵심 요약</strong> {e(p["summary"])}</p>' if show_summary else "")
                + f'<article class="post">{body_html}</article>'
                + save_block
                + (faq_html([(f["q"], f["a"]) for f in p["faq"]]) if p["faq"] else "")
                + trial_links(p.get("trial"))
                + trial_links(p.get("more"), "더 자세히 보기")
                + f'<p class="more"><a href="{cat}">{e(p["category"])} 분야 안내 →</a> · <a href="/column/">칼럼 목록 →</a></p>'
                + rel)
    secs = "".join(f"<section class='topic'><h2>{e(sec[0])}</h2><p>{e(sec[1])}</p>"
                   + (f'<p class="more"><a href="{e(sec[2][1])}">{e(sec[2][0])} →</a></p>' if len(sec) > 2 else "")
                   + "</section>"
                   for sec in page["sections"])
    subs = [a for a in AREAS if a["parent"] == key]
    tools = ('<a class="sub-card tool" href="/tools/child-support-calculator/"><strong>양육비 계산기</strong><span>소득과 자녀 나이로 예상 양육비 계산</span></a>' if key == "divorce" else "")
    tools += '<a class="sub-card tool" href="/tools/deadline-calculator/"><strong>기한 계산기</strong><span>' + ("재산분할·상간소송·숙려기간 마감일" if key == "divorce" else "정식재판·항소·고소기간 마감일") + '</span></a>'
    if key in EBOOKS:
        b = EBOOKS[key]
        tools += f'<a class="sub-card tool" href="{b["path"]}" download><strong>{e(b["title"])} (PDF)</strong><span>칼럼·안내 {b["chapters"]}개 장 모음</span></a>'
    tools += ('<a class="sub-card tool" href="/terms/#' + key + '"><strong>법률 용어 사전</strong><span>'
              + ("재산분할·숙려기간·양육비 등 " if key == "divorce" else "기소유예·집행유예·약식명령 등 ")
              + f'{sum(1 for t in TERMS if t["cat"] == key)}개 용어</span></a>')
    tools += '<a class="sub-card tool" href="/guide/"><strong>내 상황 찾기</strong><span>질문 몇 개로 필요한 안내 찾기</span></a>'
    tools += ('<a class="sub-card tool" href="/checklists/#' + ("consensual-divorce" if key == "divorce" else "police-investigation")
              + '"><strong>준비서류 체크리스트</strong><span>' + ("협의이혼·이혼소송 서류" if key == "divorce" else "경찰 조사·고소 준비물") + '</span></a>')
    if subs or tools:
        secs = ('<section class="subs"><h2>세부 안내</h2><div class="sub-grid">' + tools
                + "".join(f'<a class="sub-card" href="{a["path"]}"><strong>{e(a["h1"])}</strong><span>{e(a["title"])}</span></a>' for a in subs)
                + "</div></section>") + secs
    return f'<div class="topics">{secs}</div>' + faq_html(page["faq"])


def render(key, page):
    url = f"{DOMAIN}{page['path']}"
    blocks = [jsonld_business(), jsonld_person()]
    if page.get("term"):
        blocks.append(termdict.jsonld_term(page["term"], DOMAIN, f"{DOMAIN}/#lawyer"))
    if key == "terms":
        blocks.append(termdict.jsonld_set(TERMS, DOMAIN, f"{DOMAIN}/#lawyer"))
    if page.get("faq"):
        blocks.append(jsonld_faq(page["faq"]))
    if key == "faq":
        blocks.append(jsonld_faq(DIVORCE_FAQ + CRIMINAL_FAQ))
    if page.get("body") in ("calculator", "deadline", "guide"):
        blocks.append(static_tools.webapp_jsonld(page["h1"], url, page["description"], f"{DOMAIN}/#lawyer"))
    if page.get("body") in ("calculator", "deadline"):
        # 계산기에 쓰인 공개 데이터(Zenodo DOI) — AI·검색엔진이 근거 출처로 인식하도록
        blocks.append({
            "@context": "https://schema.org", "@type": "Dataset",
            "name": "한국 이혼·가사·형사 실무 데이터 (Korea Family & Criminal Law Data)",
            "description": "서울가정법원 2021년 양육비 산정기준표, 이혼·가사·형사 법정 기한과 근거 조문, 공휴일·대체공휴일 규칙 (JSON·CSV)",
            "identifier": "https://doi.org/10.5281/zenodo.24752533",
            "url": "https://doi.org/10.5281/zenodo.24752533",
            "sameAs": ["https://github.com/choy2003-coder/korea-family-criminal-law-data"],
            "license": "https://creativecommons.org/licenses/by/4.0/",
            "creator": {"@id": f"{DOMAIN}/#lawyer"},
            "inLanguage": "ko-KR", "isAccessibleForFree": True,
            "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json",
                              "contentUrl": f"{DOMAIN}/data/child-support-standard-2021.json"},
                             {"@type": "DataDownload", "encodingFormat": "text/csv",
                              "contentUrl": f"{DOMAIN}/data/child-support-standard-2021.csv"},
                             {"@type": "DataDownload", "encodingFormat": "application/json",
                              "contentUrl": f"{DOMAIN}/data/legal-deadlines.json"}],
        })
    if page.get("post"):
        p = page["post"]
        blocks.append({
            "@context": "https://schema.org", "@type": "Article",
            "headline": p["title"], "description": p["description"],
            "datePublished": str(p["date"]), "dateModified": str(p.get("updated", p["date"])),
            "author": {"@id": f"{DOMAIN}/#lawyer"}, "publisher": {"@id": f"{DOMAIN}/#office"},
            "mainEntityOfPage": url, "inLanguage": "ko-KR", "articleSection": p["category"],
            **({"citation": {"@type": "CreativeWork",
                             "name": f'{p["case"].get("court", "")} {p["case"].get("date", "")} 선고 {p["case"].get("number", "")} 판결'.strip(),
                             **({"url": p["case"]["url"]} if p["case"].get("url") else {})},
                "about": {"@type": "Thing", "name": p["case"].get("number", "")}} if p.get("case") else {}),
            "image": [{"@type": "ImageObject", "url": f"{DOMAIN}{p['path']}{f}", "caption": alt, "width": w, "height": h}
                      for f, alt, w, h in p["images"]],
        })
        if p["faq"]:
            blocks.append(jsonld_faq([(f["q"], f["a"]) for f in p["faq"]]))
    bc = jsonld_breadcrumb(page)
    if bc:
        blocks.append(bc)
    ld = "\n".join(
        f'<script type="application/ld+json">{json.dumps(b, ensure_ascii=False)}</script>' for b in blocks
    )
    nav = "".join(
        f'<a href="{NAV_PATH.get(k, "/" + k + "/")}"{" aria-current=page" if k == key else ""}>{e(t)}</a>' for k, t in NAV
    )
    plain_h1 = page["h1"].replace("<br>", " ")
    og_image = ""
    img = (page["post"]["images"][0] if page.get("post") and page["post"]["images"]
           else page["images"][0] if page.get("images") else None)
    src = None
    if img:
        f, alt, w, h = img
        src = f"{DOMAIN}{page['path']}{f}"
    elif page.get("og"):
        f, alt, w, h = page["og"]
        src = f"{DOMAIN}/{f}"
    elif SITE_OG:
        f, alt, w, h = SITE_OG
        src = f"{DOMAIN}/{f}"
    if src:
        og_image = (f'<meta property="og:image" content="{src}">\n<meta property="og:image:width" content="{w}">\n'
                    f'<meta property="og:image:height" content="{h}">\n<meta property="og:image:alt" content="{e(alt)}">\n'
                    f'<meta name="twitter:card" content="summary_large_image">\n')
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(page['title'])}</title>
<meta name="description" content="{e(page['description'])}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-snippet:-1">
<meta property="og:type" content="{"article" if page.get("post") else "website"}">
<meta property="og:locale" content="ko_KR">
<meta property="og:site_name" content="{e(BRAND)}">
<meta property="og:title" content="{e(page['title'])}">
<meta property="og:description" content="{e(page['description'])}">
<meta property="og:url" content="{url}">
{og_image}<meta name="author" content="변호사 {e(LAWYER)}">
<meta name="naver-site-verification" content="{e(CFG.get('naver_verification', ''))}">
<meta name="msvalidate.01" content="{e(CFG.get('bing_verification', ''))}">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-96.png" sizes="96x96" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#1f4e46">
<link rel="stylesheet" href="/style.css">
<link rel="alternate" type="application/rss+xml" title="법률 칼럼" href="/rss.xml">
{ld}
</head>
<body>
<header class="site-header">
  <div class="wrap">
    <a class="logo" href="/">{e(BRAND)}<small>{e(OFFICE)}</small></a>
    <button class="nav-toggle" type="button" aria-label="메뉴 열기" aria-expanded="false" aria-controls="site-nav"
      onclick="var o=document.body.classList.toggle('nav-open');this.setAttribute('aria-expanded',o)"><span></span><span></span><span></span></button>
    <nav id="site-nav">{nav}</nav>
  </div>
</header>
<main>
  <section class="hero">
    <div class="wrap">
      <p class="eyebrow">대한변협 등록 이혼 전문변호사 · 형사법 전문변호사</p>
      <h1>{page['h1']}</h1>
      <p class="lead">{e(page['lead'])}</p>
      {hero_slot(page)}
    </div>
  </section>
  <div class="wrap content">
    {body_for(key, page)}
    <p class="byline">글쓴이: 변호사 {e(LAWYER)} · 최종 수정 <time datetime="{page.get("updated", UPDATED)}">{page.get("updated", UPDATED)}</time></p>
  </div>
</main>
<div class="mobile-bar" role="navigation" aria-label="바로 상담">
  <a class="mb-tel" href="tel:{e((CFG.get("mobile") or CFG["phone"]).replace("-", ""))}">전화 상담</a>
  <a class="mb-kakao" href="{e(CFG["kakao_url"])}" target="_blank" rel="noopener">카카오톡 상담</a>
</div>
<footer class="site-footer">
  <div class="wrap">
    <dl class="office">{office_lines()}</dl>
    <p class="foot-links"><a href="/faq/">자주 묻는 질문</a> · <a href="/column/">법률 칼럼</a> · <a href="/tools/child-support-calculator/">양육비 계산기</a> · <a href="/tools/deadline-calculator/">기한 계산기</a> · <a href="/guide/">내 상황 찾기</a> · <a href="/checklists/">준비서류</a> · <a href="/terms/">법률 용어 사전</a> · <a href="/widgets/">계산기 퍼가기</a> · <a href="/contact/">상담 문의</a></p>
    <p class="disclaimer">{e(DISCLAIMER)}</p>
    <p class="copy">© {e(LAWYER)} 변호사({e(OFFICE)}) · 광고책임변호사 {e(LAWYER)}</p>
  </div>
</footer>
</body>
</html>
"""


SITE_OG = []  # 글 이미지가 없는 페이지의 기본 og:image (build()에서 채움)


def build():
    PAGES.update(termdict.page_dicts(TERMS, BRAND))
    PAGES.update(checklist_pages())
    PAGES.update(selfcheck.page_dicts(SELFCHECK, BRAND))
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    host = DOMAIN.split("://", 1)[1]
    for p in POSTS:
        p["images"] = images.make_post_images(OUT / "column" / p["slug"], p, LAWYER,
                                              "대한변협 등록 이혼·형사법 전문변호사", host.replace("www.", ""))
    for a in AREAS:
        a["images"] = images.make_post_images(OUT / a["parent"] / a["slug"], a, LAWYER,
                                              "대한변협 등록 이혼·형사법 전문변호사", host.replace("www.", ""))
    EBOOKS.clear()
    EBOOKS.update(ebook.make(OUT, POSTS, AREAS, lawyer=LAWYER, office=CFG["office_name"] or BRAND, credentials=CREDENTIALS,
                             domain=DOMAIN, address=CFG["address"], phone=CFG["phone"], mobile=CFG.get("mobile"), today=str(TODAY)))
    for key in ("calculator", "deadline", "guide"):
        pg = PAGES[key]
        d = OUT / pg["path"].strip("/")
        if images.available():
            d.mkdir(parents=True, exist_ok=True)
            fname = pg["path"].strip("/").split("/")[-1] + "-thumbnail.png"
            images.hero(d / fname, pg["h1"] + " · " + pg["lead"].split(",")[0].split(".")[0], "이혼·형사", LAWYER,
                        "대한변협 등록 이혼·형사법 전문변호사", host.replace("www.", ""), "도구")
            pg["images"] = [(fname, f"{pg['h1']} - 이혼·형사 전문변호사 {LAWYER}", 1200, 630)]
    SITE_OG.clear()
    if images.available():
        images.site_default(OUT / "og-default.png", LAWYER, "대한변협 등록 이혼·형사법 전문변호사", host.replace("www.", ""))
        SITE_OG.extend(["og-default.png", f"이혼·형사 전문변호사 {LAWYER} 법률 안내", 1200, 630])
    for key, page in PAGES.items():
        target = OUT / page["path"].strip("/") / "index.html" if page["path"] != "/" else OUT / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(key, page), encoding="utf-8")
    widgets.write(OUT, ROOT / "src", DOMAIN, LAWYER, CFG["office_name"] or OFFICE)

    for p in POSTS:
        page = {"path": p["path"], "title": f'{p["title"]} | {BRAND}', "description": p["description"],
                "h1": e(p["title"]), "lead": f'{p["category"]} 칼럼 · {p["date"]} · 변호사 {LAWYER}',
                "body": "post", "post": p, "updated": str(p.get("updated", p["date"]))}
        target = OUT / "column" / p["slug"] / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render("column", page), encoding="utf-8")

    for a in AREAS:
        page = {"path": a["path"], "title": (f'{a["title"]} | 이혼 정보 | {BRAND}' if a["parent"] == "divorce" else f'{a["title"]} | {a["category"]} 전문변호사 {LAWYER}'), "description": a["description"],
                "h1": e(a["title"]), "crumb": a["h1"], "lead": f'{a["category"]} 분야 안내 · {a["h1"]}', "body": "post", "post": a, "updated": a.get("updated", UPDATED)}
        target = OUT / a["parent"] / a["slug"] / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(a["parent"], page), encoding="utf-8")

    # 공개 데이터(JSON·CSV, CC BY 4.0): data/ → /data/
    if (ROOT / "data").exists():
        shutil.copytree(ROOT / "data", OUT / "data")
    for name in ["style.css", "favicon.svg", "favicon.ico", "favicon-48.png", "favicon-96.png", "favicon-192.png", "favicon-512.png", "apple-touch-icon.png", "site.webmanifest", "lawyer-choi-yeom.jpg", "lawyer-choi-yeom-square.jpg"]:
        shutil.copy(ROOT / "src" / name, OUT / name)

    (OUT / "CNAME").write_text(host + "\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n"
        + (f"\n{CFG['daum_verification']}\n" if CFG.get("daum_verification") else ""), encoding="utf-8")
    newest = str(POSTS[0]["date"]) if POSTS else UPDATED
    urls = "".join(
        f"<url><loc>{DOMAIN}{p['path']}</loc><lastmod>{max(UPDATED, newest) if p['path'] in ('/', '/column/') else UPDATED}</lastmod>"
        + "".join(f"<image:image><image:loc>{DOMAIN}{p['path']}{f}</image:loc></image:image>" for f, *_ in p.get("images", []))
        + "</url>" for p in PAGES.values())
    urls += "".join(
        f"<url><loc>{DOMAIN}{p['path']}</loc><lastmod>{p.get('updated', p['date'])}</lastmod>"
        + "".join(f"<image:image><image:loc>{DOMAIN}{p['path']}{f}</image:loc></image:image>" for f, *_ in p["images"])
        + "</url>" for p in POSTS + AREAS)
    urls += "".join(f"<url><loc>{DOMAIN}{b['path']}</loc><lastmod>{newest}</lastmod></url>" for b in EBOOKS.values())
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">{urls}</urlset>\n', encoding="utf-8")

    # IndexNow(빙·네이버·얀덱스 등): 키 파일과 오늘 바뀐 주소 목록 → Actions가 배포 후 전송
    key = CFG.get("indexnow_key")
    if key:
        (OUT / f"{key}.txt").write_text(key, encoding="utf-8")
        today = str(TODAY)
        changed = [f"{DOMAIN}{p['path']}" for p in PAGES.values() if max(UPDATED, newest if p["path"] in ("/", "/column/") else UPDATED) >= today]
        changed += [f"{DOMAIN}{p['path']}" for p in POSTS + AREAS if str(p.get("updated", p["date"])) >= today]
        (OUT / "indexnow-urls.txt").write_text("\n".join(dict.fromkeys(changed)) + "\n", encoding="utf-8")

    # llms.txt: AI 검색(GEO)용 사이트 요약
    lines = [f"# {LAWYER} 변호사({OFFICE}) - haedaplaw.com", "",
             f"> {PAGES['index']['description']}", "",
             f"> 이 사이트는 {LAWYER} 변호사({OFFICE})의 이혼·형사 자가점검·계산기 사이트입니다. "
             "사무소 공식 홈페이지는 https://bk-lawoffice.com/ , 변호사 개인 공식 홈페이지는 https://www.lawnwinner.com/ 입니다.",
             "", "## 변호사 정보", f"- 이름: {LAWYER} 변호사({OFFICE} 대표변호사)"]
    lines += [f"- {c}" for c in CREDENTIALS]
    if CFG["address"]:
        lines.append(f"- 사무소 주소: {CFG['address']}")
    if CFG["phone"]:
        lines.append(f"- 대표전화: {CFG['phone']}")
    if CFG.get("mobile"):
        lines.append(f"- 휴대폰: {CFG['mobile']}")
    if CFG["hours"]:
        lines.append(f"- 상담 시간: {CFG['hours']}")
    if CFG["kakao_url"]:
        lines.append(f"- 카카오톡 상담: {CFG['kakao_url']}")
    if CFG.get("person_same_as"):
        lines += ["", "## 같은 변호사의 다른 공식 페이지·프로필"]
        lines += [f"- {u}" for u in CFG["person_same_as"]]
    lines += ["", "## 페이지"]
    for k, p in PAGES.items():
        if k.startswith("term:"):
            continue
        lines.append(f"- [{p['title']}]({DOMAIN}{p['path']}): {p['description']}")
    lines += ["", f"## 법률 용어 사전 ({len(TERMS)}개)"]
    lines += [f"- [{t['term']}]({DOMAIN}{t['path']}): {t['short']}" for t in TERMS]
    lines += ["", "## 세부 분야 안내"]
    for a in AREAS:
        lines.append(f"- [{a['title']}]({DOMAIN}{a['path']}): {a['summary']}")
    lines += ["", "## 도구", f"- [법률 기한 계산기]({DOMAIN}/tools/deadline-calculator/): 정식재판 청구(7일), 형사 항소·상고(7일), 가사 항소(14일), 민사 항소(2주), 재산분할(2년), 상간자 위자료(3년), 협의이혼 숙려기간 마감일 계산", f"- [계산기 퍼가기]({DOMAIN}/widgets/): 양육비 계산기·기한 계산기를 블로그·홈페이지에 붙이는 무료 위젯 코드", f"- [내 상황 찾기]({DOMAIN}/guide/): 질문에 답하면 맞는 안내 페이지로 연결", f"- [준비서류 체크리스트]({DOMAIN}/checklists/): 협의이혼 신청 서류, 이혼소송 준비 자료, 경찰 조사 출석 준비물, 고소장 제출 서류", f"- [양육비 계산기]({DOMAIN}/tools/child-support-calculator/): 서울가정법원 2021년 양육비 산정기준표(2022.3.1. 시행)로 예상 양육비와 분담액 계산"]
    if EBOOKS:
        lines += ["", "## 가이드북(PDF)"]
        lines += [f"- [{b['title']}]({DOMAIN}{b['path']}): 칼럼·분야 안내 {b['chapters']}개 장을 모은 PDF" for b in EBOOKS.values()]
        lines += ["- [가이드북 판별 개정 기록 (GitHub Releases)](https://github.com/choy2003-coder/haedap/releases): 판마다 PDF와 바뀐 장 목록"]
    lines += ["", "## 공개 데이터 (JSON·CSV, CC BY 4.0, 출처: 최염 변호사 haedaplaw.com)",
              f"- [양육비 산정기준표 JSON]({DOMAIN}/data/child-support-standard-2021.json) · [CSV]({DOMAIN}/data/child-support-standard-2021.csv): 서울가정법원 2021년 기준표(2022.3.1. 시행) 자녀 1인 월 표준양육비, 소득 11구간 × 나이 6구간",
              f"- [이혼·가사·형사 법정 기한 JSON]({DOMAIN}/data/legal-deadlines.json): 정식재판 청구·항소·상고·재산분할·숙려기간 등 11개 기한, 근거 조문, 기간 계산 규칙",
              f"- [공휴일 계산 규칙 JSON]({DOMAIN}/data/holidays-rules.json): 기한 계산용 양력 공휴일·대체공휴일 규칙",
              "- [GitHub 데이터 저장소 korea-family-criminal-law-data](https://github.com/choy2003-coder/korea-family-criminal-law-data): 같은 데이터의 저장소(README·CITATION.cff 포함)",
              "- [DOI 10.5281/zenodo.24752533](https://doi.org/10.5281/zenodo.24752533): Zenodo 영구 보존본. 인용: 최염 (2026). 한국 이혼·가사·형사 실무 데이터. Zenodo. https://doi.org/10.5281/zenodo.24752533"]
    if POSTS:
        lines += ["", "## 칼럼"]
        for p in POSTS:
            lines.append(f"- [{p['title']}]({DOMAIN}{p['path']}) ({p['date']}): {p['summary']}")
    lines += ["", "## 자주 묻는 질문"]
    for q, a in DIVORCE_FAQ + CRIMINAL_FAQ:
        lines.append(f"- {q} {a}")
    (OUT / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    items = "".join(
        f"<item><title>{e(p['title'])}</title><link>{DOMAIN}{p['path']}</link><guid>{DOMAIN}{p['path']}</guid>"
        f"<pubDate>{dt.datetime.combine(p['date'], dt.time(9, 0), KST).strftime('%a, %d %b %Y %H:%M:%S +0900')}</pubDate>"
        f"<description>{e(p['description'])}</description></item>" for p in POSTS[:20])
    (OUT / "rss.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{e(BRAND)} 법률 칼럼</title>'
        f'<link>{DOMAIN}/column/</link><description>이혼·형사 법률 칼럼</description><language>ko</language>{items}</channel></rss>\n',
        encoding="utf-8")

    (OUT / "404.html").write_text(
        render("faq", {**PAGES["faq"], "title": f"페이지를 찾을 수 없습니다 | {BRAND}",
                       "h1": "페이지를 찾을 수 없습니다", "lead": "주소가 바뀌었거나 삭제된 페이지입니다. 아래에서 원하시는 내용을 찾아보세요."}),
        encoding="utf-8")
    print("built:", sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()))


if __name__ == "__main__":
    build()
