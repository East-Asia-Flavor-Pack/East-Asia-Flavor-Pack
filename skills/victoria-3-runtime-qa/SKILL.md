---
name: victoria-3-runtime-qa
description: Victoria 3 동아시아 플레이버 팩에서 버그를 재현하거나 변경 후 동작을 검증할 때 쓴다. victoria-3-runtime-qa는 logs/error.log와 game.log, 콘솔과 디버그 결단으로 저널·이벤트·GUI·현지화·초상화를 점검한다. runtime QA, console, save/load, switch country, scripted tests 결과 판정에 쓴다.
---

# Victoria 3 런타임 QA

`game/`은 바닐라 1.15.3의 `game` 폴더, `mod/`는 저장소 뿌리다. `logs/`와 `console_history.txt`는 시험에 쓴 사용자 폴더를 기준으로 읽는다.

## 무엇을 판정할까

대상 국가, 발동 시점과 횟수를 확인한다. 화면을 못 봤다면 표시와 조작은 **미확인**이다. 과거 로그의 오류와 이번 변경의 판정을 구분한다.

- 게임 실행·종료, 격리 폴더 준비, 로그·저장본 수집과 `scripted_tests` 실행은 `victoria-3-harness-ops`에 맡긴다. 수치의 적절성은 `victoria-3-balance-qa`, 장기 관전 결과 해석은 `victoria-3-observer-analysis`에서 다룬다.
- 실행 전에는 [기존 검증 절차](../victoria-3-modding/references/validation.md)로 키, 참조, 인코딩을 확인한다. 수정할 때는 [기존 동작과 상태를 재사용하는 원칙](../victoria-3-modding/SKILL.md#required-reuse-existing-systems-and-minimize-new-state)을 따른다. 확인용 변수를 게임에 덧붙이지 않는다.

## 같은 상황을 비교하는 순서

1. 바뀐 키와 호출부를 열어 **시작 조건, 조작, 기대 결과, 확인할 날짜**를 적는다. 같은 저장본에서 조건 하나만 바꿔 비교한다. 예를 들어 막대가 다 찬 직후와 마지막 버튼을 누른 뒤를 구분한다.
2. 게임 빌드, DLC, 언어, 디버그 상태, 국가, 시작일, 진행 기간과 조작을 맞춘다. 모드 없이 한 번, 이 모드만 켜고 한 번 확인한다. 모드 전용 기능은 수정 전후 버전에서도 비교한다. 모드 전용 저장본은 해당 모드에서만 연다.
3. 실행마다 새 게임 시작, 화면 열기, 툴팁 표시, 클릭, 날짜 진행, 다시 불러온 시점의 **실제 시각과 게임 날짜**를 함께 적는다. 조작 직전 상태를 별도 이름으로 저장한다. 강제로 만든 상황은 자연 진행과 나눠 기록한다.
4. 실행별로 보관한 로그에서 첫 오류와 뒤따르는 호출 경로를 묶는다. 시각과 줄 번호를 제외한 **오류 문구·대상 키·호출 파일·재현 단계**를 맞춰 발생 횟수를 비교한다. 같은 문구라도 호출부가 다르면 별개로 조사한다. 오류 한 건이 여러 로그에 복사됐는지도 본다.
5. 수정 뒤에는 같은 시작 상태에서 실패한 동작과 반대 조건을 다시 시험한다. 과거 저장에서만 생기는 문제는 새 게임 결과와 분리한다.

| 관찰 결과 | 보고할 범위 |
| --- | --- |
| 바닐라에서도 같은 단계에 같은 호출 경로로 재현 | 모드에서 횟수나 피해가 늘었는지 기록한다. |
| 모드만 켜면 재현되고 끄면 사라짐 | 모드 관련 후보. 수정 전에는 없고 적용 후에 반복되면 이번 변경을 조사한다. |
| 다른 모드를 함께 켰을 때만 재현 | 조합과 로드 순서를 적고 각 모드를 단독으로 비교한다. |
| 바닐라 경로만 보이거나 대조 실행이 없음 | 원인 미확인. `eafp_` 유무만으로 책임을 정하지 않는다. |

## 로그에서 확인할 수 있는 것

일반 사용자 폴더는 `%USERPROFILE%\Documents\Paradox Interactive\Victoria 3`이다. 실행 직후 [파일별 용도와 실제 오류 줄](references/errors.md)을 열고 해당 실행 폴더에서 검색한다. 사용자 경로와 계정 정보는 보고서에서 지운다.

- `system.log`와 `code_revisions.log`로 빌드를 확인한다. `error.log`와 `game.log` 양쪽에서 `Script system error!`를 찾는다. `game.log`의 이벤트 등록 기록만으로 실제 발생을 판정하지 않는다.
- `gui.log`의 중복 등록, `warning.log`의 이름 충돌, `debug.log`의 전환과 오류를 대조한다. `dedicated_server.log`의 `Processing Tick`으로 진행 날짜를 맞춘다.
- 번호가 붙은 `error.1.log` 등이 같은 실행의 앞부분일 수 있다. 파일 수정 시각과 메시지 시각을 함께 본다. 로그가 비었거나 시험 구간이 유실되면 해당 구간은 미확인이다.

## 재현에 쓸 콘솔과 모드 도구

런처에서 ‘디버그 모드로 게임 열기’를 고른다(설치 폴더 `launcher/launcher-settings.json`의 `exeArgs`에 `-debug_mode` 지정). 디버그 결단이 하나도 안 보이면 개별 `is_shown`보다 디버그 모드부터 확인한다.

콘솔을 여는 키와 디버그 모드가 콘솔에 필수인지는 확인하지 못했다. `game/gui/console.gui`의 `ExecuteConsoleCommand`와 `console_history.txt` 양쪽에 `event debug.20`, `yesmen`, `fastbuild`, `fastenact`, `fastresearch`, `money`, `inspect_country`가 있다. 입력 이력만으로 성공 여부는 알 수 없다.

### 조선에서 ‘민란의 시대’ 확인하기

콘솔에 `event`와 이벤트 ID를 띄어 쓴다. `game/events/debug_events.txt`의 `namespace = debug`와 다음 정의를 함께 본다.

```txt
# 출처: game/events/debug_events.txt
debug.20 = {
	hidden = yes
	orphan = yes
	immediate = {
		add_radicals = {
			value = 0.1
		}
	}
}
```

1. 조선으로 시험 저장본을 연다. `mod/common/journal_entries/eafp_korean_journal.txt`의 `je_korean_imsul_boom`은 `is_shown_when_inactive`에서 조선이고 `eafp_var_sam_all_clear`가 없는지 본다. `possible`은 급진파 비율 0.15 이상을 요구한다. 조건을 넘기기 전 상태를 기록한다.
2. 콘솔에서 `event debug.20`을 실행한다. 숨은 이벤트이므로 팝업 대신 급진파 변화를 확인한다. `mod/documentation/effects.log`의 `add_radicals`는 각 인구 집단에 적용된다. 한 번으로 비율 0.15에 도달한다고 가정하지 않는다. 실제 비율과 저널 활성 여부를 본다. 시작 사건 `eafp_kor_mainline.211`은 저널이 고른 주에서 호출하는 `state_event`다. 국가에서 직접 부르면 이 경로를 검증할 수 없다.
3. 활성 저널에서 진정도와 확산도를 구분한다. `mod/common/scripted_progress_bars/eafp_kor_progress_bars.txt`의 `eafp_progress_bar_imsul_relax`는 0에서 시작해 월간 기본 증가량이 5이고 상한이 100이다. `eafp_progress_bar_imsul_spread`는 주간에 계산한다. 다른 효과가 끼지 않은 구간에서 전후 값을 비교한다.
4. `mod/common/scripted_buttons/eafp_korea_buttons.txt`의 `eafp_scripted_button_imsul_1`을 쓰기 전 진정도 50 전후를 비교한다. 대기 기간이 없고 진정도가 50일 때 ‘폐정개혁 문서화’를 누르면 60이 되고 버튼은 숨는다. 미사용 ‘관대한 처벌 약속’도 한 달간 막히는지 본다.
5. 마지막 구간은 아래 **입력 기록**을 참고한다. `mod/documentation/event_targets.log`의 `je`는 국가에서 저널을 찾는다. `mod/documentation/effects.log`의 `set_bar_progress`는 저널 스코프에 쓴다. 기록만으로 실행 성공은 확인할 수 없다. 활성 저널을 따로 저장하고 콘솔 응답, 진정도 100 표시, 새 오류 유무로 결과를 검증한다.

```text
# 출처: console_history.txt
effect c:KOR = { je:je_korean_imsul_boom = { set_bar_progress = { name = eafp_progress_bar_imsul_relax value = 100 } } }
```

6. 진정도 100만으로 완료 처리되면 안 된다. `eafp_global_var_imsul_finish`가 없을 때 `eafp_scripted_button_imsul_final`이 보이고 100에서 활성화된다. ‘안핵사 파견’을 누르면 `eafp_kor_mainline.221`을 호출하고 이 전역 변수를 설정한다. 저널이 이 값을 읽어 끝나고 주의 `eafp_var_imsul_on_state`와 봉기 보정치가 정리되는지 확인한다.
7. `mod/events/eafp_kor_events/eafp_kor_mainline.txt`와 `mod/localization/korean/eafp_kor_rework_l_korean.yml`을 대조한다. ‘수습’ 본문에 박규수 이름이 들어가는지 본다. `eafp_kor_mainline.221.ob`는 지식인 지도자가 박규수일 때 숨고 다른 인물일 때 보이는지 확인한다. `after`에서 21~30일 뒤로 예약한 `eafp_kor_mainline.222`까지 진행한다. 진정도를 강제로 올린 시험에서 월간 누적은 미확인으로 둔다.

### 디버그 결단으로 결말을 나눠 보기

`mod/gui/scripted_widgets/eafp_scripted_widgets.txt`가 `mod/gui/eafp_debug_widget.gui`의 `eafp_debug_widget`을 등록한다. 플레이·관전 국가가 유효할 때 `InDebugMode`에 따라 `on_finish`에서 `GetPlayer.MakeScope`를 넘긴다. `mod/common/scripted_guis/eafp_debug_sgui.txt`의 `eafp_set_debug_mode`와 `eafp_remove_debug_mode`가 전역 변수 `eafp_debug_mode`를 설정하거나 지운다. 결단은 플레이어 국가에서 시험한다.

일본·조선·청, 양요·선교사 결단의 이름과 설명은 `mod/localization/korean/eafp_debug_l_korean.yml`에 있다.

- `game/common/decisions/000_decisions_help.txt`에 따라 목록에 없으면 `is_shown`, 보이지만 못 누르면 `possible`, 누른 뒤에는 `when_taken`을 본다. `mod/common/decisions/eafp_debug_decision.txt`의 ‘(디버그) 예치의 길: 완료’(`kor_yechi_complete`)는 디버그 전역 변수, 조선, 활성 `je_korean_confu`를 요구한다. 실행 조건은 `is_player = yes`다.
- 조선으로 새 게임을 시작하면 `mod/common/history/countries/`의 `kor - korea.txt`가 `je_korean_confu`를 추가한다.
- `je_korean_confu`의 월간 처리에서 `eafp_var_yechi_gdp_goal`이 없으면 개월 수를 0으로 초기화한다. 첫 월간 처리 뒤 `eafp_progress_bar_confu`가 1000 미만일 때 저장한다. 결단이 `eafp_var_yechi_months`를 60으로 맞춘 뒤 다음 저널 판정에서 `eafp_effect_confu_cleanup`과 `eafp_kor_mainline.172`가 이어지는지 본다. `mod/common/scripted_effects/eafp_korea_effects.txt`에서 정리할 목표값과 개월 수를 대조한다.
- 같은 저장본에서 ‘예악이 바로 서다’의 두 선택지를 각각 시험한다. 둘 다 `law_eafp_yongha_byeoni`를 시행한다. `.oa`는 `eafp_modi_yechi_iyeok_gyohwa`, `.ob`는 `eafp_modi_yechi_hyangdang_gyohwa`를 추가한다. 자연 진행은 조건을 충족한 달을 60회 누적해 따로 확인한다.
- `je_korean_confu`의 월간 처리 주석에는 6개라고 쓰였지만 `mod/common/script_values/eafp_kor_values.txt`의 `eafp_yechi_conditions_required`는 7이다. `mod/common/scripted_triggers/eafp_kor_triggers.txt`의 `eafp_yechi_pillars_kept`가 참일 때 `eafp_yechi_conditions_completed`가 6인 달에는 누적이 멈추고 7인 달에는 1이 더해지는지 본다.
- `mod/events/eafp_debug.txt`의 `eafp_debug.3`은 `fire_only_once = yes`인 국가 이벤트다. `mod/localization/korean/eafp_debug_l_korean.yml`의 ‘디버그 사건 3’과 ‘확인’, 영상 `eafp_joseon_palace`를 대조한다. `.1`은 속국 관계를 바꾸고 `.2`는 변수 보정 코드를 담은 숨은 이벤트다. 화면 점검용으로 섞어 쓰지 않는다.

## 화면을 열고 직접 대조할 항목

| 대상 | 눈으로 확인하거나 직접 조작할 것 |
| --- | --- |
| 저널 | 비활성 목록, 활성 직후, 갱신 뒤 상태 문구와 각 결말 조건을 비교한다. 완료·실패·무효·시간 만료 중 정의된 경로마다 효과가 한 번만 적용되는지 본다. `game/common/journal_entries/journal_entries.md`에 따르면 `add_journal_entry`로 추가하면 `is_shown_when_inactive`와 `possible`을 건너뛴다. |
| 이벤트 | `game/gui/eventwindow.gui`의 `EventWindow.GetTitle`부터 `EventWindow.GetOptions`까지 제목·본문·플레이버·그림·선택지와 툴팁에서 국가와 인물을 확인한다. 같은 저장에서 선택지별 효과와 후속 사건을 비교한다. |
| 버튼 | 숨김과 비활성, 툴팁과 실제 차감, 연속 클릭과 재사용 시점을 구분한다. `game/common/scripted_buttons/scripted_buttons.md`의 `cost`는 표시값이다. `autocomplete = yes`라면 보이고 실행 가능한 상태에서 저널 갱신 때 자동 실행되는지 본다. |
| 막대 | 시작값, 증감 방향, 경계 직전·도달·초과 시도 때의 숫자와 채움, 다음 갱신 뒤 툴팁을 대조한다. `game/gui/journal_entry.gui`의 `JournalEntry.GetScriptedButtons`와 `JournalEntry.GetScriptedProgressBars`를 따로 확인한다. |
| 위젯 | `game/common/journal_entries/00_meiji_restoration.txt`의 `je_meiji_restoration`과 `game/gui/journal_entry_widgets/ep2_japan_widgets.gui`의 `widget_je_meiji_restoration_emperor`처럼 `gui`, `name`, `container`를 맞춘다. 창을 다시 열고 대상이 없거나 여럿일 때 빈칸·중복·잘림·잘못된 클릭 대상을 본다. |
| 현지화 | 바뀐 언어별로 본문·툴팁·비활성 사유를 연다. 키 노출, 치환되지 않은 인물명, 조사, 색상 범위와 줄바꿈을 본다. 문자 그대로의 `[`는 원문에서 `\[`인지 확인한다. |
| 초상화 | `mod/common/journal_entries/eafp_korean_journal.txt`의 `je_korean_regent`와 `mod/gui/journal_entry_widgets/eafp_je_korean_regent_widgets.gui`의 `widget_je_korean_regent`에서 `eafp_var_je_regent_character`가 가리키는 인물과 툴팁을 맞춘다. 같은 인물의 인물창과 저널에서 모자·머리·옷의 겹침, 소품과 손의 위치, 움직일 때의 잘림을 본다. `game/gui/character_panel.gui`와 이 위젯은 초상화 표시 설정이 다르다. |

문안은 [기존 작성 지침](../victoria-3-text-writing/SKILL.md)과 `victoria-3-journal-text`, `victoria-3-event-text`에서 확인한다. 한국어 버튼 설명에는 후속 모드 규칙을 우선한다. 이름은 명사형으로 끝내고 설명에는 행동과 묘사만 둔다. 조건·비용·수치·기간·결과는 설명에서 빼고 실제 표시 위치와 대조한다. 저널 `reason`에는 완료·실패 조건과 효과를 쓰지 않는다. 다른 곳에 안 나오는 필수 작동 방식만 ‘-ㅂ니다’로 설명한다. 없으면 생략한다.

## 저장 후 불러오기와 국가 변경

`game/gui/frontend/frontend_ingame_menu.gui`의 `PauseMenu.Save`, `PauseMenu.LoadIngame`, `PauseMenu.SwitchCountry`를 기준으로 본다. 철인 모드에서는 저장 버튼이 숨는다. 게임 중 불러오기는 플레이어가 한 명이고 `PauseMenu.CanLoadIngame`이 참일 때 활성화된다. 국가 변경 버튼은 로비가 열려 있거나 철인 모드이거나 플레이어가 여럿이면 숨는다. `game/localization/korean/achievements_l_korean.yml`의 `ACHIEVEMENTS_WILL_BE_DISABLED_SWITCH_COUNTRY` 경고가 있으므로 별도 시험본을 쓴다.

1. 버튼을 누른 뒤 대기 기간이나 후속 사건이 남았을 때 일시 정지한다. 날짜, 국가, 막대, 버튼, 활성 보정치와 인물을 기록하고 ‘게임 저장’을 누른다.
2. ‘게임 불러오기’ 직후 같은 날짜에서 먼저 비교한다. 불러오지 않고 계속 진행한 경우와 비교한다. 다음 갱신이나 예약일에 대기 기간이 초기화되거나 효과와 사건이 사라지거나 중복되는지 본다.
3. 같은 저장에서 ‘국가 변경’으로 당사국과 제3국을 각각 확인한다. 소유국 전용 버튼, 상대국 통지, 공동 저널의 참여 상태를 구분한다. 날짜를 진행하기 전에 원래 나라로 돌아가 위젯과 초상화가 이전 국가를 가리키지 않는지 본다. 국가를 바꾸면 플레이어 조건이 달라지므로 자연 진행 시험은 변경 전 저장에서 재개한다.

## 자동 시험 결과 읽기

`game/tools/scripted_tests/scripted_tests.md`에 따르면 `.txt` 파일 하나가 시험 한 묶음이다. `last_date` 다음에 `tests`가 오고 그 안의 키가 시험 이름이다. 아래는 `game/common/journal_entries/05_austria_journal_entries.txt`의 `je_austrian_neo_absolutism`이 활성인지 보는 사례다.

```txt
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

매일 `success`를 먼저 본다. 위 사례는 `1900.1.1` 당일에 `fail`이 거짓이다. 이후 같은 날 둘 다 참이면 성공이다. `last_date`까지 둘 다 성립하지 않으면 `skipped`로 끝나므로 **미확인**이다. `acceptable_fail_rate`의 기본값은 0.0이며 결과 분석용 정보다. `run_count`의 기본값은 1이다. 성공·실패만 횟수에 들고 반복 시 마지막 결과가 앞 결과를 덮는다. `mod/documentation/triggers.log`의 `has_journal_entry`는 활성 여부만 확인한다. 결말과 화면은 따로 확인한다.

## 판정과 보고

- **합격**은 대상 조건과 반대 조건을 재현했고 기대한 변화가 맞으며 관련 오류가 새로 생기거나 늘지 않은 경우다. 화면, 저장 후 복원, 국가 전환 등 요청 범위에 든 확인을 마쳐야 한다.
- **불합격**은 잘못된 대상, 누락·중복, 표시 결함, 저장 후 상태 손실이나 새 오류 등 기대와 어긋난 증거가 있는 경우다. 원인 미확인과 결함 재현은 함께 기록할 수 있다.
- **미확인**은 화면을 보지 못했거나 필요한 분기에 도달하지 못했거나 근거가 부족한 경우다. 전체 판정은 필수 항목 중 불합격이 있으면 불합격, 그 밖에 미확인이 남으면 미확인이다. 범위 밖 항목은 제외 이유를 적는다.

아래 빈 틀에 시험 한 건씩 적는다.

```text
# 견본
대상 키와 변경 범위 =
빌드 / 모드 버전과 순서 / DLC / 언어 / 디버그 상태 =
시작 국가와 날짜 / 저장본 / 실제 시각 구간 =
재현 순서와 반대 조건 / 자연 진행 또는 강제 입력 =
기대 결과 / 실제 결과 / 최초 차이 =
바닐라 / 수정 전 / 수정 후의 오류 문구·호출 경로·횟수 =
화면 증거 / 로그 파일과 시각 =
저장 후 복원 / 국가 변경 전후 =
자동 시험 파일 =
last_date =
tests 안의 시험 이름 =
	acceptable_fail_rate =
	run_count =
	success =
	fail =
관측 날짜와 결과 =
항목별 판정과 근거 / 전체 판정 =
미확인 또는 제외 사유 / 다음에 재현할 조건 =
```
