"""skills/ 아래 스킬을 Claude Code와 Codex가 자동으로 찾게 하는 안내 파일을 만든다.

저장소 뿌리에서 `python skills/sync_stubs.py`로 실행한다. 스킬을 추가·삭제하거나
이름과 description을 바꿨을 때 다시 실행한다. `--check`는 쓰지 않고 차이만 알린다.
BODY나 MARK를 바꾸면 예전 안내 파일을 알아보지 못해 멈춘다. 그때는 예전 안내 파일을 먼저 지운다.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGETS = (".claude/skills", ".agents/skills")
MARK = "<!-- skills/sync_stubs.py가 만든 파일 -->"
BODY = """{head}
{mark}

이 파일은 안내용이다. 원본은 저장소 뿌리의 `skills/{name}/SKILL.md`다.

1. 원본을 끝까지 읽고 그대로 따른다.
2. 원본의 `references/`, `scripts/`, `../` 상대 경로는 `skills/{name}/`을 기준으로 연다.
3. 내용을 고칠 때는 원본만 고친다.
"""


def stubs():
    for source in sorted((ROOT / "skills").glob("*/SKILL.md")):
        name = source.parent.name
        text = source.read_text(encoding="utf-8-sig")
        head = re.match(r"---\n.*?\n---\n", text, re.S)
        if not head or not re.search(rf"^name: {re.escape(name)}$", head[0], re.M):
            sys.exit(f"name이 폴더와 다르거나 머리말이 없습니다. {source}")
        yield name, BODY.format(head=head[0], mark=MARK, name=name)


def is_stub(path):
    """머리말을 뺀 본문 전체가 양식과 같은 파일만 이 스크립트가 만든 것으로 본다."""
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    head, line, _ = text.partition("\n---\n")
    return text == BODY.format(head=head + line, mark=MARK, name=path.parent.name)


def main():
    check = "--check" in sys.argv[1:]
    wanted = {ROOT / t / name / "SKILL.md": text for name, text in stubs() for t in TARGETS}
    # 직접 만든 스킬이나, 링크를 거쳐 보이는 원본을 덮어쓰지 않는다.
    foreign = [path for path in wanted if path.exists() and not is_stub(path)]
    if foreign:
        sys.exit("안내 파일이 아닌 파일이 있어 멈춥니다. 아무것도 쓰지 않았습니다.\n" + "\n".join(map(str, foreign)))
    changed = 0
    for path, text in wanted.items():
        if path.is_file() and path.read_text(encoding="utf-8") == text:
            continue
        changed += 1
        print("쓰기", path.relative_to(ROOT).as_posix())
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\r\n")
    # 원본이 없어진 안내 파일만 지운다.
    for target in TARGETS:
        for path in sorted((ROOT / target).glob("*/SKILL.md")):
            if path not in wanted and is_stub(path):
                changed += 1
                print("삭제", path.relative_to(ROOT).as_posix())
                if not check:
                    path.unlink()
                    if not any(path.parent.iterdir()):
                        path.parent.rmdir()
    print(f"원본 {len(wanted) // len(TARGETS)}개, 바뀐 안내 파일 {changed}개")
    return 1 if check and changed else 0


if __name__ == "__main__":
    sys.exit(main())
