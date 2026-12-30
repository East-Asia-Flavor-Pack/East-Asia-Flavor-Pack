# 독립 팝업 발췌와 빈 틀

`game/`은 바닐라 `game` 폴더, `mod/`는 저장소 뿌리다.

## 작은 바닐라 창

`game/gui/popups.gui`의 `diplomatic_proposal_break`에서 아래쪽 거절·승낙 단추 부분만 생략했다. `game/gui/block_windows.gui`의 `default_popup`을 쓰고 닫기 단추의 표시와 동작을 각각 바꾼다. 제목과 본문 키는 `game/localization/korean/interfaces_l_korean.yml`에서 `Proposal`을 참조한다. 새 창에 그 객체가 없으면 두 키와 `PopupManager.HideProposal` 호출을 함께 바꾼다.

```gui
# 출처: game/gui/popups.gui
default_popup = {
	name = "diplomatic_proposal_break"

	blockoverride "window_header_name" {
		text = "DIPLOMATIC_PROPOSAL_BREAK_TITLE"
	}

	blockoverride "header_close_button_visibility" {
		visible = yes
	}
	blockoverride "header_close_button" {
		onclick = "[PopupManager.HideProposal(Proposal.AccessSelf)]"
		shortcut = "close_window"
	}

	blockoverride "scrollarea_content"
	{
		flowcontainer = {
			resizeparent = yes
			direction = vertical
			margin_top = 10
			margin_bottom = 15

			textbox = {
				autoresize = yes
				maximumsize = { 530 -1 }
				multiline = yes
				text = "DIPLOMATIC_PROPOSAL_BREAK_DESC"
				using = fontsize_large
			}
		}
	}
# (생략)
}
```

## 독립 창 한 벌

아래 견본은 원본에서 외교 제안에 쓰인 부분을 빼고 만든 틀이다. 게임에서 실행해 보지는 않았다. 파일에 옮길 때 `# 견본` 줄을 빼고 파일명과 내용의 `my_`를 `eafp_report_`처럼 기능명이 들어간 접두사로 일괄 교체한다. 새 파일은 UTF-8 BOM과 CRLF로 저장한다. 기존 기능에 열기 단추가 있으면 그 단추에 열기 동작을 넣고, 아래 `my_panel_launcher`와 첫 등록 행을 함께 뺀다.

### 화면과 단추

`mod/gui/my_panel.gui`에 최상위 객체 두 개를 둔다. 여는 단추는 `game/gui/error_deer.gui`의 `error_deer`처럼 아래쪽 가운데를 기준으로 둔다. `game/gui/ingame_hud.gui`의 `ingame_hud`와 같은 `layer_ingame_hud`를 쓴다. 위치는 다른 단추와 겹치지 않게 조정한다. `game/gui/topbar.gui`의 `hud_visibility`에 쓰인 세 조건에 `game/gui/culture_info_panel.gui`의 `GetPlayer.IsValid`와 열림 상태를 더했다. `mod/documentation/data_types_common.txt`의 `And5`는 다섯 조건이 모두 참일 때 참이다. `default_popup`의 `sound`에는 `trigger_on_create = yes`가 있어 시작 시 만들 창에서는 이 블록을 비웠다.

```gui
# 견본
widget = {
	name = "my_panel_launcher"
	parentanchor = bottom|hcenter
	position = { 0 -150 }
	size = { 220 42 }
	visible = "[And5(IsInGame, GetPlayer.IsValid, Not(IsPauseMenuShown), Not(IsGameOverScreenShown), Not(GetVariableSystem.Exists('my_panel_open')))]"
	layer = "layer_ingame_hud"

	button = {
		using = default_button
		size = { 100% 100% }
		text = "my_panel_title"
		onclick = "[GetVariableSystem.Set('my_panel_open', 'true')]"
	}
}

default_popup = {
	name = "my_panel"
	visible = "[And5(IsInGame, GetPlayer.IsValid, Not(IsPauseMenuShown), Not(IsGameOverScreenShown), GetVariableSystem.Exists('my_panel_open'))]"

	blockoverride "sound" {}

	blockoverride "window_header_name" {
		text = "my_panel_title"
	}

	blockoverride "header_close_button_visibility" {
		visible = yes
	}
	blockoverride "header_close_button" {
		onclick = "[GetVariableSystem.Clear('my_panel_open')]"
	}

	blockoverride "scrollarea_content"
	{
		flowcontainer = {
			resizeparent = yes
			direction = vertical
			margin_top = 10
			margin_bottom = 15

			textbox = {
				autoresize = yes
				minimumsize = { 530 -1 }
				maximumsize = { 530 -1 }
				multiline = yes
				text = "my_panel_desc"
				using = fontsize_large
			}
		}
	}

	blockoverride "fixed_bottom" {
		flowcontainer = {
			margin = { 10 10 }
			using = default_list_position

			button = {
				using = default_button
				size = { 250 42 }
				text = "my_panel_confirm"
				visible = "[GetScriptedGui('my_panel_confirm_sgui').IsShown(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
				enabled = "[GetScriptedGui('my_panel_confirm_sgui').IsValid(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
				onclick = "[GetScriptedGui('my_panel_confirm_sgui').Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
				onclick = "[GetVariableSystem.Clear('my_panel_open')]"
				tooltip = "[GetScriptedGui('my_panel_confirm_sgui').ExecuteTooltip(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
			}
		}
	}
}
```

