"""동아시아 플레이버 팩의 버전 표기, GitHub 릴리스, 창작마당 업로드를 순서대로 처리한다.

저장소 안에서 `python skills/victoria-3-release/scripts/release.py <명령>`으로 실행한다.
status, login, notes, verify는 읽기만 한다. prepare는 저장소의 세 파일을, stage와 clean은
작업 폴더만 바꾼다. github와 upload는 외부에 공개하며 --dry-run으로 미리 볼 수 있다.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.parse
import urllib.request

APP_ID = "529340"
ITEM_ID = "3505903327"
MOD_NAME = "East Asia Flavor Pack"
SECTIONS = ("Korea", "Japan", "China", "Mongolia", "Vietnam", "General")
DESC_LIMIT = 8000  # Steam의 설명·변경 내역 한도(바이트)

# 저장소 뿌리의 항목은 둘 중 하나에 있어야 한다. 새 폴더가 생기면 stage가 멈춘다.
GAME_ROOTS = {
    ".metadata", "common", "dlc", "dlc_metadata", "events", "gfx", "gui",
    "localization", "map_data", "music", "sound", "thumbnail.png",
}
DEV_ROOTS = {
    ".agents", ".claude", ".github", ".gitattributes", ".gitignore", "docs", "documentation",
    "skills", "tools", "README.md", "changelog.txt", "steamdesc.txt",
}
# 게임 폴더 안의 확장자도 마찬가지다.
GAME_EXT = {
    ".txt", ".yml", ".gui", ".asset", ".shader", ".fxh", ".settings", ".json", ".dlc", ".csv", ".map",
    ".dds", ".tga", ".mesh", ".anim", ".bk2", ".bik", ".mp4", ".mp3", ".ogg", ".wav", ".bank", ".ttf", ".otf",
}
DEV_EXT = {
    ".md", ".psd", ".xcf", ".kra", ".blend", ".blend1", ".glb", ".fbx", ".obj", ".7z", ".zip", ".rar",
    ".py", ".ps1", ".bat", ".log", ".bak", ".disable", ".unused", "",
}
REFERENCED_ONLY = {".png", ".jpg", ".jpeg"}  # 이름이 불리거나 바닐라와 경로가 같을 때만 올린다
TEXT_EXT = {".txt", ".yml", ".gui", ".asset", ".shader", ".fxh", ".settings", ".json", ".dlc", ".mesh", ".csv"}

STAGE_FILES = {"content", "stage.json", "workshop_item.vdf", "release.md", "changenote.txt", "upload.log"}
API = "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/"
PAGE = "https://steamcommunity.com/sharedfiles/filedetails/"


def stop(message):
    sys.exit("중단: " + message)


def run(*cmd, check=True, **kw):
    exe = shutil.which(cmd[0]) or stop(f"{cmd[0]}을(를) 찾지 못했습니다.")
    p = subprocess.run([exe, *cmd[1:]], capture_output=True, stdin=subprocess.DEVNULL, cwd=ROOT, **kw)
    out, err = (x.decode("utf-8", "replace").replace("\r\n", "\n") for x in (p.stdout, p.stderr))
    if check and p.returncode:
        stop(f"{' '.join(cmd[:4])} 실패({p.returncode})\n{(err or out).strip()}")
    return out if check else (p.returncode, out + err)


def git(*args, **kw):
    return run("git", *args, **kw)


def find_root():
    here = Path(__file__).resolve().parent
    p = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, cwd=here)
    if p.returncode:
        stop("스크립트가 git 저장소 안에 있지 않습니다.")
    return Path(p.stdout.decode("utf-8").strip())


ROOT = find_root()


# ── 버전과 설명 ──────────────────────────────────────────────

def vkey(version):
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        stop(f"버전은 2.4.1처럼 숫자 세 개로 적습니다. {version}")
    return tuple(map(int, version.split(".")))


def read_files(ref=None):
    """배포 표기가 들어 있는 세 파일을 읽는다. ref가 없으면 작업 트리에서 읽는다."""
    names = {"meta": ".metadata/metadata.json", "readme": "README.md", "desc": "steamdesc.txt"}
    return {k: git("show", f"{ref}:{n}") if ref else
            (ROOT / n).read_bytes().decode("utf-8").replace("\r\n", "\n") for k, n in names.items()}


def current(files):
    """세 파일의 버전이 같은지 확인하고 버전, 날짜, 변경점 구간을 돌려준다."""
    meta = json.loads(files["meta"].lstrip("\ufeff"))
    if meta["name"] != MOD_NAME:
        stop(f"metadata.json의 name이 {MOD_NAME}이 아닙니다.")
    desc = files["desc"]
    found = {
        "metadata.json": meta["version"],
        "README.md": (re.search(r"버전: \[v([\d.]+)\]", files["readme"]) or [0, None])[1],
        "steamdesc.txt 머리": (re.search(r"\[b\]Version: ([\d.]+)\[/b\]", desc) or [0, None])[1],
    }
    body = re.search(r"^## (\d{4}/\d\d/\d\d) v([\d.]+) ##\n(.*?)(?=^\[img\])", desc, re.S | re.M)
    if not body:
        stop("steamdesc.txt에서 '## 날짜 v버전 ##' 구간을 찾지 못했습니다.")
    found["steamdesc.txt 변경점"] = body[2]
    history = re.findall(r"^ *- (\d{4}-\d\d-\d\d) v([\d.]+) ", desc[:desc.index("[/code]")], re.M)
    found["steamdesc.txt 연혁"] = history[-1][1]
    if len(set(found.values())) != 1:
        stop("버전 표기가 서로 다릅니다. " + ", ".join(f"{k}={v}" for k, v in found.items()))
    if history[-1][0].replace("-", "/") != body[1]:
        stop(f"연혁 날짜 {history[-1][0]}와 변경점 날짜 {body[1]}가 다릅니다.")
    return meta["version"], body[1], body[3].strip()


def parse_notes(text):
    """`## Korea`와 `- 항목`만 있는 영문 변경점을 검사해 (제목, 항목들)로 바꾼다."""
    out = []
    for n, line in enumerate(text.lstrip("\ufeff").replace("\r\n", "\n").split("\n"), 1):
        if not line.strip():
            continue
        if line.startswith("## "):
            out.append((line[3:].strip(), []))
        elif line.startswith("- ") and out and line[2:].strip():
            out[-1][1].append(line[2:].strip())
        else:
            stop(f"변경점 {n}번째 줄은 '## 제목'이나 '- 항목'이어야 합니다. {line}")
    names = [name for name, _ in out]
    if not out or any(not items for _, items in out):
        stop("변경점이 비었거나 항목 없는 제목이 있습니다.")
    if names != [s for s in SECTIONS if s in names]:
        stop(f"제목은 {', '.join(SECTIONS)} 순서로 한 번씩만 씁니다. 현재 {', '.join(names)}")
    bad = sorted(set(re.findall(r'["\\“”‘’\[\]]', text)))
    if bad:
        stop(f"변경점에 쓸 수 없는 글자가 있습니다. {' '.join(bad)} (곧은 작은따옴표만 씁니다)")
    return out


def to_steam(notes):
    return "\n\n".join(f"[h1]{name}[/h1]\n[list]\n" + "\n".join("[*]" + i for i in items) + "\n[/list]"
                       for name, items in notes)


def from_steam(body):
    text = re.sub(r"\[h1\](.*?)\[/h1\]", r"## \1", body).replace("[*]", "- ")
    return parse_notes(re.sub(r"\[/?list\]", "", text))


def previous_tag(version):
    tags = [t[1:] for t in git("tag", "-l", "v*").split() if re.fullmatch(r"v\d+\.\d+\.\d+", t)]
    older = [t for t in tags if vkey(t) < vkey(version)]
    return "v" + max(older, key=vkey) if older else None


def repo_slug():
    url = git("remote", "get-url", "origin").strip()
    m = re.search(r"github\.com[:/](.+?)(?:\.git)?$", url)
    return m[1] if m else stop(f"origin이 GitHub 저장소가 아닙니다. {url}")


def render(files):
    version, date, body = current(files)
    notes = from_steam(body)
    prev = previous_tag(version)
    github = "\n\n".join(f"## {n}\n\n" + "\n".join("- " + i for i in items) for n, items in notes)
    if prev:
        github += f"\n\n**Full changelog**: https://github.com/{repo_slug()}/compare/{prev}...v{version}"
    change = f"[h1]{date} v{version}[/h1]\n\n" + to_steam(notes).replace("[h1]", "[h2]").replace("[/h1]", "[/h2]")
    desc = files["desc"].strip()
    for label, text in (("설명", desc), ("변경 내역", change)):
        if '"' in text or "\\" in text:
            stop(f"{label}에 큰따옴표나 역슬래시가 있어 업로드 설정이 깨집니다.")
        if len(text.encode()) >= DESC_LIMIT:
            stop(f"{label}이 {len(text.encode())}바이트입니다. Steam 한도 {DESC_LIMIT}바이트보다 짧아야 합니다.")
    return {"version": version, "date": date, "prev": prev, "github": github + "\n", "change": change, "desc": desc}


def cmd_prepare(a):
    vkey(a.version)
    try:
        date = datetime.date.fromisoformat(a.date) if a.date else datetime.date.today()
    except ValueError:
        stop(f"날짜는 2026-12-31처럼 적습니다. {a.date}")
    files = read_files()
    old, _, _ = current(files)
    if vkey(a.version) < vkey(old) or (a.version == old and not a.revise):
        stop(f"현재 버전이 {old}입니다. 같은 버전의 설명을 고칠 때만 --revise를 붙입니다.")
    body = to_steam(parse_notes(Path(a.notes).read_text(encoding="utf-8")))
    label = a.kind + (f" (Vanilla {a.vanilla} Compatibility Update)" if a.vanilla else "")
    line = f"{'  ' if a.kind == 'Hotfix' else ''}- {date.isoformat()} v{a.version} {label}\n"

    def sub(pattern, text, repl, flags=re.M):
        new, n = re.subn(pattern, lambda m: repl, text, count=1, flags=flags)
        return new if n else stop(f"바꿀 자리를 찾지 못했습니다. {pattern}")

    desc = files["desc"]
    if a.version == old:
        desc = sub(rf"^ *- \d{{4}}-\d\d-\d\d v{re.escape(old)} .*\n", desc, line)
    else:
        desc = sub(r"^\[/code\]", desc, line + "[/code]")
    desc = sub(r"\[b\]Version: [\d.]+\[/b\]", desc, f"[b]Version: {a.version}[/b]")
    desc = sub(r"^## \d{4}/\d\d/\d\d v[\d.]+ ##\n.*?(?=^\[img\])", desc,
               f"## {date:%Y/%m/%d} v{a.version} ##\n\n{body}\n\n", re.S | re.M)
    meta = sub(r'"version" : "[\d.]+"', files["meta"], f'"version" : "{a.version}"')
    if a.supported:
        meta = sub(r'"supported_game_version" : "[^"]*"', meta, f'"supported_game_version" : "{a.supported}"')
    new = {"meta": meta, "desc": desc,
           "readme": sub(r"버전: \[v[\d.]+\]", files["readme"], f"버전: [v{a.version}]")}
    render(new)  # 쓰기 전에 결과를 다시 읽어 검사한다.
    for key, name in (("meta", ".metadata/metadata.json"), ("readme", "README.md"), ("desc", "steamdesc.txt")):
        path = ROOT / name
        eol = "\r\n" if b"\r\n" in path.read_bytes() else "\n"
        path.write_bytes(new[key].replace("\n", eol).encode("utf-8"))
    print(git("diff", "--stat", "--", ".metadata/metadata.json", "README.md", "steamdesc.txt"), end="")
    print(f"v{old} → v{a.version}. 차이를 읽고 커밋한 뒤 stage를 실행합니다.")


def cmd_notes(a):
    r = render(read_files(a.ref))
    print(f"제목: {r['date']} v{r['version']}\n\n{r['github']}\n── 창작마당 변경 내역 ──\n{r['change']}")
    print(f"\n설명 {len(r['desc'].encode())}바이트, 변경 내역 {len(r['change'].encode())}바이트")


# ── 게임 파일 추리기 ─────────────────────────────────────────

def tree(ref):
    out = git("ls-tree", "-r", "-l", "-z", ref)
    rows = {}
    for row in filter(None, out.split("\0")):
        info, path = row.split("\t", 1)
        _, kind, sha, size = info.split()
        if kind != "blob":
            stop(f"서브모듈은 올릴 수 없습니다. {path}")
        rows[path] = (sha, int(size))
    return rows


def ext(path):
    return os.path.splitext(path)[1].lower()


def select(rows, game):
    """올릴 파일과, 게임 폴더 안에 있지만 뺄 파일을 가른다."""
    unknown = sorted({p.split("/")[0] for p in rows} - GAME_ROOTS - DEV_ROOTS)
    if unknown:
        stop("처음 보는 뿌리 항목입니다. 게임이 읽는지 확인하고 GAME_ROOTS나 DEV_ROOTS에 넣습니다. " + ", ".join(unknown))
    inside = [p for p in rows if p.split("/")[0] in GAME_ROOTS]
    odd = sorted(p for p in inside if ext(p) not in GAME_EXT | DEV_EXT | REFERENCED_ONLY)
    if odd:
        stop("처음 보는 확장자입니다. 게임이 읽는지 확인하고 GAME_EXT나 DEV_EXT에 넣습니다.\n" + "\n".join(odd[:20]))
    if not (game / "gfx").is_dir():
        stop(f"바닐라 game 폴더가 없습니다. --game으로 지정합니다. {game}")
    # clean tree에서만 부르므로 작업 트리의 내용이 커밋과 같다.
    texts = b"\n".join((ROOT / p).read_bytes().lower() for p in inside if ext(p) in TEXT_EXT)
    keep, drop = {}, {}
    for p in inside:
        name = p.rsplit("/", 1)[-1].lower().encode("utf-8")
        unused = ext(p) in REFERENCED_ONLY and p != "thumbnail.png" and name not in texts and not (game / p).exists()
        (drop if ext(p) in DEV_EXT or unused else keep)[p] = rows[p]
    return keep, drop


def git_sha(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def same(path, sha):
    data = path.read_bytes()
    return git_sha(data) == sha or git_sha(data.replace(b"\r\n", b"\n")) == sha


def listing(content):
    return {p.relative_to(content).as_posix(): p.stat().st_size for p in content.rglob("*") if p.is_file()}


def clean_head():
    if git("status", "--porcelain").strip():
        stop("커밋하지 않은 변경이 있습니다. 배포할 내용을 먼저 커밋합니다.")
    return git("rev-parse", "HEAD").strip()


def mb(n):
    return f"{n / 1e6:,.1f}MB"


def cmd_stage(a):
    head = clean_head()
    r = render(read_files("HEAD"))
    folder = a.work / f"v{r['version']}"
    if folder.exists():
        stop(f"{folder}가 이미 있습니다. 안을 확인하고 clean을 실행한 뒤 다시 합니다.")
    keep, drop = select(tree("HEAD"), a.game)
    total = sum(s for _, s in keep.values())
    a.work.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(a.work).free < total * 1.2 + 1e9:
        stop(f"{a.work} 드라이브의 여유 공간이 부족합니다. {mb(total * 1.2 + 1e9)} 이상 필요합니다.")
    content = folder / "content"
    content.mkdir(parents=True)
    roots = sorted({p.split("/")[0] for p in keep})
    # Windows 체크아웃과 같은 줄바꿈으로 고정해 바뀌지 않은 파일이 다시 올라가지 않게 한다.
    p = subprocess.Popen(["git", "-c", "core.autocrlf=true", "archive", "--format=tar", head, "--", *roots],
                         stdout=subprocess.PIPE, cwd=ROOT)
    with tarfile.open(fileobj=p.stdout, mode="r|") as tar:
        for m in tar:
            if m.isfile() and m.name in keep:
                target = content / m.name
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("wb") as f:
                    shutil.copyfileobj(tar.extractfile(m), f, 1 << 20)
    if p.wait():
        stop("git archive가 실패했습니다.")
    have = listing(content)
    if set(have) != set(keep):
        stop(f"파일 목록이 다릅니다. 빠짐 {sorted(set(keep) - set(have))[:5]}, 남음 {sorted(set(have) - set(keep))[:5]}")
    with ThreadPoolExecutor(4) as pool:
        ok = list(pool.map(lambda x: same(content / x, keep[x][0]), sorted(keep)))
    if not all(ok):
        stop("커밋과 내용이 다른 파일이 있습니다. " + ", ".join([f for f, o in zip(sorted(keep), ok) if not o][:5]))
    bom = [f for f in keep if f.split("/")[0] in ("common", "events", "localization") and ext(f) in (".txt", ".yml")
           and not (content / f).read_bytes().startswith(b"\xef\xbb\xbf")]
    if bom:
        stop("UTF-8 BOM이 없는 스크립트가 있습니다. " + ", ".join(bom[:5]))

    path = str(content.resolve()).replace("\\", "\\\\")
    fields = (("appid", APP_ID), ("publishedfileid", ITEM_ID), ("contentfolder", path),
              ("description", r["desc"]), ("changenote", r["change"]))
    vdf = '"workshopitem"\n{\n' + "".join(f'\t"{k}"\t"{v}"\n' for k, v in fields) + "}\n"
    (folder / "workshop_item.vdf").write_text(vdf, encoding="utf-8", newline="\n")
    (folder / "release.md").write_text(r["github"], encoding="utf-8", newline="\n")
    (folder / "changenote.txt").write_text(r["change"], encoding="utf-8", newline="\n")
    info = {"version": r["version"], "date": r["date"], "commit": head, "files": len(have), "bytes": sum(have.values())}
    (folder / "stage.json").write_text(json.dumps(info, indent=1), encoding="utf-8")

    print(f"올릴 파일 {len(have)}개, {mb(info['bytes'])} → {content}")
    groups = {}
    for f, (_, size) in drop.items():
        groups.setdefault(ext(f) or "확장자 없음", []).append((size, f))
    print(f"게임 폴더에서 뺀 파일 {len(drop)}개, {mb(sum(s for _, s in drop.values()))}")
    for e, items in sorted(groups.items(), key=lambda g: -sum(s for s, _ in g[1])):
        print(f"  {e} {len(items)}개 {mb(sum(s for s, _ in items))}  예: {max(items)[1]}")
        if a.list:
            print("".join(f"    {f}\n" for _, f in sorted(items, key=lambda x: x[1])), end="")
    if r["prev"]:
        old = tree(r["prev"])
        changed = [f for f in keep if f in old and old[f][0] != keep[f][0]]
        gone = [f for f in old if f not in keep and f not in drop and f.split("/")[0] in GAME_ROOTS]
        print(f"{r['prev']} 대비 추가 {sum(f not in old for f in keep)}, 변경 {len(changed)}, 저장소에서 삭제 {len(gone)}")


def staged(a, version):
    folder = a.work / f"v{version}"
    if not (folder / "stage.json").is_file():
        stop(f"{folder}에 준비된 파일이 없습니다. stage를 먼저 실행합니다.")
    return folder, json.loads((folder / "stage.json").read_text(encoding="utf-8"))


# ── GitHub ──────────────────────────────────────────────────

def remote_refs(version):
    refs = dict(reversed(line.split("\t")) for line in
                git("ls-remote", "origin", "refs/heads/main", f"refs/tags/v{version}", f"refs/tags/v{version}^{{}}").splitlines())
    tag = f"refs/tags/v{version}"
    return refs.get("refs/heads/main"), refs.get(tag), refs.get(tag + "^{}") or refs.get(tag)


def cmd_github(a):
    head = clean_head()
    if git("branch", "--show-current").strip() != "main":
        stop("main에서 실행합니다.")
    version = current(read_files())[0]
    folder, info = staged(a, version)
    if info["commit"] != head:
        stop("stage 뒤에 커밋이 바뀌었습니다. clean과 stage를 다시 실행합니다.")
    tag, slug = f"v{version}", repo_slug()
    run("gh", "auth", "status")
    git("fetch", "-q", "origin", "main")
    if git("merge-base", "--is-ancestor", "origin/main", "HEAD", check=False)[0]:
        stop("원격 main에 로컬에 없는 커밋이 있습니다. 먼저 합칩니다.")
    main, tag_ref, tagged = remote_refs(version)
    local = git("rev-parse", "-q", "--verify", f"refs/tags/{tag}^{{commit}}", check=False)[1].strip()
    code, out = run("gh", "release", "view", tag, "-R", slug, "--json", "url", check=False)
    if code and "release not found" not in out:
        stop("GitHub 릴리스를 조회하지 못했습니다. " + out.strip())
    released = code == 0
    moved = [w for w, sha in (("원격 태그", tagged), ("로컬 태그", local)) if sha and sha != head]
    if (moved or released) and not a.retag:
        stop(f"{tag}의 {', '.join(moved) or '릴리스'}가 이미 있습니다. 사용자가 같은 버전의 재발행을 요청했을 때만 --retag를 붙입니다.")
    pending = git("log", "--format=  %h %s", f"{main}..HEAD").rstrip()
    print(f"main {main[:8]} → {head[:8]}\n{pending or '  푸시할 커밋 없음'}")
    print(f"태그 {tag}: {tagged[:8] if tagged else '없음'} → {head[:8]}, 릴리스 {'갱신' if released else '발행'}: {info['date']} {tag}")
    if a.dry_run:
        return print("--dry-run이라 아무것도 바꾸지 않았습니다.")
    if local != head:
        git("tag", *(["-f"] if local else []), tag, head)
    push = ["-c", "http.postBuffer=16777216", "push", "--atomic"]
    if tag_ref and tagged != head:
        push.append(f"--force-with-lease=refs/tags/{tag}:{tag_ref}")
    git(*push, "origin", f"{head}:refs/heads/main", f"refs/tags/{tag}:refs/tags/{tag}")
    main, _, tagged = remote_refs(version)
    if (main, tagged) != (head, head):
        stop(f"푸시 뒤 원격이 다릅니다. main {main}, 태그 {tagged}")
    common = ["-R", slug, "--title", f"{info['date']} {tag}", "--notes-file", str(folder / "release.md"), "--latest", "--verify-tag"]
    print(run("gh", "release", "edit" if released else "create", tag, *common).strip())


# ── Steam ───────────────────────────────────────────────────

def steam_user(a):
    """로그인한 계정 이름을 steamcmd 설정에서 읽는다. 이름은 저장소에 적지 않는다."""
    if a.user:
        return a.user
    config = a.steamcmd.parent / "config" / "config.vdf"
    text = config.read_text(encoding="utf-8", errors="replace") if config.is_file() else ""
    block = re.search(r'"Accounts"\s*\{((?:\s*"[^"]+"\s*\{[^{}]*\})*)', text)
    names = re.findall(r'"([^"]+)"\s*\{', block[1]) if block else []
    if len(names) != 1:
        stop(f"steamcmd에 저장된 계정이 {len(names)}개입니다. --user로 지정합니다.")
    return names[0]


def steamcmd(a, *args, timeout, log=None):
    if not a.steamcmd.is_file():
        stop(f"steamcmd가 없습니다. --steamcmd로 지정합니다. {a.steamcmd}")
    user = steam_user(a)
    # 입력을 막아 두면 로그인이 풀렸을 때 비밀번호를 기다리지 않고 끝난다.
    try:
        p = subprocess.run([str(a.steamcmd), "+login", user, *args, "+quit"], stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    except subprocess.TimeoutExpired:
        stop(f"steamcmd가 {timeout}초 안에 끝나지 않았습니다. status로 공개 상태부터 확인합니다.")
    out = p.stdout.decode("utf-8", "replace")
    if log:
        log.write_text(out, encoding="utf-8")
    if not re.search(r"Waiting for user info\.\.\.OK", out):
        stop("저장된 Steam 로그인을 쓸 수 없습니다. 사용자가 자기 터미널에서 다음을 실행해 직접 로그인해야 합니다.\n"
             f'  & "{a.steamcmd}" +login <Steam 계정> +quit\n' + out[-600:])
    return p.returncode, out


def cmd_login(a):
    steamcmd(a, timeout=120)
    print("저장된 Steam 로그인이 작동합니다.")


def fetch(url, data=None):
    body = urllib.parse.urlencode(data).encode() if data else None
    with urllib.request.urlopen(urllib.request.Request(url, body, {"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def workshop():
    try:
        d = json.loads(fetch(API, {"itemcount": 1, "publishedfileids[0]": ITEM_ID}))["response"]["publishedfiledetails"][0]
    except (OSError, ValueError, KeyError) as e:
        stop(f"창작마당 정보를 읽지 못했습니다. 잠시 뒤 다시 실행합니다. {e}")
    if d.get("result") != 1 or str(d["consumer_app_id"]) != APP_ID:
        stop(f"창작마당 항목 {ITEM_ID}을 확인하지 못했습니다. {d}")
    d["description"] = d["description"].replace("\r\n", "\n").strip()
    d["version"] = (re.search(r"\[b\]Version: ([\d.]+)\[/b\]", d["description"]) or [0, "?"])[1]
    d["when"] = datetime.datetime.fromtimestamp(d["time_updated"]).strftime("%Y-%m-%d %H:%M")
    return d


def cmd_upload(a):
    version = current(read_files())[0]
    folder, info = staged(a, version)
    with ThreadPoolExecutor(2) as pool:
        refs, public = pool.submit(remote_refs, version), pool.submit(workshop)
        tagged, public = refs.result()[2], public.result()
    if tagged != info["commit"]:
        stop(f"원격 태그 v{version}({(tagged or '없음')[:8]})과 준비한 커밋({info['commit'][:8]})이 다릅니다. github를 먼저 끝냅니다.")
    have = listing(folder / "content")
    if (len(have), sum(have.values())) != (info["files"], info["bytes"]):
        stop("업로드 폴더가 stage 뒤에 바뀌었습니다. clean과 stage를 다시 실행합니다.")
    if public["title"] != MOD_NAME:
        stop(f"창작마당 항목의 제목이 다릅니다. {public['title']}")
    if public["version"] == version and not a.again:
        stop(f"창작마당에 이미 v{version}이 있습니다({public['when']}). 다시 올릴 때만 --again을 붙입니다.")
    print(f"창작마당 {ITEM_ID}: v{public['version']}({public['when']}) → v{version}, {info['files']}개 {mb(info['bytes'])}")
    if a.dry_run:
        return print("--dry-run이라 올리지 않았습니다.")
    log = a.steamcmd.parent / "logs" / "workshop_log.txt"
    before = log.stat().st_size if log.is_file() else 0
    code, out = steamcmd(a, "+workshop_build_item", str((folder / "workshop_item.vdf").resolve()),
                         timeout=a.timeout, log=folder / "upload.log")
    raw = log.read_bytes() if log.is_file() else b""
    new = raw[before if len(raw) >= before else 0:].decode("utf-8", "replace")
    if code or "Success." not in out or f"Upload finished for workshop item {ITEM_ID} : OK" not in new:
        stop(f"업로드 완료 기록이 없습니다(종료 코드 {code}). status로 공개 상태를 본 뒤 다시 시도합니다.\n{out[-800:]}\n{new[-600:]}")
    print("Steam이 업로드 완료(OK)를 기록했습니다. verify로 공개된 내용을 확인합니다.")


# ── 확인과 정리 ─────────────────────────────────────────────

def cmd_status(a):
    files = read_files()
    version = current(files)[0]
    with ThreadPoolExecutor(3) as pool:
        refs = pool.submit(remote_refs, version)
        rel = pool.submit(run, "gh", "release", "list", "-R", repo_slug(), "-L", "1", check=False)
        pub = pool.submit(workshop)
        (main, _, tagged), rel, pub = refs.result(), rel.result()[1].strip(), pub.result()
    head = git("rev-parse", "HEAD").strip()
    dirty = git("status", "--porcelain").splitlines()
    print(f"파일 표기  v{version}, 지원 버전 {json.loads(files['meta'].lstrip(chr(0xfeff)))['supported_game_version']}")
    print(f"HEAD       {head[:8]} ({git('branch', '--show-current').strip()}), 미커밋 {len(dirty)}개, 원격 main {main[:8]}")
    print(f"원격 태그  v{version} {tagged[:8] if tagged else '없음'}")
    print(f"릴리스     {rel}")
    print(f"창작마당   v{pub['version']}, {pub['when']}, {mb(int(pub['file_size']))}, 공개 범위 {pub['visibility']}, 차단 {pub['banned']}")
    code, last = git("describe", "--tags", "--abbrev=0", "--match", "v*", "HEAD", check=False)
    if code:
        return
    last = last.strip()
    commits = git("log", "--format=  %h %s", f"{last}..HEAD").rstrip()
    changed = [f for f in git("diff", "--name-only", "-z", last, "HEAD").split("\0") if f]
    game = [f for f in changed if f.split("/")[0] in GAME_ROOTS and ext(f) not in DEV_EXT]
    print(f"\n{last} 이후 커밋\n{commits or '  없음'}\n바뀐 파일 {len(changed)}개, 그중 게임 폴더 {len(game)}개")


def cmd_verify(a):
    version = current(read_files())[0]
    _, info = staged(a, version)
    want = render(read_files(info["commit"]))
    heading, page_error = f"{info['date']} v{version}", None

    def change_notes():
        try:
            return heading in fetch(f"{PAGE}changelog/{ITEM_ID}?l=english"), None
        except OSError as e:  # 요청이 잦으면 429가 난다
            return False, str(e)

    git("fetch", "-q", "origin", "main")
    with ThreadPoolExecutor(3) as pool:
        pub, page = pool.submit(workshop), pool.submit(change_notes)
        refs = pool.submit(remote_refs, version)
        code, out = run("gh", "release", "view", f"v{version}", "-R", repo_slug(),
                        "--json", "name,body,isDraft,isPrerelease", check=False)
        pub, (noted, page_error), refs = pub.result(), page.result(), refs.result()
    release = json.loads(out) if code == 0 else {}
    # 업로드 직후 몇십 초는 변경 내역 페이지가 '숨김' 오류를 낼 수 있다. 창작마당만 간격을 두고 다시 읽는다.
    for wait in (15, 20, 25, 0):
        steam = {
            "창작마당 설명이 steamdesc.txt와 같음": pub["description"] == want["desc"],
            "창작마당 용량이 준비한 파일과 같음": int(pub["file_size"]) == info["bytes"],
            "창작마당 공개 상태": pub["visibility"] == 0 and not pub["banned"],
            "창작마당 변경 내역": noted,
        }
        if all(steam.values()) or not wait:
            break
        time.sleep(wait)
        pub = workshop()
        if not noted:
            noted, page_error = change_notes()
    checks = {
        "원격 태그가 준비한 커밋을 가리킴": refs[2] == info["commit"],
        "원격 main에 준비한 커밋이 있음":
            git("merge-base", "--is-ancestor", info["commit"], "origin/main", check=False)[0] == 0,
        "GitHub 릴리스 제목": release.get("name") == heading,
        "GitHub 릴리스 본문": release.get("body", "").replace("\r\n", "\n").strip() == want["github"].strip(),
        "GitHub 정식 공개": release.get("isDraft") is False and release.get("isPrerelease") is False,
        **steam,
    }
    for name, ok in checks.items():
        print("통과" if ok else "실패", name)
    if page_error:
        print(f"변경 내역 페이지를 읽지 못했습니다. 브라우저로 직접 확인합니다. {page_error}")
    print(f"창작마당 갱신 {pub['when']}, {mb(int(pub['file_size']))}\n{PAGE}?id={ITEM_ID}")
    return 0 if all(checks.values()) else 1


def cmd_clean(a):
    vkey(a.version)
    folder = a.work / f"v{a.version}"
    if not folder.is_dir():
        stop(f"{folder}가 없습니다.")
    odd = sorted(p.name for p in folder.iterdir() if p.name not in STAGE_FILES)
    if folder.is_symlink() or folder.resolve() != a.work.resolve() / folder.name or odd:
        stop(f"이 스크립트가 만들지 않은 항목이 있어 지우지 않습니다. {folder} {odd}")
    shutil.rmtree(folder)
    if not any(a.work.iterdir()):
        a.work.rmdir()
    print(f"{folder}를 지웠습니다.")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--work", type=Path, default=Path(r"D:\EAFP_Workshop"), help="업로드 파일을 모을 폴더")
    common.add_argument("--game", type=Path, default=Path(r"D:\SteamLibrary\steamapps\common\Victoria 3\game"))
    common.add_argument("--steamcmd", type=Path, default=Path(r"D:\steamcmd\app\steamcmd.exe"))
    common.add_argument("--user", help="steamcmd에 저장된 계정이 여럿일 때만 지정")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    subs = ap.add_subparsers(dest="cmd", required=True)
    add = lambda name, fn, text: (subs.add_parser(name, parents=[common], help=text), fn)
    commands = {}
    for name, fn, text in (
        ("status", cmd_status, "버전 표기, 태그, 릴리스, 창작마당의 현재 상태"),
        ("prepare", cmd_prepare, "세 파일의 버전과 변경점 갱신"),
        ("notes", cmd_notes, "릴리스 본문과 창작마당 변경 내역 미리 보기"),
        ("stage", cmd_stage, "HEAD에서 게임 파일만 추려 업로드 폴더 만들기"),
        ("login", cmd_login, "저장된 Steam 로그인 확인"),
        ("github", cmd_github, "main과 태그 푸시, 릴리스 발행"),
        ("upload", cmd_upload, "창작마당 업로드"),
        ("verify", cmd_verify, "공개된 결과 대조"),
        ("clean", cmd_clean, "업로드 폴더 삭제"),
    ):
        commands[name] = add(name, fn, text)
    p = commands["prepare"][0]
    p.add_argument("--version", required=True)
    p.add_argument("--kind", required=True, choices=("Update", "Hotfix"))
    p.add_argument("--notes", required=True, help="'## Korea'와 '- 항목'으로 쓴 영문 변경점 파일")
    p.add_argument("--date", help="YYYY-MM-DD, 기본값은 오늘")
    p.add_argument("--vanilla", help="연혁에 적을 바닐라 버전. 예: 1.15.3")
    p.add_argument("--supported", help="metadata.json의 supported_game_version. 예: 1.15.*")
    p.add_argument("--revise", action="store_true", help="같은 버전의 설명만 다시 쓴다")
    commands["notes"][0].add_argument("--ref", help="작업 트리 대신 읽을 커밋이나 태그")
    commands["stage"][0].add_argument("--list", action="store_true", help="뺀 파일을 모두 출력")
    commands["github"][0].add_argument("--retag", action="store_true", help="이미 발행한 버전을 새 커밋으로 옮긴다")
    commands["upload"][0].add_argument("--again", action="store_true", help="같은 버전을 다시 올린다")
    commands["upload"][0].add_argument("--timeout", type=int, default=7000, help="초")
    commands["clean"][0].add_argument("--version", required=True)
    for name in ("github", "upload"):
        commands[name][0].add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    return commands[a.cmd][1](a)


if __name__ == "__main__":
    sys.exit(main())
