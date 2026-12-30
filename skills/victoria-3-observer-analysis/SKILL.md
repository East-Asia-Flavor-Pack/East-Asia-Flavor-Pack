---
name: victoria-3-observer-analysis
description: Victoria 3 동아시아 플레이버 팩의 AI 관전 결과를 국가별·연도별로 비교할 때 쓴다. victoria-3-observer-analysis에서 observer run, save game, logs, scripted_tests 자료로 개항 시기, 내전 결과, 저널 발생률과 완료율을 판정한다. 관전 실행은 harness-ops로 넘긴다.
---

# Victoria 3 관전 결과 분석

`game/`은 바닐라 `game` 폴더, `mod/`는 저장소 뿌리다. 아래 사례는 1.15.3에서 확인했다.

AI 관전에서 **어느 나라에 무엇이 언제 일어났고 몇 판에서 재현됐는지** 비교한다.

- 관전·시험 실행과 자료 수집은 `victoria-3-harness-ops`, 오류 재현은 `victoria-3-runtime-qa`, 수치 조정 검토는 `victoria-3-balance-qa`에 맡긴다.
- [기존 구현](../victoria-3-modding/SKILL.md)에서 지표를 찾는다. 집계용 변수를 새로 넣지 않는다. 문안은 [현지화 지침](../victoria-3-text-writing/SKILL.md)을 따른다.

## 먼저 질문과 판정 기준을 정한다

나라, 시작 조건, 기한과 첫 발생 기준을 정한다. “1836년에 쇄국으로 시작한 조선이 1880년 1월 1일까지 쇄국 계열 법을 벗어난 비율은 변경 전후에 얼마나 달라졌나?”처럼 묻는다.

| 물음 | 먼저 열 파일과 판정 기준 | 잘못 세기 쉬운 경우 |
| --- | --- | --- |
| 조선이 언제 개항했나 | `game/common/history/countries/`와 `mod/common/history/countries/`의 `kor - korea.txt`에서 `c:KOR`가 `law_isolationism`으로 시작함을 확인한다. `game/common/laws/01_trade_policy.txt`의 `lawgroup_trade_policy`에서 쇄국 계열을 처음 벗어난 때를 개항의 대리 지표로 삼는다. | `law_canton_system`과 `law_sakoku`에는 `parent = law_isolationism`이 있다. `mod/common/laws/eafp_trade_policy.txt`의 `REPLACE:law_canton_system`은 이 부모를 유지한다. `law_sakoku`는 바닐라 정의를 쓴다. 변형을 놓치면 쇄국 중에도 개항으로 센다. |
| 청의 태평천국 내전은 어떻게 끝났나 | `game/common/journal_entries/00_taiping.txt`의 `je_taiping`과 `mod/common/journal_entries/eafp_00_taiping.txt`의 `REPLACE:je_taiping`을 대조한다. 발발 후 `c:TPG`가 사라지면 완료 분기가 `heavenly.5`를 부른다. 태평천국이 남아 휴전하면 모드의 실패 분기가 `je_taiping_truce_chi`를 추가한다. | 이 휴전 저널은 `timeout = 180` 뒤 `je_taiping`을 다시 추가한다. 첫 휴전과 최종 결과를 나눠 적는다. 발발 기록 없이 태평천국이 없다는 사실만으로는 미발생과 진압을 구분할 수 없다. |
| 일본에서 황실이 언제 승리했나 | `game/common/journal_entries/00_meiji_restoration.txt` 및 `mod/common/journal_entries/eafp_00_meiji_restoration.txt`의 `je_meiji_restoration_imperial_victory_header` 분기와 `meiji.1` 호출을 찾는다. 일본의 저널 시작 때 호출하는 `ep2_meiji.1`과 구분한다. | 무효 분기도 `japan_restoration_complete`를 설정한다. `mod/common/journal_entries/eafp_japan.txt`의 `je_bakufu_kaikaku`에서 `kogi_yoron`을 설정하는 결말은 `japan_emperor_restored`까지 함께 설정한다. 두 변수만 남았다면 황실 승리 여부는 미정이다. |

`mod/common/journal_entries/eafp_korean_reformation.txt`의 `je_korean_reformation_diplomacy`는 개항 외에도 전통주의·국경 폐쇄 계열 폐지, 독립, 승인, `completed_je_korean_foreign_mission`을 요구한다. 완료 효과가 설정하는 `completed_je_korean_reformation_diplomacy`를 추적한다. 시작 전에 있던 값은 새 완료에서 뺀다.

## 비교할 판과 기간을 맞춘다

