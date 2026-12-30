---
name: victoria-3-je-widget
description: Victoria 3 동아시아 플레이버 팩에서 저널 안에 초상화, 목록, 막대, 버튼을 넣거나 위젯이 사라지거나 겹치는 원인을 찾을 때 쓴다. Journal entry widget을 common/journal_entries와 gui/journal_entry_widgets에 연결하고 journal_entry.gui의 custom_widget_container_* 위치와 데이터 문맥을 확인한다.
---

# Victoria 3 저널 위젯

`game/`은 바닐라 1.15.3의 `game` 폴더, `mod/`는 저장소 뿌리다.

저널 상세 화면에 요소를 넣거나 기본 아이콘과 버튼을 교체할 때 쓴다. 일반 버튼과 진행 막대는 기본 표시부터 검토한다.

- 저널과 `scripted_button`·`scripted_progress_bar`의 정의는 [저널 스킬](../victoria-3-journal/SKILL.md)에 맡긴다. 독립 창과 바닐라 패널 수정, `scripted_guis` 정의는 [GUI 패널 스킬](../victoria-3-gui-panel/SKILL.md)에서 다룬다.
- `reason`과 버튼 이름·설명은 [저널 문안](../victoria-3-journal-text/SKILL.md)을 우선한다. [기존 문안 지침](../victoria-3-text-writing/SKILL.md#workflow)은 공통 문법만 참고한다. 위젯에 보이는 정보를 `reason`에 반복하지 않는다.

## 1. 저널에서 GUI 객체까지 따라간다

1. `game/common/journal_entries/journal_entries.md`의 `widget`과 `game/gui/journal_entry.gui`의 `journal_entry_content`를 연다. 문서의 `gui/custom_widgets.gui`는 예시다. 설치본의 파일은 `game/gui/journal_entry_widgets/custom_widgets.gui`에 있다.
2. `mod/common/journal_entries/`에서 대상 저널의 `widget`을 찾는다. `mod/common/journal_entries/eafp_00_meiji_restoration.txt`의 `REPLACE:je_meiji_restoration`은 바닐라 천황 위젯을 쓰면서 다이묘 목록만 교체한다. 주석 처리한 등록은 뺀다.
3. `game/common/journal_entries/`의 `.txt` 183개 중 4개 파일, 5개 저널에 등록 10건이 있다. 모두 저널 바로 아래에 `widget`을 두고 다음 세 값을 큰따옴표로 감싸 순서대로 쓴다. 문서에는 이 세 필드의 기본값이 없다.

| 필드 | 맞출 대상 |
| --- | --- |
| `gui` | 상대 경로다. 10건 모두 `gui/journal_entry_widgets/` 아래에서 이름이 `_widgets.gui`로 끝나는 파일을 쓴다. |
| `name` | 지정한 파일의 최상위 `flowcontainer` 안 첫 필드 `name`과 맞춘다. 10건 모두 `widget_je_`로 시작한다. `type` 정의만으로는 이 객체가 생기지 않는다. |
| `container` | `game/gui/journal_entry.gui`에 있는 삽입 자리의 `name`과 맞춘다. 해당 자리의 `visible`도 같은 문자열을 `JournalEntry.HasCustomWidget`에 넘긴다. |

[기존 Journal Widget GUI 지침](../victoria-3-modding/SKILL.md#journal-widget-gui)의 이름 붙인 바깥 객체와 공용 타입 분리 방식을 따른다. 예를 들어 `custom_widgets.gui`는 `types` 안에 `je_widget_ruler_large_type`을 정의하고 바깥 `je_widget_ruler_large`에서 불러온다. 위 10건에는 이 예나 기존 지침의 최상위 타입 직접 생성 사례가 없다.

## 2. 기본 요소를 남길지 정한다

문서상 위젯은 활성 저널에서만 보인다. `game/gui/journal_entry.gui`는 `JournalEntryPanel.HasJournalEntry`일 때 `journal_entry_content`를 보여 준다. 종료 화면 `concluded_journal_entry_content`에는 삽입 자리가 없다.

화면 위쪽부터 순서대로 읽는다. 문서의 배치도와 기존 스킬에는 **`custom_widget_container_buttons`**가 빠져 있다. 아홉 자리 모두 `parentanchor = hcenter`, `direction = vertical`인 `flowcontainer`다.

| `container` | 위치와 기본 표시 변화 |
| --- | --- |
| `custom_widget_container_je_icon` | 맨 위의 삽화와 원형 틀, 아이콘, 진행 중 체크, 디버그 ID와 보정치를 함께 가린다. DLC 배지는 별도로 `JournalEntry.IsDLCContent`를 따른다. |
| `custom_widget_container_1` | 상단 그림과 보정치 아래, 만료 안내(`GetTimeoutTooltip`)와 상태(`GetStatusDesc`) 앞이다. |
| `custom_widget_container_2` | 상태 다음, 버튼 영역 앞이다. 상단 그림을 교체했을 때 나오는 별도 보정치 줄을 숨긴다. 2번만으로는 기본 버튼을 가리지 않는다. |
| `custom_widget_container_buttons` | 2번과 3번 사이. `GetScriptedButtons`의 기본 격자 전체를 가린다. `ScriptedButton.IsAutocomplete`인 목표도 이 격자에 속한다. |
| `custom_widget_container_3` | 버튼 다음, `GetScriptedProgressBars` 앞이다. 기본 막대는 남는다. |
| `custom_widget_container_4` | 스크립트 막대와 저널 목표 막대, 증감 조건(`GetAdvanceDesc`·`GetDepleteDesc`) 다음, 본문 `GetReason` 앞이다. |
| `custom_widget_container_5` | 본문 다음, `GetInvolvedCountries`의 관여국 목록 앞이다. |
| `custom_widget_container_6` | 관여국 다음, `complete_text` 앞이다. 이 영역은 `GetProgressDesc`와 `GetOutcomes`의 조건·효과를 그린다. 만료 결말은 `IsTimeout` 검사로 조건 설명을 생략한다. |
| `custom_widget_container_7` | `complete_text` 뒤, 튜토리얼 구분선과 버튼 앞이다. |

**보정치가 사라지면** `TIMED AND SCALING MODIFIERS ALT`의 `visible`을 본다. `custom_widget_container_je_icon`에 등록하고 2번에는 등록하지 않았을 때, `GetTimedModifiers`나 `GetScalingModifiers`에 항목이 있으면 1번 앞에 별도 줄이 생긴다. 2번만 쓰면 상단 그림 안의 보정치는 그대로다.

## 3. 바닐라 발췌와 빈 틀

`je_great_game_control`은 `context = none`이라 소유국을 전제하지 않는다. 3번에는 플레이어의 활성 저널 중 `je_group_great_game`에 속한 것만 나열한다. 현재 연 저널과 같은 유형을 빼고 행마다 `AccessPlayer.GetJournalEntry(JournalEntryType.Self)`를 문맥으로 삼는다.

```txt
# 출처: game/common/journal_entries/00_player_objectives_great_game.txt
je_great_game_control = {
# (생략)
	scripted_progress_bar = great_game_core_progress_bar

	widget = {
		gui = "gui/journal_entry_widgets/great_game_widgets.gui"
		name = "widget_je_great_game_active_je_list"
		container = "custom_widget_container_3"
	}
# (생략)
}
```

```gui
# 출처: game/gui/journal_entry_widgets/great_game_widgets.gui
### Great Game JE List
flowcontainer = {
	name = "widget_je_great_game_active_je_list"

	flowcontainer = {
		direction = vertical
		parentanchor = hcenter
		spacing = 4
		datamodel = "[AccessPlayer.GetGroupsForActiveJournalEntries]"

		item = {
			flowcontainer = {
				visible = "[ObjectsEqual(JournalEntryGroup.Self, GetJournalEntryGroup('je_group_great_game').Self)]"
				direction = vertical
				spacing = 4

				textbox = {
					autoresize = yes
					align = nobaseline
					default_format = "#title"
					margin_bottom = 2
					text = "je_great_game_control_active_je_list_header"
				}

				flowcontainer = {
					direction = vertical
					spacing = 4
					ignoreinvisible = yes
					datamodel = "[JournalEntryGroup.GetActiveJournalEntryTypes(GetPlayer.Self)]"

					item = {
						journal_entry = {
							visible = "[Not(ObjectsEqual(JournalEntryType.Self, JournalEntryPanel.GetJournalEntryType.Self))]"
							datacontext = "[AccessPlayer.GetJournalEntry(JournalEntryType.Self)]"
						}
					}
				}
			}
		}
	}
}
```

**빈 틀**의 첫 블록은 바닐라 10건처럼 저널의 `immediate` 앞에 둔다. `journal_entries.md`는 `outcome` 뒤에서 `widget`을 설명한다. 둘째는 `mod/gui/journal_entry_widgets/my_feature_widgets.gui` 최상위에 둔다.

파일명과 `gui` 경로의 `my_`만 `eafp_`로 바꾼다. 두 `name`은 `mod/common/journal_entries/eafp_mongolia_journal_entries.txt`의 `widget_je_eafp_mgl_unification`처럼 `widget_je_eafp_`로 시작하는 같은 이름을 쓴다. 기존 키는 유지한다. 탭으로 들여쓰고 UTF-8 BOM과 CRLF로 저장한다.

```txt
# 견본
	widget = {
		gui = "gui/journal_entry_widgets/my_feature_widgets.gui"
		name = "my_je_feature"
		container = "custom_widget_container_3"
	}
```

```gui
# 견본
flowcontainer = {
	name = "my_je_feature"

	flowcontainer = {
		direction = vertical
		parentanchor = hcenter
		spacing = 4

		# 여기에 표시할 요소를 넣는다.
	}
}
```

빈 틀만으로는 아무것도 보이지 않는다. 시험할 때 발췌의 `textbox`를 넣고 `text`를 기존 현지화 키로 바꾼다.

`visible`로 자식을 숨길 때는 바깥 `flowcontainer`에 `ignoreinvisible = yes`를 고려한다. 바닐라에서 등록한 최상위 객체 9개 중 7개가 쓴다.

## 4. 데이터를 어디서 읽는지 정한다

`game/gui/journal_entry.gui`의 `journal_entry_content`에 `datacontext = "[JournalEntryPanel.AccessJournalEntry]"`가 있다. `JournalEntry`는 열린 저널이다. 목록의 `item`이 받은 대상과 구별한다. 새 변수를 만들기 전 [기존 값 재사용 원칙](../victoria-3-modding/SKILL.md#required-reuse-existing-systems-and-minimize-new-state)을 적용한다.

### 저널과 소유국

`context = none`이면 `JournalEntry.GetCountry`를 전제하지 않는다. `rlit_widgets.gui`는 `JournalEntry.GetCountry.IsValid`로 표시를 거른다.

`game/gui/journal_entry_widgets/tsarpoints_widgets.gui`의 `widget_je_tsarpoints_featured_je`는 행에 연결한 저널에서 `JournalEntry.HasVariable('tp_favourite_je_var')`를 검사한다. `game/gui/journal_entry_widgets/ep2_japan_widgets.gui`의 천황 초상은 `JournalEntry.GetCountry.MakeScope.Var('emperor_var').GetCharacter`로 소유국 변수를 읽는다. 플레이어를 뜻하는 `GetPlayer`로 바꾸면 조회 대상이 달라질 수 있다.

### 인물 목록

`game/common/journal_entries/00_meiji_restoration.txt`의 `je_meiji_restoration`은 `immediate`와 `on_weekly_pulse`에서 `je_meiji_restoration_update_daimyos`를 부른다. `game/common/scripted_effects/00_sgui_effects.txt`의 이 효과는 기존 `daimyos_list`를 비우고 살아 있는 `daimyo_var` 보유자를 소유국 목록에 넣는다.

`ep2_japan_widgets.gui`의 `widget_je_meiji_restoration_daimyos_list`는 `fixedgridbox`의 `datamodel`에 `[JournalEntry.GetCountry.MakeScope.GetList('daimyos_list')]`를 쓴다. `item`의 `ep2_meiji_restoration_daimyos_widget` 안에서 `Scope.GetCharacter`로 문맥을 잡고 `Scope.GetCharacter.IsValid`로 표시를 거른다. 목록이 안 보이면 `GetVariableSystem.Exists('daimyos_list_toggle')`과 목록을 채운 나라를 확인한다.

### 관여국별 막대

`mod/common/journal_entries/eafp_scramble_for_korea.txt`의 `je_scramble_for_korea`는 `immediate_all_involved`와 `on_become_involved_after_activation`에서 각 나라의 영향력을 초기화한다.

`mod/gui/journal_entry_widgets/eafp_je_scramble_for_korea.gui`의 `eafp_korea_scramble_influence`는 `datamodel = "[JournalEntry.GetInvolvedCountries]"`를 쓴다. 행마다 `Country`가 주어진다. `blockoverride "values"`에서 `min = 0`, `max = 100`으로 놓고 `value`에 `[Country.MakeScope.Var('scramble_for_korea_participants_influence').GetValue]`를 넣는다.

`game/gui/journal_entry.gui`에서 스크립트 막대의 기본형은 `JournalEntry.GetCurrentBarProgress(ScriptedProgressBar.Self)`를, 저널 목표 막대는 `FixedPointToFloat(JournalEntry.GetGoalProgressPercent)`를 쓴다. 둘 다 범위는 0부터 1까지다. 이 비율을 영향력 막대에 그대로 넣으면 최대치에서도 1%만 찬다.

## 5. 버튼의 동작을 연결한다

**저널에 등록한 버튼을 다시 배치할 때**는 `game/common/journal_entries/08_tsarpoints.txt`의 `je_tsarpoints_master`와 `game/gui/journal_entry_widgets/tsarpoints_widgets.gui`를 함께 연다. `custom_widget_container_buttons`에 등록한 `widget_je_tsarpoints_buttons`에는 크기 `{ 0 0 }`인 자식만 있다. 실제 버튼은 2번의 `widget_je_tsarpoints_modifiers` 안에서 `panel_dropdown`에 `JournalEntry.GetScriptedButtons`를 연결해 그린다. `tsarpoints_decree_button` 안의 `button`에 붙은 `enabled`는 `[IsValid( ScriptedButton.ExecuteEffect )]`, `onclick`은 `[Execute( ScriptedButton.ExecuteEffect )]`다. 이 클릭에는 별도 `scripted_guis`가 필요 없다. 기본 격자는 등록 여부로 숨기므로 목록을 접어도 돌아오지 않는다.

**위젯에서 정책을 바꿀 때**는 `mod/gui/journal_entry_widgets/eafp_je_colonize_korea_widgets.gui`의 `eafp_ck_panel`을 본다. `JournalEntry.GetCountry`를 문맥으로 잡고 정책 선택지의 플래그 이름으로 `GetScriptedGui(Scope.GetFlagName)`를 찾는다. `mod/common/scripted_guis/eafp_colonize_korea_sgui.txt`의 `eafp_ck_admin_retain`처럼 `scope = country`인 동작에는 `GuiScope.SetRoot(Country.MakeScope).End`를 넘긴다. 여기서는 `ScriptedGui.IsShown`이 거짓이면 현행 정책을 클릭 없이 표시한다. 다른 정책은 `Country.IsLocalPlayer`와 `ScriptedGui.IsValid`가 모두 참일 때만 버튼이 활성화된다. 클릭하면 같은 루트로 `ScriptedGui.Execute`를 호출한다.

이 위젯의 주석에 따르면 조회용 플래그를 그대로 번역하면 `Scope.GetFlagName`이 번역문을 돌려줘 조회가 어긋난다. `mod/localization/korean/eafp_colonize_korea_l_korean.yml`의 `eafp_ck_admin_retain_name`처럼 표시용 키에만 `_name`을 붙인다.

기존 지침의 `AddScope`는 추가 대상을 받는 정의에 맞춰 쓴다. `game/common/scripted_guis/journal_entry_sguis.txt`의 `je_meiji_restoration_get_faction_sgui`는 `scope = state`와 `saved_scopes = { frame }`을 받는다. `ep2_japan_widgets.gui`의 `ep2_meiji_restoration_faction_button`은 `State.MakeScope`를 루트로 두고 `frame`을 추가해 `IsValid`로 아이콘을 고른다. 접기와 펼치기는 기존 지침의 `GetVariableSystem`을 따른다.

**지도 모드 버튼**을 요청받으면 주 패널 이동, 주별 색 표시, 지도 모드 전환을 구별한다. `mod/gui/journal_entry_widgets/`의 9개 파일에서 지도 모드를 직접 바꾸는 버튼은 확인하지 못했다.

- `mod/gui/journal_entry_widgets/eafp_concessions_in_china.gui`의 `button_icon_goto`는 `InformationPanelBar.OpenStatePanel(State.AccessSelf)`로 해당 주의 패널을 연다.
- `mod/common/journal_entries/eafp_07_korea_colonization.txt`의 `REPLACE:je_colonize_korea`에서 정책 버튼은 위젯에 있다. 지도 바탕·빗금·툴팁은 저널의 `map_color`·`map_color_second`·`map_tooltip`에 있고 지도 쪽 루트는 주다. `game/common/journal_entries/journal_entries.md`의 `Journal Entry Map Mode`와 대조한다.
- `game/gui/goods_panel.gui`의 `map_modes_single_button_minimized`는 `GoodsPanel.GetMapModeList`를 받아 `RightClickMenuManager.ToggleMapModes`로 선택 메뉴를 연다. `mod/documentation/data_types_uncategorized.txt`에서 `JournalEntryPanel`의 `GetMapModeList`는 확인되지 않는다. 상품 패널의 호출을 그대로 옮기지 않는다.

## 6. 여러 저널에서 공유하고 폭을 맞춘다

- 공유할 때는 `gui`와 `name`을 맞춘다. `game/common/journal_entries/00_rlit_journal_entries.txt`의 `je_rlit_golden_age`와 `je_rlit_crossroads`는 모두 4번에 `game/gui/journal_entry_widgets/rlit_widgets.gui`의 `widget_je_rlit_routes`를 넣는다.
- 위치는 저널마다 달라도 된다. `mod/gui/journal_entry_widgets/eafp_je_bakuhantaisei.gui`의 `widget_je_bakuhantaisei_japan_regions`는 `mod/common/journal_entries/eafp_japan.txt`의 `je_bakuhantaisei`에서 6번, `mod/common/journal_entries/eafp_00_meiji_restoration.txt`에서 3번이다. 한쪽만 빠지면 그 저널의 등록과 위치부터 본다. 양쪽에서 사라지면 `mod/common/scripted_guis/eafp_japan_regions_sgui.txt`의 `eafp_japan_regions_visible`이 검사하는 전역 변수 `japan_daimyo_abolished`를 확인한다. 다이묘만 빠지면 `daimyo_datamodel`과 `mod/common/scripted_effects/eafp_japan_regional_effects.txt`의 `eafp_japan_refresh_region_daimyos`가 같은 주의 목록을 쓰는지 본다. 예를 들어 `eafp_japan_region_daimyos_$STATE$`에서 `$STATE$`가 `HOKKAIDO`면 GUI는 `eafp_japan_region_daimyos_HOKKAIDO`를 읽는다.
- 한 자리에도 여러 위젯이 들어간다. `je_tsarpoints_master`는 3번에 `widget_je_tsarpoints_active_je_list`와 `widget_je_tsarpoints_featured_je`를 각각 등록한다. 두 객체의 GUI 정의 순서는 등록 순서와 반대다. 표시 순서는 게임에서 확인한다.
- `game/gui/journal_entry.gui`의 `@panel_width`는 540이다. 각 자리의 폭은 고정되지 않았다. 본문 `GetReason`은 폭 510에 좌우 여백 15, 기본형 막대는 504×30, 기본 상단 그림 영역은 560×120이다. 본문에 맞출 때는 `widget_eafp_concessions`처럼 `min_width`와 `max_width`를 510으로 맞추고 자식의 폭과 간격을 합산한다. 상단 교체 시 `eafp_ck_panel`처럼 왼쪽 위 DLC 배지 자리를 남긴다.

## 7. 끝내기 전 확인

저장소 뿌리에서 이름과 자리 번호를 작업 대상에 맞춰 검색한다. `rg`가 없는 셸에서는 에이전트의 검색 도구로 같은 패턴을 찾는다.

```powershell
$game = 'D:\SteamLibrary\steamapps\common\Victoria 3\game'
rg -n -C 1 -F 'widget_je_bakuhantaisei_japan_regions' common/journal_entries gui/journal_entry_widgets -g '*.txt' -g '*.gui'
rg -n -C 1 'custom_widget_container_(3|6)' "$game\gui\journal_entry.gui"
```

이 예에서는 저널 두 곳과 최상위 정의 한 곳이 나온다. 각 자리의 `name`과 `HasCustomWidget` 인수가 같아야 한다. 바닐라 객체를 재사용했다면 `game/gui/journal_entry_widgets/`에서도 정의를 찾는다.

실행 검증은 [런타임 QA](../victoria-3-runtime-qa/SKILL.md)에 맡긴다. 공유한 저널을 각각 열고 목록이 비었을 때와 찼을 때를 비교한다. 긴 이름이 옆 수치와 겹치지 않고 막대가 표시값과 맞아야 한다. 비활성 버튼은 눌리지 않고 활성 버튼은 클릭 한 번에 한 번만 작동해야 한다. 교체한 기본 요소만 빠지고 종료 화면에는 위젯이 남지 않아야 한다. [검증 지침](../victoria-3-modding/references/validation.md#runtime-logs)에 따라 `error.log`에서 변경한 위젯·데이터 문맥·현지화·그림 관련 새 오류가 없는지 확인한다.
