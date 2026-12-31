---
name: victoria-3-adversarial-review
description: Victoria 3 동아시아 플레이버 팩의 변경을 적대적으로 검토할 때 쓴다. 반례로 진행 불가, 중복 효과, 잘못된 대상과 회귀를 찾고 재현 경로와 원본 근거가 남는 결함만 보고한다. victoria-3-adversarial-review, adversarial review, counterexample, regression, edge case, code review
---

# 변경을 깨뜨리는 반례 찾기

`game/`은 설치한 Victoria 3 1.15.3의 `game` 폴더이고 `mod/`는 동아시아 플레이버 팩 저장소 뿌리다.

변경 전에는 되던 일이 언제, 누구에게, 어떻게 실패하는지 찾는다. 새 기능은 요청한 동작이 깨지는 경우를 찾는다. 검토만 요청받았으면 파일을 고치지 않는다. 정리 제안이나 문체 평가는 결함 목록에서 뺀다.

- 구현 원칙은 [모딩 기본 규칙](../victoria-3-modding/SKILL.md), 인코딩·중복 키·참조와 로그 점검은 [검증 절차](../victoria-3-modding/references/validation.md)를 따른다.
- 현지화는 키나 치환이 깨지는 데까지만 추적한다. 문안은 [텍스트 작성](../victoria-3-text-writing/SKILL.md)과 `victoria-3-event-text`, `victoria-3-journal-text`에서 다룬다.
- 게임에서 재현할 때는 `victoria-3-runtime-qa`, 실행 자동화는 `victoria-3-harness-ops`를 쓴다. 수치의 적정성은 `victoria-3-balance-qa`, 관전 결과의 해석은 `victoria-3-observer-analysis`에 맡긴다.

## 검토 순서