`실험/`은 설치 폴더의 `engine-lab/late1870/`, `문서/`는 `Documents/Paradox Interactive/Victoria 3/`다. `engine-lab/README.ko.md`와 `실험/README.ko.md`에서 새 게임과 재개를 구분한다.

1. 빌드, 모드 판본·순서, DLC, 게임 규칙, 북마크 또는 입력 해시, 관전 여부와 개입, 목표일을 적는다. `실험/campaign/`의 `logs/code_revisions.log`에서 `game_branch: release/1.15.3`과 `game_hash_short: 95a042d0b25`를 확인했다. `args.txt`와 `startup.log`의 `Mounted Data`도 맞춘다. 이 사례는 Steam 초기화에 실패했다. 경로만으로 DLC 권한을 알 수 없다. `victoria-3-harness-ops`로 돌린 판은 `result.json`의 `dlcMounts`를 옮겨 적고, 비어 있으면 `has_dlc_feature` 등 DLC 조건이 있는 저널·사건·법의 발생 여부를 미상으로 둔다. 저널의 `dlc` 필드는 배지 표시이므로 기준으로 삼지 않는다. 모드의 `dlc = dlc_eafp`도 마찬가지다.
2. A와 B는 검토할 변경만 달리한다. 시작 시드가 기록됐다면 함께 적는다. 같은 저장에서 갈라진 두 경로는 짝지어 비교한다. 연도별 저장과 재개에도 출발점을 표시한다.
3. `실험/runs/stock_b/result.json`에서 `exit`가 0이고 `failure`가 비었는지 본다. `input_sha256`과 `after_sha256`은 입력 파일의 전후 해시다. `실험/runs.csv`의 21회는 같은 1870년 입력을 반복했으므로 독립 21판으로 세지 않는다. `engine-lab/runs/stock_a/`는 1836년 별도 실험이다.
4. `실험/campaign/ticks.csv`의 `time,tick` 중 `tick`이 게임 날짜다. `audit.py`의 `tickdate`처럼 평년 365일, 하루 네 틱으로 순서를 점검한다. `Processing Tick: 1870.4.1`처럼 빠진 시는 0으로 채우고 연·월·일·시를 정수로 비교한다. `measure.py`는 `observed.csv`의 `tick` 열을 `logs/dedicated_server.log`와 대조한다. 21회 중 3회는 한 틱 더 갔어도 360번째인 1870년 4월 1일 0시까지 비교했다.
5. 양쪽에 자료가 있는 날짜끼리 비교하고 중단 건수와 사유를 남긴다. `audit.py`와 `measure.py`는 집계 파일을 쓰므로 보관 폴더에서 실행하지 않는다.

## 자료마다 확인할 수 있는 범위

- **게임 로그** `문서/logs/game.log`의 `Script system error!`는 `Error`와 `Script location`까지 읽는다. `already has a journal entry`는 중복, `실험/runs/stock_b/logs/game.log`의 `Events loaded`는 정의 로드 기록이다. 둘 다 발생 건수에서 뺀다.
- **메시지 본문의 날짜**를 본다. `game/common/on_actions/00_code_on_actions.txt`의 `on_election_campaign_start`와 `on_election_campaign_end`가 `debug_log`로 날짜와 국명을 쓴다. `실험/runs/stock_b/logs/debug.log`에서 `[23:45:21]`은 기록 시각이고 `January 4, 1870: Election Campaign Started - Sweden`에 게임 날짜가 있다. `실험/campaign/logs/dedicated_server.5.log`는 1840년, `실험/campaign/ticks.csv`는 1836년부터다. 잘린 기간은 미상으로 둔다.
- **자동 통계**인 `문서/logs/custom_automated_stats*.log` 6개에서 `[AUTOMATION_SINGLE_STAT][이름]:[값]` 49건을 확인했다(2026-12-30). 한 파일에도 `time-to-reach-ingame-idler`가 반복된다. `실험/campaign/logs/custom_automated_stats.log`에는 `[AUTOMATION_STATS][RAM Usage][Year][MiB]:[5076][1837]`처럼 지표·주기·단위 뒤에 값과 연도가 온다. 연간 11종은 메모리와 처리 시간이다. 여기서 국가별 경제나 판 수를 구할 수 없다.
- **세이브 목록**인 `실험/campaign/annual.csv`에는 `date,size,sha256` 순으로 1837~1870년 34건이 있다. `실험/saves/`에는 1837·1840·1850·1860·1869·1870년만 남았다. 목록에는 국가별 수치가 없다. `game/save_game_analysis.txt`의 `"database"`에는 숨기는 이유와 `hidden=yes`만 있다.
- **시험 결과**는 `game/tools/scripted_tests/scripted_tests.md`의 `Output`에 따르면 문서 폴더에 텍스트로, 설치 폴더 `binaries/`에 XML로 남는다. `binaries/`, `문서/`, 두 실험의 `runs/`에서 결과 XML을 찾지 못했다. 파일명과 내부 구조, 판정 날짜 유무는 확인하지 못했다. 실물을 받으면 루트와 자식의 이름·속성을 읽고 시험 키별로 텍스트와 맞춘다. 누락과 `skipped`를 구분하고 날짜가 없으면 통과일을 비운다.

