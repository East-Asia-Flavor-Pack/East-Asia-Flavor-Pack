---
name: victoria-3-harness-ops
description: Victoria 3 동아시아 플레이버 팩을 격리된 사용자 폴더에서 무인 실행하고 목표 날짜까지 관전하며 로그와 세이브를 수집할 때 쓴다. victoria-3-harness-ops는 Windows PowerShell의 headless observer run, -userdir, -handsoff, -run_until, content_load.json, scripted_tests 실행과 종료 확인을 다룬다.
---

# Victoria 3 하네스 운용

`game/`은 설치 폴더의 `game`, `mod/`는 저장소 뿌리, `실험/`은 설치 폴더의 `engine-lab`을 가리킨다. 이 PC의 설치 폴더는 `D:\SteamLibrary\steamapps\common\Victoria 3`이다.

하네스는 게임을 켜고 정한 날짜까지 관전한 뒤 종료를 확인하고 자료를 모은다. [실행 스크립트](scripts/Invoke-Victoria3Harness.ps1)는 Windows PowerShell 5.1에서 새 게임을 시작한다. 화면·오류·동작 판정은 [실행 검증](../victoria-3-runtime-qa/SKILL.md), 국가별·연도별 해석은 [관전 분석](../victoria-3-observer-analysis/SKILL.md)에 넘긴다. 모드 수정과 문안 작성은 [모딩](../victoria-3-modding/SKILL.md)과 [문안 작성](../victoria-3-text-writing/SKILL.md)을 따른다.

## 먼저 확인할 기록

- `game/common/defines/00_defines.txt`의 `NGame`에서 `START_DATE`는 `1836.1.1`, `END_DATE`는 `1936.1.1`, `MAX_NUMBER_OF_AUTOSAVES`는 5다. `game/settings_layout.txt`의 `SETTINGS_CATEGORY_SAVE_GAMES`에 `autosave`가 있다.
- `실험/Build.ps1`의 `$stock`과 `$originalHash`, `실험/ENGINE.ko.md`의 빌드, `실험/late1870/campaign/logs/system.log`의 `Exe Git Version`을 대조한다. 이 스크립트는 1.15.3 빌드 `95a042d0b25`의 원본 `binaries\victoria3.exe`와 SHA-256이 같을 때만 시작한다. 업데이트 뒤에는 새 빌드에서 인수와 로그를 다시 확인한다.
- `실험/README.ko.md`와 `실험/Play.ps1`의 일반 플레이에는 격리 인수가 없다. `실험/Observe1870.ps1`은 기존 실험 폴더의 설정을 바꾸며 `content_load.json`이 있으면 중단한다. 실험 폴더의 스크립트는 근거로만 읽는다.
- `game/tools/scripted_tests/scripted_tests.md`에서 실행 방법과 출력을, `game/tools/scripted_tests/italy.txt`에서 실제 키 순서를 확인한다.

**검증 범위** — 이 PC의 1.15.3에서 동아시아 플레이버 팩만 켠 일반 관전은 36초 만에 `1836.1.5`에 도달했다. 임시 모드와 `-scripted_tests`를 더한 관전은 `1836.1.7`까지 돌려 실패 세이브를 확인했다. 모두 종료 코드 0이었으나 DLC는 연결되지 않았다. 장기 관전은 실험 기록에 근거한다.

## 한 번 실행하기

1. 저장소 뿌리에서 아래 명령으로 실행 환경을 검사한다. 이미 있는 로컬 폴더의 절대 경로를 `-WorkRoot`에 넘긴다. 경로에 정션이나 심볼릭 링크가 있으면 실제 대상에 기록할 수 있어 거부한다. 설치 폴더, 모드, 개인용 `문서\Paradox Interactive\Victoria 3` 아래도 거부한다.

```powershell
$script = '.\skills\victoria-3-harness-ops\scripts\Invoke-Victoria3Harness.ps1'
$work = $env:TEMP
& $script -WorkRoot $work -Until '1836.1.5' -CheckOnly
```

