"""빅토리아 3 현지화에서 함께 읽어 볼 문구를 찾는다. 파일은 읽기만 한다."""

import argparse
from collections import defaultdict
from pathlib import Path
import re
import sys


# 대사 뒤의 #bold …#!와 #!는 주석이 아니다.
ENTRY = re.compile(r'^\s*([\w.-]+):\d*\s*"(.*?)(?<!\\)"\s*(?:#(?!!|\S+\s.*#!).*)?$')
MARKUP = re.compile(r"@\w+!|#!|#[\w;:.,|-]+")
SUBSTITUTION = re.compile(
    r"(?:(?<!\\)\[[^\]]*\]|\$[^$]+\$)(?:\([은이을와으]\)[는가를과로]|[이가은는을를와과의에](?=\s))?"
)
# 언어마다 (첫머리·맺음 길이, 본문에서 찾을 연속 어절 또는 글자 수)
LENGTHS = {"korean": (2, 3), "english": (2, 3), "simp_chinese": (4, 6)}
FIELDS = {
    "제목": r"t|mt|title|ta|tb",
    "설명": r"d|md|desc",
    "플레이버": r"f|mf|flavor",
}


def selector(patterns):
    return [re.compile(p[3:] if p.startswith("re:") else "^" + re.escape(p)) for p in patterns]


def read_entries(paths, language, patterns, draft=False):
    entries, sources = {}, {}
    for path in paths:
        active = True  # 머리줄 없는 초안은 지정한 언어로 읽는다.
        for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            line = line.strip()
            if header := re.fullmatch(r"l_(\w+):\s*(?:#.*)?", line):
                active = header[1] == language
                continue
            if not active or not line or line.startswith("#"):
                continue
            key = line.partition(":")[0]
            if patterns and not any(p.search(key) for p in patterns):
                continue
            if not (entry := ENTRY.fullmatch(line)):
                if draft:
                    raise ValueError(f"{path}:{number}에서 {key} 줄을 읽을 수 없습니다. 키와 따옴표를 확인하세요.")
                continue
            if draft:
                origin = sources.setdefault(key, f"{path}:{number}")
                if key in entries and entries[key] != entry[2]:
                    raise ValueError(f"{key} 값이 다릅니다. {origin}, {path}:{number}")
            entries[key] = entry[2]
    return entries


def classify(key):
    """글 ID, 비교할 자리, 한 창 안의 칸. 조건에 따른 변형은 같은 칸에 둔다."""
    if event := re.fullmatch(r"(.+?\.\d+)\.(.+)", key):
        item, suffix = event.groups()
        if re.search(r"(?:^|[._])(?:tt[a-z0-9]?|tooltip)$", suffix):
            return item, "툴팁", None
        for field, names in FIELDS.items():
            if re.fullmatch(rf"(?:{names})\d*(?:[._].*)?", suffix):
                return item, field, field
        option = re.fullmatch(r"(o\d+|o?[a-z]|zz)\d*(?:[._].*)?", suffix)
        return item, "선택지", option[1] if option else suffix.partition(".")[0]
    # 막대 ID 중간의 progress를 저널의 진행 문구로 자르지 않는다.
    if widget := re.search(r"(?:^|_)(progress_bar|button)(?:_|$)", key):
        part = re.search(r"_(second_desc|short_desc|desc|name)\d*(?:[._].*)?$", key)
        field = "막대" if widget[1] == "progress_bar" else "버튼"
        if part:
            return key[:part.start()], f"{field} {part[1]}", None
        return key, f"{field} name", None
    if journal := re.fullmatch(r"(.+)_(reason|status|goal|progress|lobby)\d*(?:[._].*)?", key):
        return journal[1], journal[2], None
    if part := re.search(r"_(conclusion_desc|desc)\d*(?:[._].*)?$", key):
        return key[:part.start()], part[1], None
    return key, "기타", None


def features(value, language):
    text = MARKUP.sub("", value.replace(r"\n", "\n"))
    text = SUBSTITUTION.sub(" ", text).strip().casefold()
    pattern = r"[^\W_]" if language == "simp_chinese" else r"[^\W_]+(?:['’][^\W_]+)*"
    words = tuple(re.findall(pattern, text))
    edge, width = LENGTHS[language]
    if 0 < len(words) < edge:
        yield "전체", words, 0
    if len(words) >= edge:
        yield "첫머리", words[:edge], 0
        yield "맺음", words[-edge:], 0
    for i in range(len(words) - width + 1):
        yield "문구", words[i:i + width], i
    paragraphs = len(re.split(r"\n\s*\n", text))
    sentences = len(re.findall(r"[.!?。！？…]+", text))
    if len(words) >= width and (paragraphs > 1 or sentences > 1):
        yield "전개", (f"{paragraphs}문단, 약 {sentences}문장",), 0


def compare(targets, neighbors, excluded, language):
    # 같은 문구가 여러 분기에 있어도 해당 글에서 키 하나만 대표로 보인다.
    groups = defaultdict(dict)
    for key, value in {**targets, **neighbors}.items():
        if any(p.search(key) for p in excluded):
            continue
        item, field, slot = classify(key)
        for kind, phrase, start in features(value, language):
            if kind != "전개" or field in ("설명", "플레이버", "reason"):
                groups[field, kind, phrase].setdefault(item, (key, start))
            if slot and field != "제목" and kind != "전개":
                groups[f"{item} 안", kind, phrase].setdefault(slot, (key, start))

    found = {}
    for (field, kind, phrase), matches in groups.items():
        if len(matches) < (3 if kind == "전개" else 2):
            continue
        keys, starts = zip(*matches.values())
        if targets.keys().isdisjoint(keys):
            continue
        # 모든 글에서 한 칸씩 이어지는 구절만 합친다.
        if kind == "문구":
            previous = found.pop((field, kind, keys, tuple(i - 1 for i in starts)), None)
            if previous:
                phrase = previous + phrase[-1:]
        found[field, kind, keys, starts] = phrase
    join = ("" if language == "simp_chinese" else " ").join
    for (field, kind, keys, _), phrase in found.items():
        print(f"[{field} · {kind}] {join(phrase)}    {', '.join(keys)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=LENGTHS)
    parser.add_argument("keys", nargs="*", help="키 앞부분 또는 re:정규식 (여러 개 가능)")
    parser.add_argument("--draft", type=Path, action="append", help="대상 초안 YML (반복 가능)")
    parser.add_argument("--neighbor", action="append", help="견줄 기존 키 앞부분 또는 re:정규식 (반복 가능)")
    parser.add_argument("--exclude", action="append", default=[], help="뺄 키 앞부분 또는 re:정규식 (반복 가능)")
    args = parser.parse_intermixed_args()
    if not args.keys and not args.draft:
        parser.error("대상 키 앞부분, re:정규식 또는 --draft 파일이 필요합니다.")
    folder = Path("localization") / args.language
    try:
        excluded = selector(args.exclude)
        paths = args.draft or sorted(folder.rglob("*.yml"))
        targets = read_entries(paths, args.language, selector(args.keys), draft=bool(args.draft))
        if not targets:
            parser.error("대상 키가 없습니다. 언어, 경로와 키를 확인하세요.")
        neighbors = {}
        if args.neighbor:
            existing = read_entries(sorted(folder.rglob("*.yml")), args.language, selector(args.neighbor))
            neighbors = {k: v for k, v in existing.items() if k not in targets}
            if not neighbors:
                parser.error("대상과 다른 이웃 키를 찾지 못했습니다.")
    except (OSError, ValueError, re.error) as error:
        parser.error(str(error))
    compare(targets, neighbors, excluded, args.language)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main()