## 세이브 복사본에서 국가별 값 읽기

`.v3`와 `SAV` 머리글만으로 압축 여부를 알 수 없다. [국가별 추출 예제](references/my_country.py)는 임시 복사본을 만들어 `zipfile.is_zipfile`로 ZIP을 먼저 가려낸다. 국가별 값이 필요하면 관전 전에 [victoria-3-harness-ops](../victoria-3-harness-ops/SKILL.md)로 같은 설정에서 글자 세이브가 나오는지 확인한다.

- `실험/saves/Victoria3-Observer-1870.1.1.0.v3`(22,129,996바이트)는 ZIP 안의 `gamestate`가 바이너리다. `실험/capture.py`의 `check_save(path)`로 복사본의 ZIP 무결성, 안팎 날짜(`1870.1.1.0`)와 목록 해시를 대조했다. 바이너리 국가 값 해석법은 확인하지 못했다. 예제는 ZIP에서 멈춘다. 같은 판의 텍스트 저장이나 검증된 판독 결과가 필요하다.
- `문서/save games/`의 `EAFP_01_만주 정책.v3`와 `autosave.v3` 복사본은 압축 없이 `SAV` 첫 줄 다음에 `meta_data={`가 나오는 텍스트였다. 예제는 이 탭·LF 배열에 맞췄다. 다른 형식이면 복사본에서 구조를 다시 확인한다.

저장소 뿌리에서 파일, 태그, 저널 키, 국가 변수명 순으로 넘긴다. 아래에서는 법 중 쇄국법만 남긴다.

```powershell
$docs = [Environment]::GetFolderPath('MyDocuments')
$save = Join-Path $docs 'Paradox Interactive\Victoria 3\save games\EAFP_01_만주 정책.v3'
python -B .\skills\victoria-3-observer-analysis\references\my_country.py $save KOR je_korean_regent eafp_var_je_regent_regnal_year |
    Where-Object { $_ -notmatch '^law ' -or $_ -match ' law_isolationism ' }
```

77,100,208바이트였던 복사본의 출력이다. 두 텍스트 파일은 추출 검사용으로만 썼다.

```text
1836.1.1 KOR 162
gdp 1836.1.1 1 3157692.7044
literacy 1836.1.1 1 0.06273
law 14959 law_isolationism 1836.1.1 law_mercantilism
je_korean_regent [('32', 'yes', '1836.1.1')]
eafp_var_je_regent_regnal_year [{'type': 'value', 'identity': '300000'}]
```

1. `meta_data.game_date`와 최상위 `date`를 맞춘다. `country_manager.database`에서 `definition="KOR"`, `is_main_tag=yes`인 항목을 찾고 `dead=yes`는 뺀다. 후보가 하나일 때만 그 번호로 연결한다. 다른 저장에서 162를 재사용하지 않는다.
2. `gdp`와 `literacy`의 `channels` 0번에서 `date`, `index`, `values`를 읽는다. `index`가 값 개수와 같을 때만 배열 끝값을 쓴다. 다르거나 위 시작본의 프랑스처럼 `channels`가 없으면 미상이다. `count`는 배열 길이가 아니다. 1846년 1월 1일 자동 저장본(`autosave.v3`, 2026-12-30 확인)의 조선은 둘 다 1845년 12월 20일, 88개였다. 끝값은 국내총생산 6046297.01676, 문해율 0.35402(35.402%)였다. 저장일의 실시간 수치와 같은지는 확인하지 못했다.
   - `EAFP_09_군벌 시대.v3`와 `조선_1836_02_01.v3` 모두 일본의 `literacy`는 `date=1836.1.1`, `index=1`, `values={ 0 }`이었다. 이 0을 기준선으로 삼으면 증가 폭이 부풀려질 수 있으므로 후속 기록과 대조한다.