2. `-CheckOnly`는 경로·날짜·원본 해시와 자원만 검사한다. 실행 폴더를 만들거나 게임을 켜지 않는다. `Get-Process -Name victoria3,victoria3-grain16,victoria3_win_console`으로 실행 중인 게임이 확인되면 시작하지 않는다. 가용 물리 메모리가 9 GiB 미만이거나 시스템·설치·작업 드라이브 중 하나라도 여유 공간이 3 GiB 미만이어도 시작하지 않는다. 이는 이 하네스의 기준이다. `실험/Bench1870.ps1`은 게임·시스템 드라이브를 검사한다. 하네스는 작업 드라이브도 검사한다.
3. 같은 셸에서 실행한다. 설치 위치가 다르면 `-InstallRoot`에 `binaries`와 `game`이 있는 폴더를 준다. 스킬이 저장소 밖에 있으면 `-ModRoot`에 실제 저장소 경로를 준다. `-Until`의 기본값은 `1836.1.5`다. 첫날 이후 날짜를 앞자리 0 없이 쓴다. `실험/late1870/campaign/ticks.csv`에서 `1836.2.28.18` 다음은 `1836.3.1`이다. 스크립트는 2월 29일을 받지 않는다.

```powershell
$result = & $script -WorkRoot $work -Until '1836.1.5'
$result | Format-List run,modMount,lastTick,reached,exitCode,elapsedSeconds,completed
```

실행할 때마다 `$work\v3-…`를 새로 만든다. 아래에서는 이 폴더를 **실행 폴더**라고 한다. 콘솔에 먼저 찍힌 경로를 기록한다. 실패해서 `$result`를 받지 못해도 이 경로로 찾는다.

## 모드와 실행 인수

`문서\Paradox Interactive\Victoria 3\content_load.json`은 형식만 참고한다. 이 PC의 `mod\East Asia Flavor Pack`은 저장소로 이어지는 링크다. 개인 목록에는 창작마당 모드도 있어 통째로 복사하면 시험 조건이 달라진다.

- 스크립트는 `mod/.metadata/metadata.json`의 `name`이 `East Asia Flavor Pack`인지 확인한다. `userdir\content_load.json`에 `enabledMods`, `disabledDLC`, `enabledUGC` 순으로 배열을 쓴다. 첫 배열에는 `path`에 저장소 절대 경로를 담은 객체 하나를 넣는다. 나머지 둘은 빈 배열이다. 별도 시험 모드를 지정하면 첫 배열 끝에 그 경로를 추가한다.
- `disabledDLC`가 비어 있어도 DLC가 연결됐다는 뜻은 아니다. 네 번 모두 `debug*.log`의 `DLC:` 목록은 18개였지만 `Mounted Data:`의 `/game/dlc/` 경로는 0개였다. `error*.log`에 `Could not find item in store backend.`도 찍혔다. `실험/late1870/campaign/startup.log`에는 18개가 연결됐다. 원인은 확인하지 못했다.
- `실험/Observe1870.ps1`에 맞춰 `userdir\pdx_settings.json`에 `{"game":{"autosave":"yearly","save_on_exit":false,"save_to_cloud":false}}`를 쓴다. 연간 자동 저장을 지정하고 종료 시 저장과 클라우드 저장은 끄도록 요청한다. `실험/late1870/campaign/pdx_settings.json`에는 종료 뒤 클라우드 키가 빠졌다. 입력은 별도로 `settings-input.json`에 남긴다. `실험/late1870/README.ko.md`와 이번 `userdir\logs\debug*.log`에 Steam 초기화 실패 기록이 있다. 로그인한 계정에서 동기화 차단 효과는 확인하지 못했다.

기본 인수의 조합과 순서는 `실험/late1870/campaign/args.txt`와 `실험/runs/stock_b/result.json`에서 확인했다. 아래 표는 각 인수의 근거다.

| 인수 | 쓰임과 근거 |
| --- | --- |
| `-userdir="…\userdir"` | 공백을 포함할 수 있는 절대 경로를 따옴표로 감싼다. `실험/Observe1870.ps1`이 이 경로 아래의 로그와 세이브를 읽는다. `실험/late1870/campaign/startup.log`에는 개인 문서의 `Victoria 3/tools_import` 경로도 보인다. 모든 파일 접근을 차단하는 기능으로 보지 않는다. |
| `-nographics`, `-nosounds` | `실험/ENGINE.ko.md`의 그래픽·음향을 끈 관전 조건이다. 시작 로그에 `Creating Null sound engine`이 찍혔다. 창 숨김은 PowerShell에서 따로 지정한다. |
| `-handsoff`, `-run_until=1836.1.5` | 자동 관전과 종료 날짜다. `실험/Bench.ps1`과 `실험/runs/stock_b/logs/dedicated_server.log`의 목표는 `1836.4.1`이다. 여기서는 날짜만 바꿨다. |
| `-no_notifications`, `-no_crash_reporter` | `실험/late1870/README.ko.md`에 알림 억제가 명시돼 있다. 뒤 인수는 같은 실행 기록에 있다. 충돌 보고 창 억제 효과는 따로 확인하지 못했다. |

