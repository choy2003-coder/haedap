"""칼럼 이미지 자동 생성 (네이버 통합검색·이미지검색, 공유 썸네일용).

글 하나마다 3장을 만듭니다.
  1) 대표 썸네일 1200x630  → 글 맨 위, og:image
  2) 핵심 요약 카드 1080x1080
  3) 요약표 인포그래픽 (본문 첫 번째 표로 그림)
한글 글꼴(Noto Sans CJK)이 없으면 조용히 건너뜁니다.
"""
import re
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # Pillow 없으면 이미지 없이 빌드
    Image = None

FONT_DIR = Path("/usr/share/fonts/opentype/noto")
KR = 1  # .ttc 안에서 한국어(KR) 글꼴 순서

GREEN = (31, 78, 70)
DARK = (17, 32, 29)
GOLD = (176, 141, 87)
CREAM = (245, 246, 244)
WHITE = (255, 255, 255)
INK = (27, 36, 48)
MUTED = (91, 101, 115)
LINE = (227, 230, 234)


FALLBACK = {"Black": "Bold", "Medium": "Regular", "DemiLight": "Regular", "Light": "Regular"}


def _font(weight, size):
    # 우분투 fonts-noto-cjk 패키지에는 Regular·Bold만 있어 나머지는 대체
    path = FONT_DIR / f"NotoSansCJK-{weight}.ttc"
    if not path.exists():
        path = FONT_DIR / f"NotoSansCJK-{FALLBACK.get(weight, 'Regular')}.ttc"
    return ImageFont.truetype(str(path), size, index=KR)


def available():
    return Image is not None and (FONT_DIR / "NotoSansCJK-Bold.ttc").exists()


def _wrap(draw, text, font, width):
    """한글은 글자 단위로, 가능하면 띄어쓰기에서 줄을 바꿉니다."""
    lines, line = [], ""
    for word in text.split(" "):
        trial = (line + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            line = trial
            continue
        if line:
            lines.append(line)
        line = ""
        for ch in word:  # 한 단어가 너무 길면 글자 단위로
            if draw.textlength(line + ch, font=font) > width:
                lines.append(line)
                line = ch
            else:
                line += ch
    if line:
        lines.append(line)
    return lines


def _text_block(draw, xy, text, font, width, fill, gap=1.45, max_lines=None):
    x, y = xy
    lines = _wrap(draw, text, font, width)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(" .,") + "…"
    step = int(font.size * gap)
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += step
    return y


def _footer(draw, w, h, lawyer, brand_line, domain):
    draw.rectangle([0, h - 84, w, h], fill=DARK)
    draw.text((60, h - 60), f"변호사 {lawyer}", font=_font("Bold", 28), fill=WHITE)
    draw.text((60 + 190, h - 56), brand_line, font=_font("Regular", 22), fill=(201, 210, 207))
    f = _font("Medium", 22)
    draw.text((w - 60 - draw.textlength(domain, font=f), h - 56), domain, font=f, fill=(217, 196, 159))


def hero(path, title, category, lawyer, brand_line, domain, label="칼럼"):
    w, h = 1200, 630
    im = Image.new("RGB", (w, h), GREEN)
    d = ImageDraw.Draw(im)
    d.rectangle([60, 70, 60 + 8, 70 + 40], fill=GOLD)
    d.text((84, 66), f"{category} {label}", font=_font("Bold", 30), fill=(217, 196, 159))
    _text_block(d, (60, 150), title, _font("Bold", 62), w - 120, WHITE, gap=1.32, max_lines=4)
    _footer(d, w, h, lawyer, brand_line, domain)
    im.save(path, "PNG", optimize=True)


def site_default(path, lawyer, brand_line, domain):
    """사이트 기본 공유 이미지 1200x630 (글 이미지가 없는 첫 화면·안내 페이지의 og:image)."""
    w, h = 1200, 630
    im = Image.new("RGB", (w, h), GREEN)
    d = ImageDraw.Draw(im)
    d.rectangle([60, 70, 60 + 8, 70 + 40], fill=GOLD)
    d.text((84, 66), "이혼 · 형사 법률 안내", font=_font("Bold", 30), fill=(217, 196, 159))
    _text_block(d, (60, 150), "이혼과 형사 사건, 처음부터 끝까지 함께합니다", _font("Bold", 62), w - 120, WHITE,
                gap=1.32, max_lines=3)
    d.text((60, 390), "BK법률사무소 · 02-584-7977", font=_font("Medium", 32), fill=(201, 210, 207))
    _footer(d, w, h, lawyer, brand_line, domain)
    im.save(path, "PNG", optimize=True)


def summary_card(path, title, summary, questions, lawyer, brand_line, domain):
    w, h = 1080, 1080
    im = Image.new("RGB", (w, h), CREAM)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 230], fill=GREEN)
    d.text((60, 52), "핵심 요약", font=_font("Bold", 34), fill=(217, 196, 159))
    _text_block(d, (60, 108), title, _font("Bold", 40), w - 120, WHITE, gap=1.3, max_lines=2)
    y = _text_block(d, (60, 280), summary, _font("Medium", 36), w - 120, INK, gap=1.6, max_lines=8)
    if questions:
        y += 30
        d.line([60, y, w - 60, y], fill=LINE, width=2)
        y += 30
        d.text((60, y), "자주 묻는 질문", font=_font("Bold", 30), fill=GREEN)
        y += 56
        for q in questions[:3]:
            if y > h - 170:
                break
            d.text((60, y), "Q", font=_font("Black", 30), fill=GOLD)
            y = _text_block(d, (104, y), q, _font("Regular", 30), w - 164, INK, gap=1.45, max_lines=2) + 14
    _footer(d, w, h, lawyer, brand_line, domain)
    im.save(path, "PNG", optimize=True)