3. `laws.database`에서 `country`가 일치하고 `active=yes`인 행을 고른다. 법 ID, `law`, `activation_date`, `replace` 순으로 출력한다. 자동 저장본의 조선은 `law_free_trade`가 `1841.7.2`에 발효됐고 쇄국법에도 예전 날짜가 남아 있었다. 현행법 발효일만으로 첫 개항일을 확정하지 않는다.
4. `journal_entry_manager.database`에서 `type`과 `country`로 저널 ID, `active`, `date_added`를 찾는다. 자동 저장본의 일본은 `je_meiji_restoration`이 `active=no`인데도 `date_added=1836.1.1`이었다. 날짜만으로 활성화나 완료를 판정할 수 없다. `country`가 없으면 공동 저널 후보로 따로 출력한다. 같은 저장의 `je_canada`에는 `involved_countries`가 있었고 활성인 `je_concessions_in_china`에는 없었다. `game/common/journal_entries/00_canada_australia.txt`와 `mod/common/journal_entries/eafp_concessions_in_china.txt`의 `should_be_involved`도 대조한다.
5. 국가의 `variables.data`에서 바깥 `flag`로 이름을 찾는다. 안쪽 `data`에서 `type`과 그에 딸린 `identity`, `flag` 또는 `key`를 보관한다. 전역·저널 변수와 구별한다. `mod/common/history/countries/`의 `kor - korea.txt`에서 재위 연수는 `value = 3`이고 위 시작본의 원시값은 300000이다. 이 배율을 불리언이나 주 ID에 적용하지 않는다. `[]`는 일치 항목 없음, `[{}]`는 이름만 맞고 읽은 값이 없음, 법의 `None`은 필드 누락이다. 자료형만 남은 변수도 있어 일괄적으로 0을 채우면 안 된다.

## 관전 질문을 시험으로 적기

`game/tools/scripted_tests/`에서는 종료일이 비슷한 시험을 `.txt` 하나에 묶는다. 다섯 파일 중 `test.txt`는 전부 주석이다. `ip3.txt`는 UTF-8 BOM과 LF, 탭을 쓴다. 모드에서는 같은 상대 폴더에 UTF-8 BOM과 CRLF로 저장한다. `victoria-3-harness-ops`의 1.15.3 실행에서 임시 모드의 `tools/scripted_tests/`에 둔 시험이 읽힌 것을 확인했다. 새 시험도 그 스킬로 실행해 시험 이름이 나오는지 확인한다. 짧은 실행에서는 실패 세이브의 파일 이름에만 나왔다.

`game/common/journal_entries/05_austria_journal_entries.txt`의 저널을 묻는 사례다. `mod/documentation/triggers.log`에서 `has_journal_entry`는 해당 종류가 하나 이상 활성인지 본다. `game_date` 예문은 `current_game_date`라고 썼으나 실제 시험의 철자를 따른다.

```
# 출처: game/tools/scripted_tests/ip3.txt
last_date = "1910.1.1"

tests = {
# (생략)
	AUS_neo_absolutism_spawned = {
		acceptable_fail_rate = 0.0
		success = {
			c:AUS ?= {
				has_journal_entry = je_austrian_neo_absolutism
			}
		}
		fail = {
			game_date > "1900.1.1"
		}
	}
# (생략)
}
```

`my_journals.txt`의 빈 틀이다. 사례 이름이 결과 키다. 모드에 넣을 때는 새 파일명과 시험 이름의 `my_`만 `eafp_`로 바꾼다. 태그와 날짜는 대상에 맞추고 저널 키는 기존 정의를 그대로 쓴다. 조선의 외교 개혁은 `my_journal_entry` 자리에 `je_korean_reformation_diplomacy`를 넣는다. 완료는 별도 사례에서 `has_variable = completed_je_korean_reformation_diplomacy`로 검사한다.

```
# 견본
last_date = "1910.1.1"

tests = {
	my_journal_spawned = {
		acceptable_fail_rate = 0.0
		success = {
			c:KOR ?= {
				has_journal_entry = my_journal_entry
			}
		}
		fail = {
			game_date > "1900.1.1"
		}
	}
}
```

- `scripted_tests.md`에 따르면 매일 `success`부터 본다. 같은 날 둘 다 참이면 통과한다. 위 틀에서 1900년 1월 2일 처음 활성화돼도 통과할 수 있다. 1일까지로 한정하려면 `success` 안의 국가 조건 앞에 `game_date <= "1900.1.1"`도 둔다.
- `last_date`까지 어느 쪽도 성립하지 않으면 `skipped`다. `italy.txt`는 종료일이 `fail`에서 비교하는 날짜와 같아서 그날까지는 엄격한 `>`가 참이 되지 않는다.
- `acceptable_fail_rate`는 기본 0.0인 분석용 메타데이터다. 판정에 영향을 주지 않는다. `run_count`는 기본 1이며 음수면 계속 반복한다. 통과와 실패만 횟수에 들어가고 새 결과가 앞 결과를 덮어쓴다. 여러 판의 비율은 판마다 보관한 결과로 구한다.