제목 옆 닫기 단추는 표시 키만 지운다. `shortcut = "close_window"`는 `default_popup`의 `header_close_button` 블록 바깥에 이미 있다. 아래 확인 단추에는 원본의 `DECLINE`처럼 두 `onclick`을 둔다. 효과 실행과 닫기는 별도 호출이다. 성공했을 때만 닫아야 한다면 이 두 번째 호출을 그대로 쓰지 말고 실행 결과를 판정할 조건부터 정한다.

일시 정지 메뉴와 게임 종료 화면에서는 두 객체가 모두 숨겨지는지 본다. 기술 화면 등 전체 화면 패널에서도 열기 단추를 감춰야 한다면 `game/gui/ingame_hud.gui`의 `outliner_wars`처럼 자식 단추에 `using = half_and_fullscreen_hide`를 둔다. 이 템플릿 자체가 `visible`을 설정하므로 부모의 열림 조건과 분리한다.

### 시작 시 등록

`mod/gui/scripted_widgets/my_scripted_widgets.txt`에 쓴다. `game/gui/scripted_widgets/scripted_widgets.md`처럼 왼쪽의 같은 파일에서 오른쪽의 서로 다른 두 이름을 찾는다. `my_panel_open`은 표시 키이므로 등록하지 않는다.

```txt
# 견본
gui/my_panel.gui = my_panel_launcher
gui/my_panel.gui = my_panel
```

### 판정과 효과

`mod/common/scripted_guis/my_panel_sgui.txt`에 쓴다. `mod/documentation/triggers.log`의 `always`와 `is_ai`를 썼다. 효과는 `game/common/scripted_guis/diplomacy_sguis.txt`의 `annex_subject_liberty_desire_sgui`처럼 툴팁 문구만 둔다. `mod/documentation/effects.log`의 `custom_tooltip_no_bullet` 항목을 참고한다. 이 상태로 확인을 눌러도 게임 수치는 바뀌지 않는다.

```txt
# 견본
my_panel_confirm_sgui = {
	scope = country

	is_shown = {
		always = yes
	}

	is_valid = {
		is_ai = no
	}

	effect = {
		custom_tooltip_no_bullet = "my_panel_confirm_tt"
	}
}
```

직접 플레이할 때는 견본의 두 조건이 모두 참이므로 한 번에 한 조건만 바꿔 시험한다. `is_shown`의 `always = yes`를 `always = no`로 바꿔 확인 단추가 사라지는지 본 뒤 원래대로 되돌린다. 이어서 `is_valid`의 `is_ai = no`를 `always = no`로 바꿔 단추가 보여도 눌리지 않는지 확인하고 `is_ai = no`로 되돌린다.

### 현지화 키

`mod/localization/korean/my_panel_l_korean.yml`

```yml
# 견본
l_korean:
 my_panel_title: "국정 보고"
 my_panel_desc: "[GetPlayer.GetNameNoFlag]의 국정 보고서입니다."
 my_panel_confirm: "보고서 확인"
 my_panel_confirm_tt: "국정 보고서를 살펴봅니다."
```

`mod/localization/english/my_panel_l_english.yml`

```yml
# 견본
l_english:
 my_panel_title: "State Report"
 my_panel_desc: "A report on [GetPlayer.GetNameNoFlag]."
 my_panel_confirm: "Review Report"
 my_panel_confirm_tt: "Review the state report."
```

`mod/localization/simp_chinese/my_panel_l_simp_chinese.yml`

```yml
# 견본
l_simp_chinese:
 my_panel_title: "国情报告"
 my_panel_desc: "[GetPlayer.GetNameNoFlag]的国情报告。"
 my_panel_confirm: "查阅报告"
 my_panel_confirm_tt: "查阅国情报告。"
```

본문 식은 `game/localization/korean/interfaces_l_korean.yml`의 `FOREIGN_QUEUE_NO_INVESTORS_EMPTY_STATE`에서도 쓰인다. 한국어 단추에는 모드 제작자가 나중에 정한 규칙을 우선한다. 이름은 명사형으로 끝내고 설명에는 행동과 묘사만 쓴다. [기존 문안 지침](../../victoria-3-text-writing/references/writing-style.md)의 단추 설명 항목과 달리 조건, 비용, 수치, 기간, 결과는 넣지 않는다. 화면에 여는 대괄호 자체를 보일 때만 `\[`로 쓴다.
