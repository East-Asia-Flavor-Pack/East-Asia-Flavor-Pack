# 견본
"""Victoria 3 1.15.3의 LF 텍스트 세이브에서 지정한 나라 한 곳을 읽는다."""
import mmap
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path


def records(buf, name):
    start = buf.find(b"\n" + name + b"={\n\tdatabase={\n")
    tail = b"dead_countries" if name == b"country_manager" else b"dead"
    end = buf.find(b"\n\t}\n\t" + tail + b"={\n", start)
    if start < 0 or end < 0:
        raise SystemExit(f"database 경계 확인 필요 {name!r}")
    pattern = re.compile(rb"^(\d+)=\{\n(.*?)^\}$", re.M | re.S)
    for hit in pattern.finditer(buf, start, end):
        yield hit[1].decode(), hit[2].decode()


def inspect_save(buf, tag, journal, flag):
    if buf[:3] != b"SAV" or b"\nmeta_data={\n" not in buf[:128]:
        raise SystemExit("지원하는 텍스트 형식이 아님")
    date = re.search(rb"(?m)^date=([\d.]+)$", buf)
    meta = re.search(rb"(?m)^\tgame_date=([\d.]+)$", buf)
    if not date or not meta or date[1] != meta[1]:
        raise SystemExit("저장 날짜 확인 필요")
    hits = []
    for i, row in records(buf, b"country_manager"):
        lines = row.splitlines()
        if f'\tdefinition="{tag}"' in lines and "\tis_main_tag=yes" in lines and "\tdead=yes" not in lines:
            hits.append((i, row))
    if len(hits) != 1:
        raise SystemExit(f"{tag} 본국 후보 {len(hits)}개. 태그와 국가 ID 확인 필요")
    cid, country = hits[0]
    print(date[1].decode(), tag, cid)

    def block(key):
        hit = re.search(rf"(?ms)^\t{key}=\{{\n(.*?)^\t\}}$", country)
        return hit[1] if hit else ""

    for key in ("gdp", "literacy"):
        hit = re.search(r"(?m)^0=\{\n\t{4}date=([\d.]+)\n\t{4}index=(\d+)\n\t{4}values=\{ (.+?) \}$", block(key))
        values = hit[3].split() if hit else []
        if values and int(hit[2]) == len(values):
            print(key, hit[1], hit[2], values[-1])
        else:
            print(key, "자료 확인 필요")

    def matching(name, key, value):
        for i, row in records(buf, name):
            if f"\t{key}={value}\n" in row:
                fields = dict(re.findall(r"(?m)^\t(\w+)=(.+)$", row))
                if fields.get(key) == value:
                    yield i, fields

    for i, law in matching(b"laws", "country", cid):
        if law.get("active") == "yes":
            print("law", i, law["law"], law.get("activation_date"), law.get("replace"))
    owned = []
    for i, entry in matching(b"journal_entry_manager", "type", journal):
        status = (i, entry.get("active"), entry.get("date_added"))
        if entry.get("country") == cid:
            owned.append(status)
        elif "country" not in entry:
            print("공동 저널 후보", journal, *status, entry.get("involved_countries"))
    print(journal, owned)
    entries = re.split(r"(?m)^\t{3}\} [}{]", block("variables"))
    print(flag, [dict(re.findall(r"(?m)^\t{5}(type|identity|key|flag)=(.+)$", item))
                 for item in entries if f"\t\t\t\tflag={flag}" in item.splitlines()])


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit("my_country.py 세이브경로 태그 저널키 변수명")
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "my_copy.v3"
        shutil.copyfile(sys.argv[1], copy)
        if zipfile.is_zipfile(copy):
            raise SystemExit("ZIP 세이브. gamestate 형식을 별도로 확인할 것")
        with copy.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as buf:
            inspect_save(buf, *sys.argv[2:])
