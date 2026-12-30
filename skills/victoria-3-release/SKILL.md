---
name: victoria-3-release
description: Victoria 3 동아시아 플레이버 팩의 새 버전을 배포할 때 쓴다. 버전 표기, steamdesc.txt의 영문 변경점, 커밋, git 태그, GitHub 릴리스, 게임 파일만 추린 스팀 창작마당 업로드와 공개 확인을 한 번에 다룬다. 이미 낸 버전의 설명 수정, 태그 재설정, 릴리스 재발행에도 쓴다. victoria-3-release, release, version bump, changelog, tag, Steam Workshop upload, steamcmd, 배포, 릴리스, 창작마당 업데이트
---

# 동아시아 플레이버 팩 배포

버전 표기부터 창작마당 업로드까지 [배포 스크립트](scripts/release.py)로 처리한다. 사람이 판단할 일은 버전 번호, 영문 변경점, 커밋 메시지다. 나머지 검사와 순서는 스크립트가 지킨다.

`github`와 `upload`는 곧바로 외부에 공개된다. 창작마당에 올리면 구독자에게 자동으로 배포되고, 이전 버전으로 되돌리는 기능은 없다. 사용자가 요청한 범위까지만 실행한다. 태그와 릴리스만 요청받았으면 `upload`를 실행하지 않는다. 배포 전체를 요청받았으면 단계마다 다시 묻지 않는다.

## 순서

저장소 뿌리의 `main`에서 실행한다. 아래에서 `release.py`는 `python skills/victoria-3-release/scripts/release.py`다.