1. **범위를 고정한다.** 기준 커밋과 검토할 버전, 요청한 동작, 지원하는 저장 파일과 DLC 구성을 적는다. 작업 폴더를 본다면 스테이징한 변경과 추적하지 않는 새 파일도 확인한다. 삭제·이름 변경은 예전 키로도 검색한다. 공용 효과 한 곳이 바뀌었다면 그 효과를 부르는 다른 국가까지 포함한다.
2. **가정을 뽑는다.** 실제로 불러오는 정의에서 시작한다. 누가 호출하고 어느 나라·인물·저널에 무엇을 기록하는지 적는다. 처음 읽는 때와 지우는 때를 찾는다. 예를 들어 “러시아가 버튼을 누를 때 조약 상대가 한 나라로 정해져 있다”와 “그 나라에 외교 사건이 한 번 발생한다”는 따로 검증한다.
3. **가정 하나를 뒤집는다.** 변경에 맞춰 [대상과 소유자](references/counterexamples.md#대상과-소유자), [시간과 반복](references/counterexamples.md#시간과-반복), [참가자와 설치 구성](references/counterexamples.md#참가자와-설치-구성)에서 반례를 고른다. 같은 시작 상태에서 정상 사례와 반례를 짝짓는다. 처음 달라지는 조건, 그 직후의 값, 다음 갱신이나 종료 뒤의 값을 각각 적는다. 효과만 강제로 호출했다면 실제 진입 조건을 통과하는 경로도 찾는다.
4. **원본으로 반박한다.** 같은 버전의 바닐라에서 같은 스코프와 같은 종류의 블록을 찾는다. 문서에서 이름과 작동 범위를 대조한다. 모드에서 앞선 조건, 다른 호출자, 숨은 효과, 대체 결말, 뒤늦은 정리를 찾아 반례가 사라지는지 본다. 기존 동작도 같다면 이번 변경이 새로 열어 놓은 경로가 있는지 확인한다.
5. **남은 결함만 보고한다.** 도달 경로와 피해를 함께 입증한 건을 심각도순으로 쓴다. 반박된 건은 버린다. 결과가 엔진의 실행 순서에 달렸다면 확인할 상태와 관찰 지점을 별도로 남긴다.

저장소 뿌리에서 변경 파일을 확인한 뒤 아래 키와 경로를 검토 대상에 맞춘다. `git diff HEAD`에 나오지 않는 새 파일은 직접 연다. 커밋 둘을 비교할 때는 마지막 줄처럼 양쪽을 명시한다. 셸에 `rg`가 없으면 에이전트의 검색 도구로 같은 패턴을 찾는다.

```powershell
git status --short
git diff HEAD -- common/scripted_buttons/eafp_04_russia_buttons.txt
rg -n -F 'je_the_eastern_border_treaty_of_beijing' common events localization
git log -n 4 --oneline -- common/scripted_buttons/eafp_04_russia_buttons.txt
git diff c2d66727 fb02ec7e -- common/scripted_buttons/eafp_04_russia_buttons.txt
```

## 원본에서 실행 경로 읽기

먼저 `game/common/journal_entries/03_russia.txt`의 `je_the_eastern_border`에서 `scripted_button`이 가리키는 키를 찾는다. `game/common/scripted_buttons/04_russia_buttons.txt`의 `je_the_eastern_border_treaty_of_beijing`을 연다. `mod/common/scripted_buttons/eafp_04_russia_buttons.txt`는 파일 이름이 다르지만 `REPLACE:je_the_eastern_border_treaty_of_beijing`으로 같은 버튼을 교체한다. 모드 안에서만 검색하면 바닐라 쪽 호출을 놓친다.

바닐라의 이 버튼은 최상위 키를 `name` 값으로 쓰고 설명 키에는 `_desc`를 붙인다. 두 키는 `game/localization/korean/caucasus_l_korean.yml`에 있다. 아래는 바닐라 버튼의 필드 순서를 유지한 발췌다. `possible`에서 찾은 나라와 `effect`가 다시 고르는 나라의 조건을 원문에서 대조한다.

```txt
# 출처: game/common/scripted_buttons/04_russia_buttons.txt
je_the_eastern_border_treaty_of_beijing = {
	name = "je_the_eastern_border_treaty_of_beijing"
	desc = "je_the_eastern_border_treaty_of_beijing_desc"

	visible = {
# (생략)
	}

	ai_chance = {
# (생략)
	}

	possible = {
# (생략)
	}

	effect = {
		random_country_in_qing_empire = {
# (생략)
			save_scope_as = donor_scope
		}
		if = {
# (생략)
		}
		else_if = {
# (생략)
		}
		else = {
			if = {
				limit = {
					exists = scope:donor_scope
				}
				c:RUS ?= {
					create_incident = {
						country = scope:donor_scope
						value = 5
					}
				}
			}
			custom_tooltip = transfer_of_outer_manchuria_tt
		}
		set_variable = rus_bought_outer_manchuria
		trigger_event = { id = russo_chinese.1 popup = yes }
	}
}
```

빈 틀은 원본을 읽으며 주석 자리에 근거를 적는 검토용이다. 게임 파일로 추가하지 않는다.

```txt
# 견본
my_treaty = {
	name = "my_treaty"
	desc = "my_treaty_desc"

	visible = {
		# 어느 나라에 보이고 언제 사라지는가
	}

	ai_chance = {
		# AI가 이 경로에 들어올 수 있는가
	}

	possible = {
		# 누르기 직전 후보와 비용을 어떻게 확인하는가
	}

	effect = {
		# 누구를 다시 고르는가
		# 후보가 없거나 여럿이면 어느 분기로 가는가
		# 무엇을 실제로 적용하고 다음 실행을 어디서 막는가
	}
}
```

- `game/common/scripted_buttons/scripted_buttons.md`에서 `cost`는 표시용이다. 비용이 드는 버튼이라면 지불 조건과 실제 차감이 각각 어디 있는지 찾는다.
- `game/common/journal_entries/journal_entries.md`에 따르면 저널의 `is_shown_when_inactive` 기본값은 `no`, `possible` 기본값은 `yes`다. `add_journal_entry`로 직접 추가하면 두 검사를 건너뛴다. 버튼의 `possible`과 구별하고 직접 추가하는 쪽의 조건도 읽는다.
- `mod/documentation/event_targets.log`의 `scope`와 `mod/documentation/effects.log`의 `save_scope_as`로 저장한 대상의 출처를 확인한다. `mod/documentation/triggers.log`의 `exists`는 대상의 존재를 검사한다. 그 나라가 아직 주를 소유한다는 근거는 따로 필요하다.
- `mod/documentation/effects.log`의 `create_incident` 예문에는 `tcountry`라고 적혀 있다. 이 버튼과 `game/events/africa_colonial_events_03.txt`의 `africa_colonial_events.51.a`에서는 `country`를 쓴다. 필드 표기는 실제 파일을 따른다.
- `mod/documentation/effects.log`에서 `show_as_tooltip` 안의 효과는 표시만 한다. `hidden_effect`는 툴팁에서 효과를 감춘다. `mod/events/eafp_chi_events/eafp_manchus_and_han_events.txt`의 `manchus_and_han_events.1`에는 `add_journal_entry`가 두 번 보인다. `immediate`에서 실행하고 선택지에서는 `show_as_tooltip`으로 보여 주므로 이 두 줄만으로 중복 실행 주장은 기각한다.

## 결함으로 인정하는 기준

**정적 확인**은 실제 진입점에서 잘못된 결과까지 조건과 효과로 증명할 수 있을 때 쓴다. 요구사항이나 의도한 동작의 근거, 재현할 최소 상태, 경로, 기대와 실제의 차이, 이를 뒤집을 수 있는 조건을 확인한 결과를 갖춘다. 수정 전부터 있던 문제는 새 회귀와 구분하고 요청 범위에 들 때만 남긴다.

**실행 확인**은 해당 버전과 구성에서 같은 입력을 재현하고 관찰한 값이나 로그, 화면, 저장 파일을 근거로 붙일 때 쓴다. 난수가 끼면 실제로 선택된 분기도 적는다. 실행하지 않은 경로에 이 표시를 붙이지 않는다.

**미확인**은 도달 가능성, 동시 판정 순서, 실제 화면 등 결정적인 근거가 비었을 때 쓴다. 결함 수에서 제외하고 어떤 비교로 판정할 수 있는지 적는다. 바닐라와 다른 구현, 누락처럼 보이는 조건 하나, 오류 로그 한 줄만으로 결함을 확정하지 않는다.

심각도는 입증한 영향으로 정한다. 여러 버튼에 같은 원인이 있으면 한 건으로 묶고 영향을 받는 키를 모두 적는다. 확인된 피해 중 가장 큰 것을 기준으로 삼는다.

| 심각도 | 판정 기준 |
| --- | --- |
| 치명적 | 지원 대상에서 게임 시작이나 저장 파일 불러오기가 막히거나 멀티플레이 동기화가 깨진다. |
| 높음 | 핵심 저널이 더 진행되지 않거나 엉뚱한 나라에 영토가 넘어간다. 반복 실행으로 건물이 끝없이 늘어나는 경우도 포함한다. |
| 보통 | 특정 분기에서 비용·보상·외교 효과가 빠지거나 중복된다. 다른 경로로 진행할 수 있다. |
| 낮음 | 결과는 맞지만 특정 언어에서 선택지 키가 노출되거나 표시가 잘못된다. 선택을 막는다면 실제 영향에 맞게 높인다. |

## 두 모델의 결과 합치기

1. [작업별 모델 배정](../victoria-3-orchestration/SKILL.md#작업별-배정)에 따라 Claude와 Codex처럼 서로 다른 모델에 같은 기준 커밋, 변경본, 요청, 지원 구성과 원본 경로를 준다. 한쪽의 결론이나 의심 목록은 다른 쪽의 첫 검토가 끝날 때까지 공유하지 않는다.
2. 각자 정상 경로, 반례, 근거, 기각 사유와 미확인 범위를 기록한다. 두 결과를 받은 뒤 원인과 최초로 잘못 바뀐 상태가 같은 건을 합친다. 같은 증상이라도 원인이 다르면 나눈다.
3. 한쪽만 찾은 건은 다른 쪽이 앞선 차단 조건이나 후속 복구를 찾아 반박한다. 양쪽이 동의해도 원문과 재현 경로를 다시 연다. 의견이 갈리면 쟁점이 갈리는 최소 상태를 비교한다. 판단을 가를 증거가 없으면 미확인으로 둔다.
4. 두 모델이 각각 수정본을 다시 읽고 같은 반례가 사라졌는지 기록한다. 한 모델만 썼다면 단독 검토라고 밝힌다. 별도 검토가 요구됐으면 두 번째 검토가 끝날 때까지 통과 판정을 보류한다.

## 결함 보고 한 건

```text
[심각도 · 확인 방법] 어떤 조건에서 누구에게 무슨 일이 생기는가
대상  기준과 검토 버전, 경로, 최상위 키와 분기
재현  국가·구성·시작 상태, 호출 순서, 처음 달라지는 값
기대  의도한 결과와 근거
실제  확인한 결과와 영향
반박  대조군, 예외·대체 경로를 확인한 결과
재검사  수정 뒤 비교할 입력과 통과 조건, 남은 미확인 사항
```

다음은 `mod/docs/bug_fixes_v2.4.md`의 러시아 항목 중 베이징 조약을 수정 전 코드로 재구성한 예다. `c2d66727`은 수정 커밋 `fb02ec7e`의 부모다. 당시 코드와 위 바닐라 발췌를 비교했다.

```text
[보통 · 정적 확인] 러시아의 베이징 조약 버튼에서 외교 사건이 툴팁에만 나온다
대상  c2d66727의 mod/common/scripted_buttons/eafp_04_russia_buttons.txt
      REPLACE:je_the_eastern_border_treaty_of_beijing 안의 effect 마지막 else
재현  민족주의를 연구한 독립 열강 러시아로 je_the_eastern_border를 진행한다.
      러시아를 종속시키려는 전쟁 목표는 없다.
      러시아는 STATE_OUTER_MANCHURIA에 인접해 있고 rus_bought_outer_manchuria가 없다.
      AI가 다스리는 미승인 독립국 청이 이 주 지역 전체를 직접 소유한다. 수도는 다른 곳이다.
      청은 러시아 외의 나라와만 전쟁 중이다. je_warlord_china가 진행 중이고
      china_warlord_explosion_sum은 0보다 크고 0.75 이하다. (mod/common/journal_entries/eafp_00_warlord_china.txt)
      country_is_valid_qing_treaty_partner를 통과한 후보는 청 하나다.
      (mod/common/scripted_triggers/eafp_russo_chinese_triggers.txt)
      청이 러시아에 갚을 특약은 없다. 러시아로 ‘연해주에 대한 명분’ 버튼을 누른다.
기대  청을 대상으로 create_incident를 값 5로 한 번 실행한다.
      (game/common/scripted_buttons/04_russia_buttons.txt)
실제  donor_scope는 있으나 유일한 호출이 show_as_tooltip 안에 있어 실행 횟수는 0이다.
      rus_bought_outer_manchuria 설정과 russo_chinese.1 호출은 그대로 진행된다.
반박  러시아에 갚을 특약이 있거나 러시아의 종속국이면 앞의 두 예외 분기 중 하나에 들어간다.
      russo_chinese.1의 두 선택지에도 대체 호출이 없다. (mod/events/russo_chinese_events.txt)
재검사  fb02ec7e에서 표시 전용 블록을 걷어냈다. 일반 경로는 한 번, 두 예외는 각각 0회여야 한다.
      같은 파일의 je_the_eastern_border_russia_chuguchak_protocol과 je_the_eastern_border_treaty_of_aigun도
      각 조약의 대상 지역에서 예외 여부를 대조한다. 실제 악명 변화량은 측정하지 않았다.
```

## 수정 뒤 판정

- 수정 전 반례와 정상 대조군을 같은 조건으로 다시 비교한다. 원래 막아야 했던 경우가 새로 열리지 않았는지 확인한다. 공용 정의를 건드렸으면 모든 호출자와 갈라지는 예외, 다음 갱신, 종료와 재진입까지 범위를 넓힌다.
- 바뀐 키를 다시 검색하고 [검증 절차](../victoria-3-modding/references/validation.md)에서 해당 검사를 실행한다. 실행 검증을 했다면 같은 구간의 상태와 `error.log`, `game.log`를 기준판과 비교한다. 로그가 조용해도 기대한 값과 횟수를 확인한다.
- 요청 범위에서 관련 반례를 확인했고 새 결함과 미해결 결함이 없으며 요구된 검증을 모두 마쳤을 때만 그 범위의 통과를 알린다. 검토한 버전과 구성, 방법을 함께 적는다. 실행이나 독립 검토가 남았다면 확인된 결함 수와 남은 검증을 구분해 보고한다.