기존 세이브를 불러오는 경우는 `실험/Bench1870.ps1`과 `실험/late1870/runs/probe_a/result.json`을 참고한다. 격리 폴더에 `save games\Bench1870.v3`로 복사한 뒤 확장자를 빼고 `-loadsave=Bench1870`을 넣었다. 실행 전후 해시가 같고 첫 틱은 `1870.1.1.6`이었다. 동봉 스크립트에는 불러오기 기능이 없다.

## 진행과 종료 확인

스크립트는 `args.txt`, `run.pid`를 쓰고 약 1초마다 `progress.csv`에 경과 초와 최근 틱을 남긴다. 다른 PowerShell 창에서 출력된 실행 폴더를 열고 다음 명령을 쓴다.

```powershell
Get-Content -LiteralPath '.\progress.csv' -Tail 5
Get-Content -LiteralPath '.\userdir\logs\dedicated_server.log' -Tail 12 -Encoding UTF8
```

- 로딩 중에는 틱이 없을 수 있다. 첫 틱을 본 뒤 같은 값이 180초 동안 이어지면 멈춤으로 판정한다. `-StallSeconds`로 바꾼다. 전체 제한은 로딩을 포함해 기본 900초다. 이 PC에서 `1836.1.7`까지 시험 관전 세 번은 각각 약 47~70초 걸렸다. `실험/late1870/campaign/exit.txt`의 장기 관전은 약 3,191초가 걸렸다. 이 시간을 참고해 `-TimeoutSeconds`를 정한다.
- `stopReason`이 `timeout`이면 전체 제한, `stall`이면 틱 정체, `disk`이면 드라이브 여유가 1 GiB 미만이다. 스크립트는 직접 시작한 프로세스 객체에만 `Kill()`을 호출하고 최대 30초간 종료를 기다린다. 종료를 확인하지 못했으면 폴더를 보존한다. PID는 재사용될 수 있으므로 `run.pid`만 보고 종료하지 않는다.
- 감시 중 예외가 나면 `stopReason`에 예외 문구가 그대로 남는다. 빈 문자열인데 `completed`가 거짓이면 `exitCode`, `reached`, `modMount`와 별도 시험 모드의 `testModMount`를 확인한다.
- 종료 코드 0과 정확한 목표 자정 행을 함께 확인한다. `Processing Tick: 1836.1.5` 뒤에 `.6`이 붙은 행만으로는 자정 도달을 판정하지 않는다. `실험/late1870/runs/frame6_b/logs/dedicated_server.log`에는 목표 `1870.4.1` 다음에 `1870.4.1.6`도 있다. 그래서 `reached`와 실제 마지막 `lastTick`을 따로 남긴다.
- 모드 경로는 `startup.log`가 있으면 먼저 보고 `userdir\logs\debug*.log`도 확인한다. `Mounted Data:` 뒤 경로가 저장소와 일치해야 한다. 이번 실행에서는 `mod/events/eafp_ryukyu_events.txt`의 `eafp_ryukyu.4`도 디버그 로그에 찍혔다. `실험/late1870/campaign/logs/debug.1.log`에는 `content_load.json`이 없다는 메시지와 빈 `Mod:`가 있다. 이처럼 바닐라만으로도 목표까지 갈 수 있다.

## 스크립트 시험 실행

`-ScriptedTests`를 붙이면 `-scripted_tests`를 전달한다. `game/tools/scripted_tests/scripted_tests.md`는 명령줄 이름을 붙임표 없이 적었다. 실제 실행에서는 앞에 붙임표를 붙여 임시 모드의 시험을 작동시켰다. 일반 관전과 별도 실행이므로 자원 조건을 다시 확인한다.

```powershell
$result = & $script -WorkRoot $work -Until '1836.1.7' -ScriptedTests
```