def first_table(md):
    """본문 마크다운에서 첫 번째 표를 [(칸, 칸, ...), ...] 로 꺼냅니다. 첫 줄은 머리글."""
    rows = []
    for line in md.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip().replace("**", "") for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                continue
            rows.append(cells)
        elif rows:
            break
    return rows if len(rows) >= 3 else []


def table_card(path, title, rows, lawyer, brand_line, domain):
    head, body = rows[0], rows[1:9]
    w = 1080
    row_h = 128
    h = 250 + row_h * len(body) + 120
    im = Image.new("RGB", (w, h), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 200], fill=GREEN)
    d.text((60, 44), "한눈에 보기", font=_font("Bold", 30), fill=(217, 196, 159))
    _text_block(d, (60, 94), title, _font("Bold", 38), w - 120, WHITE, gap=1.3, max_lines=2)
    y = 240
    numbered = head and head[0] in ("단계", "순서", "번호")
    for i, r in enumerate(body, 1):
        d.rounded_rectangle([60, y, w - 60, y + row_h - 18], radius=18, fill=CREAM)
        d.ellipse([84, y + 26, 84 + 58, y + 26 + 58], fill=GREEN)
        num = r[0] if numbered else str(i)
        f = _font("Bold", 30)
        d.text((84 + 29 - d.textlength(num, font=f) / 2, y + 34), num, font=f, fill=WHITE)
        cells = r[1:] if numbered else r
        main = cells[0] if cells else ""
        sub = " · ".join(cells[1:]) if len(cells) > 1 else ""
        _text_block(d, (170, y + 18), main, _font("Bold", 32), w - 270, INK, gap=1.3, max_lines=1)
        if sub:
            _text_block(d, (170, y + 64), sub, _font("Regular", 26), w - 270, MUTED, gap=1.3, max_lines=1)
        y += row_h
    _footer(d, w, h, lawyer, brand_line, domain)
    im.save(path, "PNG", optimize=True)


def make_post_images(out_dir, post, lawyer, brand_line, domain_host):
    """글 폴더에 이미지를 만들고 [(파일명, alt, 가로, 세로)] 를 돌려줍니다."""
    if not available():
        return []
    out_dir.mkdir(parents=True, exist_ok=True)
    slug, title, cat = post["slug"], post["title"], post["category"]
    made = []
    f1 = f"{slug}-thumbnail.png"
    hero(out_dir / f1, title, cat, lawyer, brand_line, domain_host, "분야 안내" if post.get("parent") else "칼럼")
    made.append((f1, f"{title} - {cat} 전문변호사 {lawyer} {'안내' if post.get('parent') else '칼럼'} 대표 이미지", 1200, 630))
    f2 = f"{slug}-summary.png"
    summary_card(out_dir / f2, title, post["summary"], [q["q"] for q in post.get("faq", [])],
                 lawyer, brand_line, domain_host)
    made.append((f2, f"{title} 핵심 요약과 자주 묻는 질문", 1080, 1080))
    rows = first_table(post.get("body_md", ""))
    if rows:
        f3 = f"{slug}-infographic.png"
        table_card(out_dir / f3, title, rows, lawyer, brand_line, domain_host)
        with Image.open(out_dir / f3) as im:
            made.append((f3, f"{title} 한눈에 보는 정리표", im.width, im.height))
    return made
