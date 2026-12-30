---
name: victoria-3-gui-panel
description: Victoria 3 동아시아 플레이버 팩에서 독립 창과 화면 패널을 만들거나 바닐라 GUI를 고칠 때 쓴다. gui/*.gui, gui/scripted_widgets, common/scripted_guis, popup, panel, template, blockoverride, datacontext, datamodel, GetVariableSystem을 다룬다. 저널 안에 삽입하는 위젯은 제외한다.
---

# Victoria 3 독립 창과 패널

`game/`은 Victoria 3 1.15.3의 바닐라 `game` 폴더, `mod/`는 이 저장소의 뿌리다.

독립 창을 붙일 때는 [작은 창 발췌와 등록 견본](references/popup.md)을 함께 연다. 기존 패널은 `game/gui/*_panel.gui`에서 선언을 찾고 그 이름으로 생성 위치를 찾는다. 저널 안의 `widget`과 `custom_widget_container_1` 등은 `victoria-3-je-widget`에 맡긴다.

## 1. 화면에 붙이는 곳부터 고른다

**독립 창을 추가할 때**는 `game/gui/scripted_widgets/scripted_widgets.md`를 읽는다. 시작할 때 등록 한 줄마다 위젯 하나를 만든다. 같은 위젯을 두 번 등록하면 같은 자리에 겹칠 수 있다. 여러 등록 파일을 읽으므로 새 기능에 고유한 파일 경로와 이름을 쓸 수 있다.

- 바닐라의 이 폴더에는 등록용 `.txt`가 없다. 문서 예시 앞의 `-`는 목록 기호다. 실제 형식은 `mod/gui/scripted_widgets/eafp_scripted_widgets.txt`의 `gui/eafp_debug_widget.gui = eafp_debug_widget`이다.
- 왼쪽은 `gui/`로 시작하는 경로다. 오른쪽은 `mod/gui/eafp_debug_widget.gui`의 최상위 `widget` 안에 있는 `name`과 맞춘다. 이 위젯은 `on_finish`에서 `mod/common/scripted_guis/eafp_debug_sgui.txt`의 효과를 실행하므로 등록 방식만 참고한다.
- 새 창은 기존 창을 통째로 복사하지 않아도 된다. 대신 여는 단추를 따로 두고, 게임 밖이나 관전 중에 보일지 정한다. 등록만으로 바닐라 정보 패널의 뒤로 가기나 닫기 기능까지 연결된다고 가정하지 않는다.

**바닐라 패널을 고칠 때**는 `game/gui/countries_panel.gui`의 `type countries_panel`과 `game/gui/ingame_hud.gui`의 `countries_panel = {}`를 대조한다. `countries_panel = {}`는 `template information_panels` 안에 있다. 같은 파일에서 `name = "message_feed_widget"`인 `hbox`를 찾는다. 여기서 `using = information_panels`로 이 묶음을 넣는다. 먼저 기존 호출부에서 필요한 `block`만 바꿀 수 있는지 찾는다.

예를 들어 국가 목록의 기존 정렬 단추를 직접 바꾸려면 `game/gui/countries_panel.gui`를 모드의 `gui/countries_panel.gui`로 복사한 뒤 해당 `sort_button`만 고친다. 이미 모드에 그 파일이 있으면 기존 변경을 보존한다. 같은 경로를 덮어쓸 때는 파일 전체를 기준으로 작업한다. 일부만 옮기면 함께 정의된 창이나 단추가 빠질 수 있다. 같은 파일을 바꾸는 모드와 충돌할 수 있고, 게임 갱신 뒤에는 바뀐 원본과 다시 대조해야 한다. `mod/docs/vanilla_1.15.2_compat.md`의 비교 방법과 A1에 같은 경로의 파일을 덮어써서 바닐라 변경이 빠진 사례가 있다.

**다른 파일에서 이름이 겹칠 때**는 파일 경로와 별개로 선언을 찾는다. 여러 모드를 켠 1.15.3 실행의 `logs/gui.log`에서 `pdx_gui_factory.cpp`가 다음 중복을 기록했다.

| 나중에 읽던 바닐라 파일과 선언 | `already registered at`이 가리킨 경로 |
| --- | --- |
| `game/gui/culture_panel.gui`의 `type society_panel` | `gui/com_gui_society_panel.gui` |
| `game/gui/block_windows.gui`의 `template fullscreen_hide` | `gui/00_com_fullscreen_hide.gui` |

오른쪽은 함께 켠 다른 모드의 파일이다. `mod/gui/`의 `.gui`에서 찾은 `type` 23개는 모두 `eafp_`로 시작하고 같은 이름이 `game/gui/`에는 없었다. 로그로 먼저 등록된 곳은 알 수 있지만 최종 화면에 쓰인 정의나 파일명 정렬에 따른 우선순위는 확인하지 못했다. 의도적으로 겹쳐야 한다면 격리한 실행에서 식별할 수 있는 제목이나 위치로 바꾸고, 모드 조합별로 로그와 실제 화면을 대조한다. 새 이름은 `types` 묶음 이름만 바꾸지 말고 `type`과 `template` 자체에 `eafp_`를 붙인다.

## 2. 공용 창에서 필요한 부분만 바꾼다

`game/gui/block_windows.gui`의 `types windows` 아래에서 사용할 바탕을 고른다.

| 구성 | `type default_popup = window` | `type default_block_window = widget` |
| --- | --- | --- |
| 위치와 바탕 | 가운데 정렬, `movable = yes`, `layer = popups`. `popup_bg.dds`와 `popup_bg_frame` | `sidepanel_plus_sidebar_size`, `sidepanel_filler_bg`, `default_bg`를 사용하고 세로로 늘어난다. |
| 머리글 | `popup_top_header`, `window_header_name`의 기본값은 `text = ""` | `sidepanel_top_header`, `window_header_name`의 기본값은 `raw_text = "Default Window Name"` |
| 닫기 | `header_close_button_visibility`가 기본 `visible = no`다. 켤 때 `header_close_button`도 바꾼다. | `close_button_large`가 `InformationPanelBar.ClosePanel`을 호출한다. 뒤로 가기는 `back_button_large`다. |
| 본문 | `scrollarea`의 `maximumsize = { -1 600 }`. 아래에 `fixed_bottom`이 있다. | `fixed_top`과 `fixed_bottom` 사이에 `default_block_window_scrollarea`가 있다. |

두 창 모두 `scrollbarpolicy_horizontal = always_off`로 가로 스크롤을 끈다. `scrollbar_vertical`에 `game/gui/core.gui`의 `vertical_scrollbar`를 쓴다. `scrollwidget` 안의 `scrollarea_content`에 본문을 넣는다. 기본 내용에는 높이 1000인 임시 `widget`이 있다. 닫기 단추의 기본 호출은 두 창 모두 정보 패널용이다. 독립 창에서는 닫기 동작을 바꿔 그 창의 표시 키를 지운다.

- `types`는 타입 선언을 묶는다. `type`은 바탕 타입을 받아 새 타입을 정의한다. `game/gui/countries_panel.gui`의 `types countries_panel_types` 안에 `type countries_panel = default_block_window`가 있다. 실제 생성 위치는 앞에서 찾은 `countries_panel = {}`다.
- `template`은 속성이나 자식 묶음을 정의한다. `using`으로 그 자리에 넣는다. `game/gui/shared/layout.gui`의 `default_list_position`은 `parentanchor`와 `widgetanchor`를 모두 `hcenter|top`으로 둔다. `game/gui/shared/buttons.gui`의 `default_button`은 `button` 안에서 쓴다.
- `block`은 이름을 붙여 둔 교체 지점이다. `blockoverride`는 같은 이름의 내용을 갈아 끼운다. `countries_panel`은 `window_header_name`에 `text = "COUNTRIES_TITLE"`을 넣고 `fixed_top`에는 정렬 단추를 둔다. `default_block_window`에서는 `window_header` 전체를 바꾸면 그 안의 닫기 단추도 빠진다. `default_popup`의 닫기 단추는 `header` 밖의 별도 `container`에 있다.
- `game/gui/shared/backgrounds.gui`에서 `popup_top_header`와 `popup_bg_frame`은 타입이고 `default_bg`와 `sidepanel_top_header`는 템플릿이다. `game/gui/shared/button_icons.gui`의 `close_button_large`는 `close_button`을 바탕으로 크기를 `{ 47 47 }`로 정한다.

## 3. 데이터 함수의 입력과 반환형을 확인한다

`game/gui/modifiers_panel.gui`의 `modifier_list`에서 시작한다. `modifier_list_content`에 `datacontext = "[ModifiersPanel.GetModifier]"`로 객체를 넘긴다. 그 안에서는 `Modifier.IsEmpty`를 읽을 수 있다. `datamodel = "[Modifier.GetEntries]"`는 목록이고 `item`은 각 원소에 그릴 한 항목이다. 항목 안에서는 `ModifierEntry.GetName`과 `ModifierEntry.GetFormattedValue`를 쓴다. 빈 목록을 구분하려면 같은 파일의 `IsDataModelEmpty(ModifiersPanel.GetTimedModifiers)`를 본다.

저장소 뿌리에서 함수 이름과 그 아래의 `Definition type`, `Return type`을 함께 읽는다.
`rg`가 없는 셸에서는 에이전트의 검색 도구로 같은 패턴을 찾는다.

```powershell
rg -n -A 3 '^(ModifiersPanel\.GetModifier|Modifier\.GetEntries|ModifierEntry\.GetName|GetPlayer|Country\.MakeScope)$' documentation/data_types_uncategorized.txt
rg -n -A 3 '^(GuiScope$|GetScriptedGui\(|TopScope\.(AddScope\(|SetRoot\(|End$)|ScriptedGui\.(IsShown|IsValid|Execute|ExecuteTooltip)\()' documentation -g 'data_types_*.txt'
rg -n -A 3 '^(GetVariableSystem$|VariableSystem\.(Clear|Set|Exists|HasValue|Toggle)\()' documentation/data_types_common.txt
```

`mod/documentation/data_types_uncategorized.txt`에는 `ModifiersPanel.GetModifier`가 `Promote`와 `Function`에 모두 나온다. 앞쪽 반환형은 `Modifier`이고 뒤쪽은 `[unregistered]`다. `Modifier.GetEntries`의 반환형도 `[unregistered]`다. 이때 원소 타입과 실제 인수는 원본의 `item`과 호출식을 보고 정한다. 독립 창에 `ModifiersPanel` 같은 다른 패널의 데이터가 있다고 가정하면 내용이 비거나 식이 실패할 수 있다.

`visible`은 표시 여부, `enabled`는 사용 가능 여부다. 둘에는 참·거짓을 넣고 `onclick`에는 누를 때 할 일을 넣는다. `game/gui/character_panel.gui`는 `character_is_captain_nemo_sgui`의 `IsValid`를 `visible`에 쓴다. 비활성 단추도 보여야 한다면 실행 조건을 `enabled`에 둔다. 예를 들어 `game/gui/popups.gui`의 `diplomatic_proposal_break`는 `DECLINE` 단추의 `enabled`에서 `IsValid`를 검사한다.

## 4. 창을 여닫는 상태와 게임 효과를 나눈다

**표시 상태**는 `mod/documentation/data_types_common.txt`의 `GetVariableSystem`으로 읽고 쓴다. 여러 창에서 같은 키를 쓰면 서로 영향을 줄 수 있다. 열림 여부를 기억할 때만 전용 키 하나를 쓰고, 저장할 게임 상태는 [기존 스크립트 원칙](../victoria-3-modding/SKILL.md#required-reuse-existing-systems-and-minimize-new-state)을 따른다.

- 열기와 닫기가 따로 있으면 `game/gui/market_panel.gui`의 `tariffs_show_all`처럼 `Set('my_panel_open', 'true')`로 만들고 `Exists('my_panel_open')`로 표시를 판정한다. 닫을 때는 `Clear('my_panel_open')`으로 없앤다. `Exists`는 키가 있는지를 보므로 문자열 `'false'`를 넣어 닫지 않는다.
- `game/gui/politics_panel_overview.gui`의 `EXILED_AGITATORS`와 `CANCEL` 단추는 각각 `Toggle('politics_overview_exile_pool')`로 상태를 뒤집는다. 목록의 `visible`은 같은 키를 `Exists`로 검사한다. `game/gui/politics_panel.gui`에서는 이 키가 있을 때 뒤로 가기를 누르면 `Clear`로 지운다.
- 탭 값까지 구별하려면 `game/gui/outliner.gui`의 `HasValue('outliner_tab', 'economy')`를 본다. `game/gui/message_settings.gui`에서도 `'true'`와 `'false'`를 쓰는 `message_settings_notification_types`는 `HasValue`로 비교한다.

**게임 조건과 효과**는 `game/common/scripted_guis/scripted_guis.md`와 실제 `.txt`를 함께 본다. 바닐라의 이 폴더에는 `*_sguis.txt` 5개와 최상위 키 36개가 있고, 36개 모두 `_sgui`로 끝난다. 모드의 파일명 예는 `mod/common/scripted_guis/eafp_debug_sgui.txt`다.

1. `scope`는 루트의 종류다. `scope = country`에 플레이어 국가를 넘길 때는 `GuiScope.SetRoot(GetPlayer.MakeScope).End`를 쓴다. `mod/documentation/data_types_gui.txt`에서 `GuiScope`는 `TopScope`, `GetScriptedGui`는 `ScriptedGui`를 돌려준다. 이어지는 메서드는 `mod/documentation/data_types_script.txt`에서 찾는다. `GetPlayer`의 `Global promote` 반환형은 `Country`, `Country.MakeScope`의 반환형은 `Scope`다.
2. 추가로 읽을 대상은 `saved_scopes`에 이름을 적고 `.End` 앞에서 `.AddScope`로 보낸다. 문서는 `saved_scopes`를 `effect` 뒤에 열거한다. 실제 `game/common/scripted_guis/journal_entry_sguis.txt`의 `je_meiji_restoration_get_faction_sgui`는 `scope = state`, `saved_scopes = { frame }`, `is_shown`, `is_valid` 순서다.
3. 위 예에서 `is_shown`은 소유국에 `je_meiji_restoration`이 있는지 검사하고 `frame`은 읽지 않는다. `game/gui/states_panel.gui`는 `IsShown`에 `State.MakeScope`를 루트로 보낸다. 플레이하거나 관전하는 국가가 그 주의 소유국인지도 `ObjectsEqual`로 따로 확인한다. `is_valid`는 `scope:frame`도 읽는다. `game/gui/journal_entry_widgets/ep2_japan_widgets.gui`의 `ep2_meiji_restoration_faction_button`은 `IsValid`에 `GuiScope.SetRoot( State.MakeScope ).AddScope( 'frame', MakeScopeValue( '(CFixedPoint)0') ).End`를 넘긴다. 각 식이 실제로 읽는 이름과 값을 맞춘다.
4. `GetScriptedGui('my_panel_confirm_sgui')`로 정의를 찾는다. 표시 조건 `is_shown`은 `IsShown`으로, 사용 조건 `is_valid`는 `IsValid`로 묻는다. `effect`를 실행할 때는 `Execute`를 호출한다. `ExecuteTooltip`은 효과 설명을 만들어 반환한다. `game/gui/right_click_menu.gui`와 `game/common/scripted_guis/debug_sguis.txt`의 `debug_kill_character_sgui`에서 `onclick`과 `tooltip`에 같은 루트를 넘기는 부분만 참고한다. 단추가 비활성화되거나 숨겨진 이유를 설명할 때 참고할 `ScriptedGui.IsValidTooltip`과 `ScriptedGui.IsShownTooltip`은 `mod/documentation/data_types_script.txt`에서 모두 `CString`을 반환한다. `game/gui/`와 `mod/gui/`에는 두 함수의 사용 예가 없으므로 적용할 때 실제 화면에서 설명이 제대로 나오는지 시험한다.
5. 실행 직전에도 조건을 지켜야 한다면 `mod/common/scripted_guis/eafp_colonize_korea_sgui.txt`의 `eafp_ck_admin_status`처럼 `effect` 안의 `if`와 `limit`에서 조건을 다시 확인한다. 바닐라 36개 중 `is_valid`와 `effect`를 함께 둔 예는 없어 [견본](references/popup.md)에서는 이 모드의 필드 순서를 따랐다. 문서의 `ai_is_valid` 기본값은 거짓이다. 문서에서 `is_shown`과 `is_valid`의 기본값은 확인하지 못했다. 필요한 조건은 직접 쓰고 표시와 클릭을 따로 시험한다.

## 5. 폭과 높이를 따로 점검한다

- `game/gui/countries_panel.gui`의 정렬 단추는 `texture = "gfx/interface/buttons/sort_button_icons/sort_icon_rank.dds"`를 쓴다. 경로 앞에 `game/`이나 `mod/`를 붙이지 않는다. 바닐라 파일은 `game/gfx/interface/buttons/sort_button_icons/sort_icon_rank.dds`에 있다. 새 그림은 같은 방식으로 `mod/gfx/` 아래의 실제 파일과 대조한다.
- 폭을 나눠 쓰는 행은 `countries_panel`의 `hbox`처럼 `layoutpolicy_horizontal = preferred`와 `layoutstretchfactor_horizontal`을 함께 본다. 국가명은 `size = { 100% 100% }`인 `textbox`에 `elide = right`를 둔다. 생략하면 안 되는 본문에는 [발췌](references/popup.md)의 `autoresize = yes`, `maximumsize`와 `multiline = yes`를 쓴다.
- `container`에 고정 `size`를 주면 자식에 맞춰 크기를 정한다는 경고가 `gui.log`에 남을 수 있다. 고정된 칸에는 `widget`을 쓰고 긴 목록은 `scrollarea_content`에 넣는다. 스크롤해도 보여야 할 단추는 `fixed_bottom`으로 뺀다. 큰 고정 창은 `game/gui/window_component_library.gui`의 `component_library_window`에서 `ScaleToFitElementInside`를 확인한다.

## 6. 변경 사항을 다시 불러와 확인한다

1. [모드 검사 절차](../victoria-3-modding/references/validation.md)를 따르고 등록 행, 최상위 `name`, `GetScriptedGui`의 키, 각 언어의 `text`와 툴팁 키를 대조한다. 문안과 표기는 [현지화 형식](../victoria-3-text-writing/references/localization-syntax.md)을 따른다.
2. 등록한 위젯은 게임 시작 시 생성된다. 등록을 바꿨으면 게임을 완전히 종료한 뒤 해당 모드를 켜고 다시 시작한다. `game/gui/console.gui`에서 `gui.debug`는 GUI 디버그, `gui_editor`는 편집기, `reload texture`는 텍스처용이다. `GUI.CreateWidget gui/window_component_library.gui component_library_window`는 공용 부품을 보여 주는 창을 여는 예다. 실행 중 `.gui`를 다시 읽는 명령이나 자동 갱신 조건은 확인하지 못했다. 갱신 여부를 시험하려면 `.gui`에서 제목이 참조하는 키 하나를 다른 기존 키로 바꿔 재시작 전후를 비교한다.
3. 작은 화면과 큰 화면, 서로 다른 UI 배율에서 열기, 닫기, 다시 열기를 시험한다. 독립 창은 한 개만 열려야 한다. 다른 정보 패널을 열어 둔 채 닫기 단추와 `close_window` 단축키가 각각 어느 창을 닫는지 본다. 긴 번역에서도 머리글과 닫기 단추가 겹치지 않고 마지막 행까지 스크롤할 수 있어야 한다. `is_shown`이 거짓이면 견본의 확인 단추가 사라져야 한다. `is_shown`이 참이고 `is_valid`가 거짓이면 단추가 보여도 눌리지 않아야 한다. 둘 다 참이면 견본에서는 툴팁에 설명이 나오고 클릭한 뒤 창이 닫히면서 열기 단추가 다시 보여야 한다. 실제 효과를 넣은 뒤에는 한 번 눌렀을 때 한 번만 적용되는지도 본다.
4. `%USERPROFILE%\Documents\Paradox Interactive\Victoria 3\logs`에서 이번 실행에 새로 생긴 메시지를 본다. `gui.log`에서 `already registered at`과 배치 경고를 찾는다. `error.log`에서 식이 실패한 위치와 `Script location`을 찾고 `game.log`도 대조한다. 예를 들어 `is_subject_of trigger [ Invalid Country! ]`가 `mod/common/scripted_guis/eafp_mongolia_map_sgui.txt`를 가리킨 기록이 있다. 이때는 `eafp_map_mgl_subject_status`의 루트 국가와 `scope:journal_entry.owner` 양쪽을 확인한다. 새 충돌과 오류가 없고 위 화면 검사를 통과해야 한다. 실행 검증과 판정은 `victoria-3-runtime-qa`에 맡긴다.