- 문서의 콘솔 명령은 `scripted_tests`다. 다시 입력하면 꺼진다. 문서는 기본 동작을 실패 다음 날 저장으로 설명한다. 콘솔 옵션은 `scripted_tests before`, `scripted_tests none`이다. 명령줄 이름 `no_save_after_failed_test`는 실패 다음 날 저장을 끈다. `save_before_failed_test` 설명도 다음 날 저장을 끈다고 적혀 있어 사전 저장 동작은 확인하지 못했다. 스크립트는 둘 다 붙이지 않는다.
- 문서의 `Output`에 따르면 시험이 끝나면 문서 폴더에 텍스트 파일이, 게임 `binaries` 폴더에 XML이 생긴다. 이번 짧은 실행에서는 `userdir\tests.txt`에 `Tests:` 한 줄만 남았다. `binaries`에 XML은 없었다. 전체 결과의 파일명과 내부 형식은 확인하지 못했다.
- 설치 폴더에 XML을 쓰지 않도록 시험 때만 실행 폴더의 `binaries`에 원본 실행 파일과 DLL 등을 복사한다. 설치 폴더의 `clausewitz/`, `jomini/`, `platform_specific_game_data/`, `game/`은 임시 정션으로 연결한다. 종료 후 복사한 파일과 정션을 제거하고 시험 결과는 남긴다.
- `debug*.log`에 `path is over 250 characters long`이 찍히면 게임이 해당 자산을 건너뛴다. 실제로 Windows의 짧은 파일 이름만 써도 이 오류가 남았다. 스크립트는 시험용 실행 폴더 경로가 64자를 넘으면 `subst.exe`로 빈 드라이브 문자를 잠시 연결한다. 64자는 하네스가 둔 여유 기준이다. 종료 뒤 연결 대상이 이번 실행 폴더일 때만 해제한다. 드라이브 문자가 없으면 짧은 작업 경로를 쓴다.
- `game/tools/scripted_tests/`의 활성 파일은 `springtime.txt`(1860년), `germany.txt`와 `italy.txt`(1900년), `ip3.txt`(1910년)다. 네 파일에 총 13개 사례가 있다. `test.txt`는 전부 주석이다. 1836년 며칠만 돌리면 이 묶음들의 종료일에 닿지 않는다. 네 기한을 모두 포함하려면 `1910.1.1`까지 진행할 시간과 디스크를 확보한다. 결과가 비어 있으면 시험 통과로 기록하지 않는다.

파일 하나가 묶음 하나다. 맨 앞의 `last_date`는 그 묶음의 기한이다. `tests` 안의 키가 사례 이름이다.

```txt
# 출처: game/tools/scripted_tests/italy.txt
last_date = "1900.1.1"

tests = {
	ITA_formed = {
		acceptable_fail_rate = 0.0
		success = {
			exists = c:ITA
		}
		fail = {
			game_date > "1900.1.1"
		}
	}
}
```

아래 틀의 날짜와 조건을 채운 뒤 별도 시험 모드 뿌리의 `tools/scripted_tests/my_test.txt`로 저장한다. 모드 파일은 UTF-8 BOM과 CRLF로 쓴다. `-TestModRoot`에 그 모드의 절대 경로를 주고 `-ScriptedTests`와 함께 쓴다. `.metadata/metadata.json`도 필요하다. 시험 모드 경로가 로그에 찍혀도 시험 파일이 읽혔는지는 사례 이름으로 따로 확인한다.

```txt
# 견본
last_date = "1836.1.5"

tests = {
	my_test = {
		acceptable_fail_rate = 0.0
		success = {
			# 성공 조건
		}
		fail = {
			# 실패 조건
		}
	}
}
```

문서상 `acceptable_fail_rate`의 기본값은 0.0이다. 결과에 붙는 정보로 판정에는 영향을 주지 않는다. 그 뒤에 넣는 `run_count`는 기본 1회다. 성공과 실패만 세고 매번 이전 결과를 덮어쓴다. 음수는 횟수 제한을 없앤다. 매일 `success`를 먼저 보므로 같은 날 둘 다 참이면 성공한다. 기한까지 어느 쪽도 참이 아니면 `skipped`다. 위 이탈리아 사례의 `game_date > "1900.1.1"`은 기한이 지난 뒤에야 참이 된다. 기한 내 실패를 기록하려면 그 전에 참이 될 수 있는 조건을 넣는다.

### 임시 시험 모드로 글자 세이브 얻기

1. 저장소 밖의 `$work\my_test_mod`에 `mod/.metadata/metadata.json`과 같은 구조의 `.metadata/metadata.json`을 만든다. 이번에는 `name`을 `my_harness_probe`로, `picture`를 빈 문자열로 바꿨다.
2. 그 아래 `tools/scripted_tests/my_harness_probe.txt`에 위 틀의 날짜를 유지하고 사례 이름을 `my_eafp_harness_probe`로 쓴다. `success`에는 `always = no`, `fail`에는 `game_date > "1836.1.1"`을 넣는다. `game/tools/scripted_tests/test.txt`의 주석 사례처럼 실패를 유도해 저장 기능을 확인한다.
3. 다음 명령으로 시험을 실행한다. `-DebugMode`를 붙이면 설치 폴더 `launcher/launcher-settings.json`의 `alternativeExecutables`에 나온 `-debug_mode`를 추가한다.

