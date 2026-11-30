"""광고 규정 자동 점검: 금지·주의 표현이 있으면 실패(exit 1)하고 게시를 막습니다.

변호사법·대한변협 광고규정·법무부 징계 사례(2026.7)를 바탕으로 한 1차 필터입니다.
통과했다고 규정 위반이 아니라는 뜻은 아니므로, 애매한 표현은 쓰지 않습니다.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent

BANNED = [
    (r"승소\s*(율|률|보장|확률|가능성\s*\d)", "승소율·승소 가능성 수치 표시"),
    (r"무조건", "결과 장담"),
    (r"\d+\s*%\s*(승소|성공|무죄|감형|합의)", "결과 수치 장담"),
    (r"(성공률|무죄율|합의율)", "결과 수치 표시"),
    (r"(반드시|확실히|틀림없이)\s*(이깁|이길|승소|무죄|석방|집행유예|감형)", "결과 장담"),
    (r"(보장합니다|보장해\s*드립)", "결과 보장"),
    (r"(최고의?|최상의?|최강|넘버원|no\.?\s*1|1위|1등|일등)", "근거 없는 최상급·순위"),
    (r"(최저가|최저\s*수임료|무료\s*(상담|수임|선임|변론)|수임료\s*0원|착수금\s*0원|염가)", "무료·염가 표방"),
    (r"(전관|전관예우|판사\s*출신이라|검사\s*출신이라|인맥)", "전관·연고 암시"),
    (r"(형량\s*예측|결과\s*예측\s*서비스|판결\s*예측)", "결과 예측 서비스 표방"),
    (r"AI(가|로)\s*(사건|판결|결과)를?\s*(분석|예측)", "인증 없는 AI 활용 광고"),
]


def visible_text(path: Path) -> str:
    t = path.read_text(encoding="utf-8")
    if path.suffix == ".html":
        t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S)
        t = re.sub(r"<[^>]+>", " ", t)
    return t


def main() -> int:
    targets = list((ROOT / "posts").glob("*.md"))
    if (ROOT / "docs").exists():
        targets += list((ROOT / "docs").rglob("*.html"))
    problems = []
    for f in targets:
        text = visible_text(f)
        for pat, why in BANNED:
            for m in re.finditer(pat, text, flags=re.I):
                s = max(0, m.start() - 20)
                problems.append(f"{f.relative_to(ROOT)}: '{m.group(0)}' ({why}) … {text[s:m.end() + 20].strip()!r}")
    for f in (ROOT / "posts").glob("*.md"):
        parts = f.read_text(encoding="utf-8").split("---", 2)
        if len(parts) < 3:
            problems.append(f"{f.name}: --- 로 감싼 머리말이 없습니다")
            continue
        head = parts[1]
        for key in ("title:", "slug:", "date:", "category:", "description:", "summary:"):
            if key not in head:
                problems.append(f"{f.name}: 머리말에 {key} 가 없습니다")
    if problems:
        print("광고 규정 점검 실패:\n" + "\n".join(problems))
        return 1
    print(f"광고 규정 점검 통과 ({len(targets)}개 파일)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