1. **상태 확인** — `release.py status`로 현재 버전, 원격 태그, 최신 릴리스, 창작마당 버전과 마지막 태그 이후의 커밋을 본다. 미커밋 변경이 있으면 이번 배포에 넣을지 판단한다. 사용자가 언급하지 않은 변경이면 묻는다.
2. **변경점 작성** — 마지막 태그 이후의 차이를 직접 읽고 [아래 기준](#변경점-쓰기)에 맞춰 저장소 밖의 임시 파일에 쓴다. 커밋 제목만 옮기지 않는다.
3. **버전 갱신** — `prepare`가 `.metadata/metadata.json`, `README.md`, `steamdesc.txt`를 함께 고친다. 날짜를 생략하면 오늘이다.

```powershell
python skills/victoria-3-release/scripts/release.py prepare --version 2.4.2 --kind Hotfix --notes $env:TEMP\notes.md
python skills/victoria-3-release/scripts/release.py notes
```

4. **커밋** — `git diff`를 읽고 세 파일을 커밋한다. 메시지는 한국어로 쓰고 본문에 무엇을 배포하는지 자세히 적는다.
5. **업로드 준비** — `release.py stage`와 `release.py login`을 동시에 실행한다. 공개하기 전에 파일과 로그인 문제를 먼저 찾는 단계다. `stage`가 출력하는 [뺀 파일](#올릴-파일-추리기)을 읽는다.
6. **GitHub 공개** — `release.py github`가 `main`과 태그를 한 번에 푸시하고 릴리스를 최신으로 발행한다.
7. **창작마당 공개** — `release.py upload`를 백그라운드로 실행한다. 바뀐 용량이 크면 10분을 넘길 수 있다. 원격 태그가 준비한 커밋과 다르면 시작하지 않는다.
8. **공개 확인** — `release.py verify`가 태그, 릴리스 본문, 창작마당의 설명·용량·공개 상태·변경 내역을 대조한다. 모두 통과해야 완료로 보고한다.
9. **정리** — `release.py clean --version 2.4.2`로 업로드 폴더를 지운다.

`github`와 `upload`에 `--dry-run`을 붙이면 바꿀 내용만 출력한다. 마지막에는 두 링크, 올린 파일 수와 용량, 확인하지 못한 것을 보고한다. 창작마당 파일을 내려받아 게임을 켜지 않았다면 그 사실도 적는다.

## 버전과 연혁

| 배포 | 번호 | `--kind` | 연혁 줄 |
| --- | --- | --- | --- |
| 버그 수정, 수치 조정, 문구 수정 | 2.4.1 → 2.4.2 | `Hotfix` | 두 칸 들여쓴 `v2.4.2 Hotfix` |
| 새 저널·국가·체계 추가 | 2.4.2 → 2.5.0 | `Update` | 들여쓰지 않은 `v2.5.0 Update` |

사용자가 번호를 정하면 그대로 따른다. 새 바닐라 버전에 맞춘 배포에는 `--vanilla 1.15.4`를 붙여 연혁에 `(Vanilla 1.15.4 Compatibility Update)`를 남긴다. 지원 범위가 바뀌면 `--supported '1.16.*'`도 붙인다. 태그는 `v2.4.2`, 릴리스 제목은 `2026/12/31 v2.4.2`다. `changelog.txt`는 예전 기록이므로 고치지 않는다.

## 변경점 쓰기

영문으로 쓰고 `## 제목`과 `- 항목`만 쓴다. 제목은 Korea, Japan, China, Mongolia, Vietnam, General 순서이며 변경이 없는 제목은 뺀다. 이 파일 하나에서 스팀 설명, 창작마당 변경 내역, GitHub 릴리스 본문이 모두 만들어진다.

```markdown
## Korea

- Fixed the 60-month counter. It now advances when all four required laws are in force and at least 7 of 9 goals are met.

## General

- Rephrased several event descriptions.
```

- **플레이어가 알아챌 변화만 쓴다.** 항목마다 한두 문장이면 된다. `Added`, `Reworked`, `Fixed`처럼 바뀐 일로 시작한다. 직전 두 버전의 `steamdesc.txt`와 길이와 말투를 맞춘다.
- **세부 처리는 뺀다.** 초깃값 처리, 예외 조건, 체크박스 동작, 바뀌지 않은 규칙, 다른 문화에 생기는 부수 효과는 사용자가 v2.4.1 설명에서 직접 지운 내용이다.
- **문구 수정은 한 줄로 묶는다.** 여러 이벤트의 문장을 다듬었으면 `Rephrased several event descriptions.`로 끝내고 사건을 나열하지 않는다.
- **개발용 변경은 쓰지 않는다.** `docs/`의 설계안, `skills/`, 검사 도구와 아직 구현하지 않은 기능이 여기에 든다.
- **저널과 사건 이름은 영어 현지화를 그대로 쓴다.** `localization/english`에서 찾는다. 게임에서 확인하지 않은 효과는 단정하지 않는다.
- 큰따옴표, 역슬래시, 대괄호, 둥근 따옴표는 쓸 수 없다. 업로드 설정이나 스팀 서식이 깨진다.

나라별 소개와 이미지처럼 변경점 밖의 문구는 `steamdesc.txt`에서 직접 고친다. 설명과 변경 내역은 각각 8,000바이트보다 짧아야 한다.

## 올릴 파일 추리기

`stage`는 작업 트리가 아니라 HEAD 커밋에서 파일을 꺼내 `D:\EAFP_Workshop\v버전\content`에 모은다. 커밋과 내용이 같은지, 스크립트에 UTF-8 BOM이 있는지도 검사한다.

| 구분 | 처리 |
| --- | --- |
| `common`, `events`, `gfx`, `gui`, `localization` 등 게임 폴더와 `.metadata`, `thumbnail.png` | 올린다 |
| `docs`, `documentation`, `skills`, `.agents`, `.claude`, `README.md`, `steamdesc.txt` 등 | 뺀다 |
| 게임 폴더 안의 `.md`, `.psd`, `.blend`, `.7z`, `.disable` 등 작업용 파일 | 뺀다 |
| `.png`, `.jpg` | 스크립트나 모델이 파일 이름을 부르거나 바닐라에 같은 경로가 있을 때만 올린다 |
| `.mp4` | 올린다. 스크립트는 `.bk2`만 부르지만 바닐라 1.15.3도 `gfx/event_pictures`에 같은 이름의 `.mp4`를 함께 배포한다 |

로딩 화면은 `game/gfx/loadingscreens/loadingscreen_settings.md`에 `.dds`만 자동으로 읽는다고 적혀 있다. 그래서 `gfx/loadingscreens/png`는 빠진다.

- 처음 보는 뿌리 폴더나 확장자가 있으면 `stage`가 멈춘다. 바닐라에 같은 종류가 있는지 확인하고 스크립트 위쪽의 `GAME_ROOTS`, `DEV_ROOTS`, `GAME_EXT`, `DEV_EXT` 중 맞는 곳에 넣는다. 모르는 채로 빼면 구독자에게만 깨진 모드가 간다.
- 새 그림을 추가한 배포에서는 `stage --list`로 빠진 파일을 모두 보고 필요한 `.png`가 없는지 확인한다.
- 제목, 태그, 썸네일, 공개 범위는 업로드 설정에 넣지 않으므로 창작마당의 값이 유지된다. 바꾸려면 사용자가 창작마당 페이지에서 고친다.

## 이미 낸 버전 고치기

- **설명만 고칠 때** — 같은 버전으로 `prepare --revise`를 실행한다. 날짜를 생략하면 오늘로 바뀌므로 원래 날짜를 `--date`로 준다. 커밋한 뒤 5단계부터 다시 진행한다.
- **태그를 옮길 때** — 사용자가 재발행을 요청했을 때만 `github --retag`를 쓴다. 태그를 새 커밋으로 강제로 옮기고 기존 릴리스의 제목과 본문을 갱신한다. 요청이 없으면 다음 버전 번호로 낸다.
- **창작마당에 같은 버전을 다시 올릴 때** — `upload --again`을 쓴다. 창작마당의 변경 내역에는 항목이 하나 더 생긴다.
- `stage` 뒤에 커밋을 추가했으면 `clean`과 `stage`를 다시 실행한다. 준비한 파일과 태그가 달라지는 것을 막기 위해 다음 단계가 멈춘다.

## 문제가 생겼을 때

- **Steam 로그인이 풀림** — 사용자가 자기 터미널에서 `& "D:\steamcmd\app\steamcmd.exe" +login <Steam 계정> +quit`를 실행하고 비밀번호와 Steam Guard 코드를 직접 입력한다. 대화로 비밀번호나 코드를 받지 않는다. 계정 이름은 steamcmd 설정에서 읽으므로 저장소에 적지 않는다.
- **steamcmd가 없음** — 사용자에게 알리고, 설치 요청을 받으면 `https://steamcdn-a.akamaihd.net/client/installer/steamcmd.zip`을 빈 폴더에 푼다. 다른 위치에 있으면 `--steamcmd`로 지정한다. 업로드 폴더는 `--work`, 바닐라 `game` 폴더는 `--game`으로 바꾼다.
- **업로드 완료 기록이 없음** — 바로 다시 올리지 않는다. `status`로 창작마당 버전과 갱신 시각을 먼저 본다. 바뀌지 않았으면 `upload`를 다시 실행한다.
- **변경 내역 페이지가 숨김이라고 나옴** — 업로드 직후 잠시 그럴 수 있다. `verify`가 간격을 두고 네 번까지 확인한다. 연달아 실행하면 Steam이 429로 거절하므로 계속 실패하면 몇 분 뒤 다시 하거나 [변경 내역 페이지](https://steamcommunity.com/sharedfiles/filedetails/changelog/3505903327)를 직접 연다.
- **GitHub만 공개되고 업로드가 실패함** — 태그를 지우지 않는다. 원인을 고친 뒤 `upload`부터 이어서 실행하고, 창작마당이 아직 이전 버전이라는 점을 사용자에게 알린다.