```powershell
$testMod = Join-Path $work 'my_test_mod'
$result = & $script -WorkRoot $work -Until '1836.1.7' -ScriptedTests -TestModRoot $testMod
$result.saves | Format-List
```

세 번 모두 `userdir\save games\TEST_FAIL_my_eafp_harness_probe_2 January, 1836.v3`가 생겼다. 고유한 사례 이름으로 임시 모드의 시험 파일을 읽었음을 확인했다. 내부 날짜는 실패 조건이 처음 참이 될 수 있는 `game_date=1836.1.2`였다. 문서의 설명만 보고 하루를 더하지 말고 파일 안의 날짜를 확인한다.

`-debug_mode`를 뺀 두 번과 넣은 한 번 모두 ZIP 압축이 없었다. 첫 줄이 `SAV`로 시작하고 다음 줄이 `meta_data={`인 글자 세이브였다. 이 결과는 시험 실패로 생긴 세이브에 한한다. 일반 자동 저장에서 이 인수로 글자 형식을 얻는다는 설명은 아직 가설이다.

`실험/late1870/saves/Victoria3-Observer-1870.1.1.0.v3`처럼 `SAV`로 시작하는 ZIP도 있다. 세이브를 지우기 전에 Python의 `zipfile.is_zipfile(path)` 결과와 첫머리를 실행 폴더의 `save-format.txt`에 남긴다.

## 자료 보관과 마무리

- `result.json`에서 `completed`가 참인지 확인한다. 이는 중단 사유 없이 종료 코드 0, 목표 행, 요청한 모드 경로를 모두 확인한 관전이다. `scriptedTestsRequested`는 인수 전달 여부만 뜻한다. 시험 판정에는 해당 사례의 결과가 필요하다.
- `dlcMounts`에는 연결된 DLC 폴더 이름만 남는다. 비면 경고하되 `completed`는 바꾸지 않는다. 두 실행의 `dlcMounts`가 같아야 비교할 수 있다. 빈 목록이면 `has_dlc_feature` 등 DLC 조건이 있는 저널·사건·법은 미검증으로 남긴다. 해당 항목은 [실행 검증](../victoria-3-runtime-qa/SKILL.md)에 넘겨 Steam에서 정상 실행한 게임으로 확인한다.
- 실행 폴더째 보존하면 `userdir\logs`의 번호가 붙은 이전 로그와 현재 로그, `userdir\save games`의 남은 `.v3`가 함께 모인다. `result.json`의 `saves`에 파일 이름·크기·SHA-256을 남긴다. `실험/late1870/campaign/annual.csv`의 첫 연간 저장은 `1837.1.1.0`이다. 1836년 며칠만 관전하면 세이브가 없을 수 있다.
- 해마다 보존해야 하면 종료까지 기다리지 않는다. 바닐라는 최근 자동 저장 5개만 유지한다. 동봉 스크립트의 목록에는 종료 때 남은 파일만 들어간다. `실험/late1870/capture.py`의 `capture`는 원래 실험 폴더에 쓰고 여섯 해만 복사하므로 코드만 참고한다. 별도 수집기를 만들 때는 입력을 이번 `userdir\save games`로, 출력을 이번 실행의 보관 폴더로 바꾼다. 연도 필터를 빼고 쓰기가 끝난 `autosave*.v3`를 날짜별로 복사한 뒤 해시를 대조한다. 기존 `exit.txt` 대신 이번 실행의 종료와 `result.json`을 확인한다.
- 프로세스가 끝나고 필요한 자료를 보존한 뒤에만 이번 실행의 `userdir\shadercache`, `tmp`, 필요 없어진 시험 세이브를 지운다. 절대 경로가 이번 실행 폴더 안인지 확인한다. 링크나 정션이 남아 있으면 그 아래로 들어가 지우지 않는다. 설치 원본, 개인 플레이셋·세이브, 모드 링크와 그 대상, `실험/`, 다른 실행 폴더는 건드리지 않는다.

여러 에이전트가 함께 일할 때는 한 명만 게임을 켠다. 같은 Windows 세션의 중복 실행은 스크립트도 막는다. 작업자마다 폴더를 나누고 차례가 오면 가용 메모리와 실행 중인 게임을 다시 확인한다.
