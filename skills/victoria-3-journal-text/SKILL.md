---
name: victoria-3-journal-text
description: 빅토리아 3 동아시아 플레이버 팩에서 저널 한 개의 제목·이유·상태·목표·버튼·진행 막대·결말·툴팁을 한국어, 영어, 중국어 간체로 쓰거나 검토할 때 쓴다. Victoria 3 journal entry localization, journal_entries, scripted_buttons, scripted_progress_bars, status_desc, outcome, localization/korean, victoria-3-journal-text
---

# 빅토리아 3 저널 문안

`game/`은 바닐라 1.15.3의 `D:\SteamLibrary\steamapps\common\Victoria 3\game`, `mod/`는 이 저장소의 뿌리다.

먼저 사용자가 직접 요청한 [글별 배정과 반복 점검](../victoria-3-text-writing/references/split-and-vary.md)을 따른다. **저널 ID 하나마다 하위 에이전트 한 명**이 딸린 버튼·막대·상태·결말과 모든 분기를 세 언어로 맡는다. 저널마다 개입할 까닭이 다르므로 이유의 첫머리와 전개를 달리한다. 막대의 좌우 설명은 어순을 맞추고 결말의 공용 머리말은 유지한다.

저널·그룹·버튼·막대의 작동은 `victoria-3-journal`, 저널 안의 위젯은 `victoria-3-je-widget`, 연계 이벤트의 문안은 `victoria-3-event-text`에 맡긴다. 문구를 맞추려고 변수를 만들거나 분기를 바꾸지 않는다. [기존 체계 재사용 원칙](../victoria-3-modding/SKILL.md#required-reuse-existing-systems-and-minimize-new-state)을 따른다.

## 한 벌을 채우는 순서

1. `mod/common/journal_entries/`에서 저널 블록 전체를 연다. 누가 어떤 나라에서 보는지, 비활성·진행 중·종결 후에 어떤 값이 남는지 확인한다. `game/common/journal_entries/journal_entries.md`의 `journal_entry_key`, `reason`, `status_desc`, `progress_desc`, `outcome`을 아래 표와 함께 본다.
2. [카를로스파 전쟁 원문과 세 언어 빈 틀](references/carlist-war.md)을 열어 대상 저널용 목록을 만든다. ID에서 찾는 키, 스크립트가 직접 지정한 키, 이미 번역된 공용 키를 구분한다. 필드에 직접 준 키와 바로 밑의 `desc`를 찾는다. `first_valid`는 묶음별로 처음 맞는 분기를 고른다. 모든 `triggered_desc`를 적고 끝에 별도 `desc`가 있으면 그것도 적는다.
3. 모든 `scripted_button`과 `scripted_progress_bar`를 각 정의까지 따라간다. 결말마다 조건·효과·종결문을 구별하고, 툴팁이나 `GetCustom` 안에서 다시 부르는 키도 확인한다. 같은 키를 여러 곳에서 쓰면 한 번만 번역하고 모든 호출부에서 읽어 본다.
4. [모드의 문안 기준](#이-모드에서-따를-문안-기준)에 맞춰 각 자리를 채운다. 문체와 길이를 정할 때 [한국어 필드별 실측표](references/korean-lengths.md)를 본다.
5. 나머지 언어는 [기존 집필 절차](../victoria-3-text-writing/SKILL.md)와 [현지화 문법 및 언어별 문장부호](../victoria-3-text-writing/references/localization-syntax.md)에 맞춰 옮긴다. 수치, 단위, 비교 방향, 부정과 예외가 세 언어에서 같은지 확인한다.

## 키를 찾는 법과 표시 위치

아래에서 `<ID>`는 `je_taiping`처럼 정의 왼쪽에 있는 이름 전체다. `je_`를 임의로 붙이지 않는다. `reason`·`status_desc`·`progress_desc`는 필드를 생략하면 기본 키를 찾는다. 목록은 `game/gui/journal.gui`, 상세는 `game/gui/journal_entry.gui`를 기준으로 한다.

| 자리 | 키를 찾는 법 | 표시와 빈 값 처리 |
| --- | --- | --- |
| 제목 | `<ID>` 자체. 사건·사업·위기의 이름을 짧은 명사구로 쓴다. | 목록의 `JournalEntry.GetName`, 상세 머리의 `JournalEntryPanel.GetHeaderName(GetPlayer)`를 본다. |
| 그룹 | `group`이 가리키는 그룹 ID를 찾는다. `game/common/journal_entry_groups/00_journal_entries.txt`의 `je_group_qing`은 `game/localization/korean/journal_entries_l_korean.yml`에서 “청나라”다. | 삽화가 있는 그룹의 `JournalEntryGroup.GetName`과 상세 둘째 줄 `JOURNAL_ENTRY_TYPE_HEADING`에서 확인한다. |
| 상태 | `status_desc`의 문구 또는 기본 `<ID>_status`. 주체와 지금 단계를 “진행 중”이나 짧은 문장으로 쓴다. | `JournalEntry.GetStatusDesc`가 비면 상세 상단에서 숨긴다. 기본 목록 행은 상태를 숨긴다. 활성 상태이고 문구가 있으면 저널 툴팁에 상태가 나온다. 고정했다면 아웃라이너에도 나온다. |
| 이유 | `reason`의 문구 또는 기본 `<ID>_reason`. 국가 저널은 소유국, `context = none`인 저널은 열람국의 처지에서 개입할 까닭을 쓴다. | 막대·진행 조건 아래의 `JournalEntry.GetReason`이다. 이 본문 칸에는 별도의 빈 문자열 검사가 없다. |
| 일반 진행 | `progress_desc`의 문구 또는 기본 `<ID>_progress`. 진척이나 정체 이유를 적는다. | `JournalEntry.GetProgressDesc`는 목록 진행 문구와 상세 결말 위에 나온다. 상세에서는 빈 값을 숨긴다. |
| 목표 | `outcome`의 `trigger`에서 `is_goal_complete`를 쓰면 세 언어에 `<ID>_goal`을 만들고, 쓰지 않으면 만들지 않는다. | 상세의 결말 조건 목록에 나온다. 목록에 진행 문구가 있으면 그 툴팁도 `JournalEntry.GetGoalDesc`를 쓴다. |
| 진행 조건 | `<ID>_advance`와 `<ID>_deplete`, 머리말 `<ID>_advance_header`와 `<ID>_deplete_header`를 자동으로 찾는다. | 상세의 `PROGRESS_CONDITIONS_HEADER` 아래에 나온다. 머리말의 기본값은 각각 `JOURNAL_ENTRY_DEFAULT_ADVANCE_HEADER`와 `JOURNAL_ENTRY_DEFAULT_DEPLETION_HEADER`다. |
| 종결 제목 | `<ID>_concluded`가 있으면 그 정적 이름을 쓴다. 없으면 스코프 없이 원래 이름을 읽으므로 활성 제목이 인물·변수에 의존하면 정적 키도 마련한다. | 종결 목록의 `ConcludedJournalEntry.GetName`이다. 종결 상세의 설명은 결말마다 지정하는 `conclusion_desc`다. |

`status_desc`와 `outcome`의 `ROOT`는 소유국이고, 소유국이 없는 공용 저널에서는 `ROOT`가 없다. `journal_entries.md`에는 `progress_desc`의 `ROOT`가 명시되지 않았다. 공용 저널에서 이유에 쓴 `ROOT`가 상태와 결말에서도 열람국을 가리킨다고 가정하지 않는다.

상태의 표시 조건은 `game/gui/outliner_ongoing_types.gui`의 `outliner_journal_entry`와 `game/gui/custom_tooltip.gui`의 `FancyTooltip_JournalEntry`에서도 확인한다. `game/common/journal_entries/00_fascism.txt`의 `je_fascism_1`은 한 분기에서 `game/localization/korean/content_104_l_korean.yml`의 `blank_tt`를 고른다. 값은 `""`다. **키 누락, 빈 번역, 빈 스크립트 블록은 구별한다.** `game/common/journal_entries/01_coup.txt`의 `je_ip4_coup`에는 빈 `status_desc` 블록이 있다. 이 경우의 대체 조회나 번역 키가 없을 때 원시 키가 보이는지는 확인하지 못했다. 해당 상태에서 상세와 로그를 함께 확인한다.

`is_goal_complete`는 `TRIGGER_IS_GOAL_COMPLETE`의 `[JOURNAL_ENTRY.GetGoalDesc]`로 `<ID>_goal`을 불러온다. `custom_tooltip`으로 감싸면 그 자리에는 `text`의 문구가 대신 나오며 `_goal`은 여전히 필요하다. 목표는 시작값 대비 증가분인지 절댓값인지, 누적인지 연속인지 확인한다.

`journal_entries.md`에 없는 `is_shown_in_lobby`와 `activation_description`도 실제 정의에서 확인한다. `is_shown_in_lobby`가 있으면 `<ID>_lobby`에 시작 전의 사정을 짧게 쓴다. `game/gui/multiplayer_lobby_types.gui`의 `LOBBY_JOURNAL_ENTRY_TOOLTIP`은 `game/localization/korean/interfaces_l_korean.yml`에서 `JournalEntryType.GetLobbyDesc`를 부른다. 활성화 안내는 `activation_description` 안에서 실제로 지정한 `custom_tooltip`을 찾는다. [제목·분기·목표·로비 사례와 누락 로그](references/key-examples.md)에서 호출과 원문을 대조한다.

## 버튼과 막대

`journal_entries.md`의 `scripted_progress_bar` 주석은 경로에서 `common`을 빠뜨렸다. 실제 정의는 `game/common/scripted_progress_bars/`에 있다. 아래에서 `<ID>`는 버튼 또는 막대 ID다. `game/common/scripted_buttons/scripted_buttons.md`와 `game/common/scripted_progress_bars/scripted_progress_bars.md`에는 저널처럼 이름·설명의 접미사를 자동으로 붙인다는 규정이 없다. 표는 고정 키를 센 결과다. 각 정의에 적힌 실제 키를 따른다.

| 정의에서 읽을 곳 | 바닐라에서 확인한 이름 | 상세 화면에서 읽을 곳 |
| --- | --- | --- |
| 버튼 `name` | 269개 중 197개는 버튼 ID, 42개는 `<ID>_name`을 고정 키로 지정한다. | 일반 버튼과 자동 목표 모두 `ScriptedButton.GetName`이다. 오른쪽이 잘릴 수 있어 행동 대상과 동작만 남긴다. |
| 버튼 `desc`·`short_desc` | 239개가 `<ID>_desc`를 지정한다. `game/common/scripted_buttons/08_tsarpoints_buttons.txt`의 `je_tsarpoints_button_1`은 `_name`·`_desc`·`_short_desc`를 명시한다. | `desc`는 버튼 툴팁 설명이다. `short_desc`는 `ScriptedButton.GetShortDesc`로 읽을 수 있지만 기본 버튼에서 쓰는 자리는 확인하지 못했다. |
| 막대 `name` | 저널이 등록한 60개 중 47개는 막대 ID, 5개는 `<ID>_name`이다. 이름에 “진행도”를 넣지 않는다. | 툴팁 머리줄 `PROGRESS_BAR_BREAKDOWN`의 `$NAME$ 진행도`와 진행 조건의 막대별 제목 `PROGRESS_BAR_CONDITIONS_BAR_HEADER`에 쓰인다. |
| 막대 `desc`·`second_desc` | 47개는 `<ID>_desc`, 3개는 `<ID>_second_desc`를 지정한다. 두 칸이면 같은 단위와 어순으로 좌우를 맞춘다. | `ScriptedProgressBar.GetDesc`는 왼쪽이다. `IsDefaultGreen`·`IsDynamic`일 때 오른쪽에 `GetSecondDesc`도 있다. `IsDefault`·`IsDefaultBad`에는 왼쪽만 있다. |

`game/gui/journal_entry.gui`의 일반 버튼은 `SCRIPTED_ACTION_TOOLTIP`, `IsAutocomplete`인 자동 목표는 `SCRIPTED_GOAL_TOOLTIP`을 쓴다. `game/localization/korean/interfaces_l_korean.yml`에서 이름, `GetDesc`, `GetPossibleDesc`, `GetEffectDesc`가 어떻게 조합되는지 본다. 설명이 비면 `ConcatIfNeitherEmpty`로 붙이는 설명 줄도 빠진다. 자동 목표는 선택 전이고 조건 문구가 있을 때 `SCRIPTED_GOAL_TOOLTIP_WILL_COMPLETE_IF`를 쓴다. `game/common/scripted_buttons/00_balkan_wars_buttons.txt`의 `je_the_balkan_league_research_mil_tech_stop_button`에는 `desc` 지정이 없다. 생략했을 때 엔진이 돌려주는 값은 미확인이다.

- `name`·`desc`가 `first_valid`로 갈리면 같은 조건에서 이름과 설명이 짝을 이루는지 본다. 막대 설명에는 현재 값·비율이나 좌우 대상을 쓰고 증감 요인은 별도로 쓴다. [쿠바와 류큐의 분기 사례](references/key-examples.md)를 참고한다.
- 목록의 막대는 좌우 설명 없이 막대와 툴팁을 보인다. 목록과 상세의 막대 툴팁은 `ScriptedProgressBar.GetPeriodicProgressBreakdown`이다. 주기별 요인에 `desc`가 없으면 증감 목록에 나오지 않는다. `desc` 뒤에 “에서”와 주기별 수치가 붙으므로 마침표 없이 명사구나 명사형으로 쓴다. `progress_condition`은 충족 여부를 보여 준다. 상세의 `GetAdvanceDesc`·`GetDepleteDesc`가 모두 비면 진행 조건 구역 전체가 숨는다.
- 저널의 `_advance`와 `_deplete` 본문은 `• `로 시작하는 줄을 `\n`으로 잇는다. 막대에서 자동으로 가져오는 증감 요인과 겹치지 않는지 본다.
- **일반 목표 막대는 별개다.** `HasProgressBar`와 `IsActive`가 참일 때 기본 수치 표시는 `game/localization/korean/interfaces_l_korean.yml`의 `JOURNAL_ENTRY_PROGRESSBAR_FROM_ZERO`·`JOURNAL_ENTRY_PROGRESSBAR_FROM_BASE`, 시간 표시는 `JOURNAL_ENTRY_PROGRESSBAR_MONTHS`·`JOURNAL_ENTRY_PROGRESSBAR_WEEKS`를 쓴다. 이 표기를 바꾸려고 공용 키를 덮어쓰면 다른 저널에도 영향을 준다.

## 결말과 툴팁

`game/common/journal_entries/journal_entries.md`의 `outcome`과 `game/gui/journal_entry.gui`의 `JournalEntry.GetOutcomes`를 선언 순서대로 대조한다. 927개 결말 중 공개 757개는 다음 세 필드를 모두 지정했다. 숨긴 170개는 셋 중 `conclusion_desc`만 지정했다.

1. `header`는 “무슨 조건으로 끝나는가”를 밝히는 짧은 머리말이다. 실제 조건은 그 아래에 이어진다. `JournalEntryOutcome.GetConditionsDesc`가 비거나 `IsTimeout`이면 이 조건 칸이 숨는다. 시한은 상세 위쪽 `JournalEntry.GetTimeoutTooltip`도 본다.
2. `effect_header`는 “그때 무슨 일이 생기는가”를 알린다. 머리말 뒤의 `\n$EFFECT$`를 지우면 생성된 효과가 들어갈 자리가 사라진다. `JournalEntryOutcome.GetEffectDesc`가 비면 이 칸이 숨는다.
3. `conclusion_desc`는 종결 상세와 `game/gui/custom_tooltip.gui`의 `FancyTooltip_ConcludedJournalEntry`에서 `ConcludedJournalEntry.GetConclusionDesc`로 읽는다. 누가 어떤 결과를 맞았는지 이미 일어난 일로 한 줄에 쓴다. `_concluded`와 자리를 바꾸면 종결 목록에 결과 문장이 제목으로 들어간다.

공용 완료·실패는 `game/localization/korean/journal_entries_l_korean.yml`의 `je_standard_completion_header`·`je_standard_on_completion_header`·`je_standard_completion_conclusion_desc`와 `je_standard_failure_header`·`je_standard_on_failure_header`·`je_standard_failure_conclusion_desc`를 그대로 참조한다. 시간 초과는 `game/common/journal_entries/00_opium_wars.txt`의 `je_opium_obsession`처럼 `JOURNAL_ENTRY_TIMEOUT`·`JOURNAL_ENTRY_ON_TIMEOUT`·`JOURNAL_ENTRY_TIMEOUT_CONCLUSION_DESC`를 대조한다. 고유 결말은 `game/common/journal_entries/01_ryukyu_rivalry.txt`와 `game/localization/korean/ep2_01_l_korean.yml`의 `je_ryukyu_rivalry_victory_japan`·`je_ryukyu_rivalry_on_japan_victory`·`je_ryukyu_rivalry_victory_japan_conclusion_desc`를 본다. 현 설치본은 마지막을 “종결되었습니다”로 맺는다. [1.15.2 한국어 사례](../victoria-3-text-writing/references/vanilla-korean-journals.md)의 “종료되었습니다”와 다르다.

- `custom_tooltip`에 직접 준 키나 블록의 `text`를 찾는다. `_tt`·`_complete`·`_fail`·`_invalid` 등은 명시된 용도에 맞춰 쓴다. 조건 한 줄은 주체와 기준을 적고 “보유함”, “이상”, “아님”처럼 끝낸다. 효과는 대상과 변화를 적는다. `map_tooltip`은 지도에서 가리킨 주의 설명이다. `game/common/journal_entries/00_acw_entries.txt`의 `custom_tooltip_no_bullet`과 `game/localization/korean/acw_text_l_korean.yml`의 `je_acw_reincorporate_state_unionist`가 한 쌍이다.
- [이벤트 결과 미리 보기](references/key-examples.md)에서는 `event_outcome_desc`의 문구와 `event_outcome_effect_desc`의 `header`를 찾는다. 머리말이 없어도 `effect` 안의 툴팁을 확인한다. 활성화 때의 `event_outcome_activated_desc`·`event_outcome_activated_effect_desc`도 같은 방식으로 본다. 선택지별 효과가 모두 확정된 것처럼 쓰지 않는다.

## 이 모드에서 따를 문안 기준

[기존 문체 안내](../victoria-3-text-writing/references/writing-style.md)의 화자와 역사 용어 원칙을 따른다. 아래 세 항목은 사용자가 이 모드에 정한 기준이다. 바닐라 사례와 다르면 이 기준을 따른다.

| 자리 | 바닐라 한국어 사례 | 이 모드의 기준 |
| --- | --- | --- |
| 이유 | `game/localization/korean/ep2_01_l_korean.yml`의 `je_ryukyu_rivalry_reason`은 역사 서술 뒤에 실패 조건과 환심을 사는 방법을 열거한다. | 배경·이해관계·위기를 서술한다. 완료 조건, 실패 조건, 효과는 넣지 않는다. 조건란·버튼·툴팁·상태 어디에도 없고 이해에 꼭 필요한 작동 방식만 별도 문단에서 “-ㅂ니다”체로 쓴다. 없으면 구분선까지 그 문단 전체를 뺀다. |
| 버튼 이름 | `game/localization/korean/ip4_carlist_war_l_korean.yml`의 `je_the_first_carlist_war_royal_expedition`은 “왕실 원정 시작”, `je_the_first_carlist_flush_them_out`은 “쓸어버려라”다. | 한국어는 “부역 감면”처럼 행동을 드러내는 명사형으로 끝낸다. 마침표는 생략한다. |
| 버튼 설명 | `game/localization/korean/ep2_sakoku_l_korean.yml`의 `je_sakoku_stop_being_closed_button_desc`는 옛 법을 지지하는 이들의 반발까지 내다본다. | 행동과 그 장면만 묘사한다. 조건·비용·수치·기간·결과는 쓰지 않는다. 버튼 툴팁의 조건·효과와 내용이 중복되거나 어긋나는 일을 막는다. |

## 파일 작성과 마감 검사

주관 에이전트가 해당 기능의 기존 파일에 옮긴다. 새 모드 고유 이름은 `eafp_`로 시작하되 이미 연결된 키를 바꾸지 않는다. 예를 들어 `mod/common/journal_entries/eafp_concessions_in_china.txt`의 제목 키는 `je_concessions_in_china`다. [세 언어 빈 틀](references/carlist-war.md)에서 각 경로와 `l_korean:`·`l_english:`·`l_simp_chinese:` 머리줄을 확인한다. 한 키는 한 줄에 쓰고 기존 `:0`·`:1` 또는 버전 없는 표기를 유지한다. 글자 그대로의 `[`는 `\[`로 적는다. 모드 YML은 UTF-8 BOM과 CRLF로 저장한다.

저장소 뿌리에서 아래 예의 ID를 대상에 맞춰 바꾼다. `rg`가 없는 셸에서는 에이전트의 검색 도구로 같은 패턴을 찾는다.

```powershell
rg -n '^\s*je_concessions_in_china\s*=' common/journal_entries
rg -n '^\s*je_concessions_in_china(_reason|_status)?:[0-9]*\s+' localization/korean localization/english localization/simp_chinese -g '*.yml'
```

- 예시의 첫 검색은 정의 한 곳, 둘째는 제목·이유·상태가 언어마다 각 한 번으로 총 아홉 줄이다. 실제 작업은 첫 단계에서 모은 분기·버튼·막대·결말 키도 하나씩 검색한다. 주석과 비활성 파일을 빼고 모드 고유 키가 각 언어에 한 번씩 있어야 한다. `_goal`은 결말 조건에 `is_goal_complete`가 있을 때만 세 언어에 한 줄씩 있어야 한다. 바닐라 공용 키는 원본에서 확인한다.
- 세 언어의 `$…$`, 대괄호 식과 숫자 서식, 아이콘, 인라인 툴팁 대상, 서식 열기·닫기를 대조한다. 번역 뒤 동적 이름을 넣어 읽고 좌우 진영, 조건의 부정, 단위와 시제가 일치하면 통과다.
- 실행 검증을 요청받으면 `victoria-3-runtime-qa`로 상세의 결말 조건에서 `_goal` 또는 `custom_tooltip`의 `text`를 먼저 대조한다. 목록에 진행 문구도 있으면 그 툴팁에서 `_goal`을 확인한다. 고정한 상태, 분기 전후의 버튼과 막대, 결말별 종결 탭도 본다. 키 노출·잘림·잘못된 치환과 관련 `error.log` 오류가 없어야 한다. 실행하지 않았다면 확인한 파일과 화면에서 검증할 항목을 나눠 보고한다.