## 집계와 결론

1. 한 판에 같은 저널이 여러 번 열리면 첫 활성과 최초 목표 결말을 각각 한 번 센다. 반복 횟수는 별도 열에 둔다. 시작부터 활성인 경우를 새 발생에 넣을지 미리 정한다. 중간 기록 없이 두 저장 사이에서 열렸다 닫힐 수 있었다면 미발생 판정을 보류한다.
2. 발생률은 **기한 내 발생 판 수 / 발생 여부를 아는 대상 판 수**다. 완료율은 **기한 내 목표 결말을 확인한 판 수 / 발생한 판 중 기한 내 완료 여부를 아는 판 수**다. 기한까지 진행 중이면 기한 내 미완료다. 일찍 중단된 판은 아직 판정할 수 없는 항목만 미상으로 둔다. 분모가 0이면 계산하지 않는다.
3. 예컨대 대상 12판 중 발생 여부 미상 2판, 발생 6판, 그중 결말 미상 1판, 완료 3판이면 발생률은 6/10, 완료율은 3/5다. 미상까지 고려하면 전체 발생 비율은 6/12~8/12다. 미상이 한 조건에 몰렸다면 관찰된 비율만으로 우열을 가리지 않는다.
4. 한 판은 그 경로가 한 번 나타났다는 근거다. 발생 확률이나 변경의 원인까지 뒷받침하지 않는다. 독립 10판의 5/10은 한 판으로 10%p가 바뀐다. 이항 비율의 윌슨 95% 신뢰구간도 약 24~76%다. 두 조건의 분자·분모와 차이(%p)를 함께 적는다. 같은 출발점을 짝지었다면 A에서만, B에서만 발생한 쌍도 각각 센다.
5. 연도별 값은 같은 시점·단위로 맞춰 판 수, 중앙값과 범위를 낸다. 사건 날짜가 두 저장 사이에 있으면 `(마지막 미발생일, 첫 확인일]`로 쓴다. 발생한 판의 시기와 기한까지 미발생한 판 수를 함께 적는다. 역사와 비교할 때는 근거 문헌, 사건의 정의와 기준 연도를 적고 관찰 연도에서 기준 연도를 뺀다. 조약 체결과 법 변경처럼 기준이 다르면 그 차이를 설명한다.
6. 튀는 값은 해당 판의 직전·직후 저장, 국가 ID와 태그, 내전·병합, 법 발효일, 통계 기록일, 변수 자료형과 오류 로그를 다시 확인한다. 추출 오류는 고쳐 다시 집계한다. 실제로 드문 경로는 남기고 그 판을 뺐을 때 결론이 바뀌는지 적는다.

## 결과표와 보고 양식

한 행에 한 판의 한 나라를 기준일별로 적는다. 증거 칸에 파일과 키를 남긴다.

```text
조건 | 판 ID | 출발점·쌍 | 기준일 | 실제 마지막 틱 | 태그·국가 ID | GDP·기록일 | 문해율·기록일 | 현행법·발효일 | 저널 키·첫 활성 구간 | 결말·확인일 | 변수·자료형·원시값 | 증거 | 미상·제외 사유
     |       |           |        |        |      |      |      |      |      |      |      |      |
```

```text
물음과 관찰 기한
A와 B의 변경점, 공통 조건과 남은 차이
조건별 독립 판 수, 짝 수, 중단·미상·제외 건수와 이유
발생률과 완료율(각각 분자/분모), 차이(%p)와 불확실성
발생 시기·국가별 추세, 역사 기준과 출처, 차이
이상값이 나온 판의 경로와 재확인한 파일·키
확인된 사실, 남은 가설, 추가 판이 필요한 이유
```

끝으로 추출한 날짜·국가 ID와 법·저널·변수 한 건씩을 복사본과 대조한다. 예시 파일이면 위 여섯 줄이 일치해야 한다. 지표·조건·나라·기한별로 판 ID를 한 번씩 센다. 발생·미발생·미상 합계는 대상 판 수와, 완료·기한 내 미완료·결말 미상 합계는 발생 판 수와 맞아야 한다. 맞지 않는 수치와 근거 없는 날짜는 결론에서 뺀다.
