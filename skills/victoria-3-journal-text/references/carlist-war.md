# 카를로스파 전쟁 한 벌과 세 언어 빈 틀

`game/`은 빅토리아 3 1.15.3의 `game` 폴더, `mod/`는 이 저장소의 뿌리다.

## 스크립트에서 18개 키 찾기

`game/common/journal_entries/06_the_carlist_wars.txt`의 `je_the_first_carlist_war`를 편다. `game/common/journal_entry_groups/00_journal_entries.txt`의 `je_group_global_international_situations`는 `context = none`이다. 두 진영의 플레이어가 모두 읽을 수 있도록 본문의 시점을 점검한다. 여기서는 저널이 쓰는 제목·본문·상태·조건, 등록한 막대와 버튼의 문구, 로비 설명, 결말과 그룹 이름을 센다. 이벤트·변화 요인·게임 개념은 각자의 기존 번역을 참조한다.

1. 저널 ID와 기본 `_reason`으로 두 줄을 찾는다. `status_desc`는 `carlist_war_skirmish_phase`가 있으면 첫째 상태, 그 밖에는 `always = yes`인 둘째 상태를 고른다. `_complete`는 `outcome`의 `trigger` 안에 있는 `custom_tooltip`의 `text`다. 여기까지 다섯 줄이다.
2. `game/common/scripted_progress_bars/00_ip4_carlist_wars_progress_bars.txt`의 `je_the_first_carlist_war_score_bar`에서 이름과 좌우 설명 세 줄을 찾는다. 왼쪽은 `spa_carlist_war_score`, 오른쪽은 `spc_carlist_war_score`다. 두 값의 차이를 번역문에서 직접 계산하지 않는다.
3. `game/common/scripted_buttons/spain_buttons.txt`의 `je_the_first_carlist_war_royal_expedition_button`과 `je_the_first_carlist_flush_them_out_button`에서 이름과 설명 네 줄을 찾는다. 이름 키에서는 두 ID 끝의 `_button`이 빠진다. 두 버튼의 `possible`에서 점수 조건 한 줄을 공유한다. 이 문구는 `OR` 안의 점수 비교만 설명한다. 다른 갈래인 날짜까지 이 키에 넣으면 점수와 날짜를 모두 요구하는 것처럼 읽힐 수 있다.
4. `is_shown_in_lobby`가 있어 로비 설명 한 줄을 찾는다. 결말 머리말 두 줄, 종결문 한 줄과 그룹 이름 한 줄은 바닐라 공용 키다. 고유 문안 14개와 공용 4개를 나눠 둔다.

## 한국어 원문

```yml
# 출처: game/localization/korean/ip4_carlist_war_l_korean.yml
l_korean:
 # Journal Entries
 je_the_first_carlist_war: "카를로스파 전쟁"
 je_the_first_carlist_war_reason: "@information! [concept_guerilla_war] 동안 승리가 점유 점수를 부여하지 않습니다. 대신 양쪽은 전투에서 승리할 때마다 점수를 누적하며, #b 왕실 원정#! 시작 시 긍정적인 변화 요인을 획득합니다. 변화 요인의 효과는 양측이 $concept_guerilla_war$ 동안 각자 획득한 점수에 따라 달라집니다. #b 이후에는 $concept_guerilla_war$이 보통의 전쟁으로 변합니다#!.\n$TOOLTIP_DELIMITER$\n#b 1833년, 페르난도 7세#!가 사망하며 스페인은 승계 위기에 휩쓸렸습니다. #b 1830년 국사조칙#!은 그의 딸인 #b 이사벨#!이 전통적으로 살리카 법전을 따라 승계를 결정하던 스페인 왕국의 왕위에 오를 수 있는 길을 열어 주었습니다.\n이는 왕의 남자 형제인 #b 카를로스#!를 정당한 후계자로 내세우던 보수주의 귀족층의 분노를 불러일으켰습니다.\n\n상황은 빠르게 치달아, #b 카를리스모#!, 즉 카를로스파라는 이름의 이질적인 반란 세력이 여럿 생겨났습니다. 이들의 우세한 세력 기반은 국가 북쪽에 있었으며, 특히 수십 년에 걸쳐 국가의 중앙집권화와 자신들의 관습을 포섭하려는 흐름에 맞서 싸우던 #b 나바라 왕국#!의 #b 바스크 지방#!도 그중 하나였습니다.\n[glossary_tomas_de_zumalacarregui]의 지도력 아래에서 이 반란군은 만만치 않은 전력을 갖추었으며, 마에스트라스고와 카탈루냐의 동맹까지 규합한다면 수도를 위협할 수도 있는 세력으로 떠올랐습니다."
 je_the_first_carlist_war_status: "전쟁이 [concept_guerilla_war] 국면임"
 je_the_first_carlist_war_status_royal_expedition: "#b 왕실 원정#!이 시작되었습니다!"
 je_the_first_carlist_war_complete: "카를로스파 전쟁에서 승리함"
# (생략)
 # Progress Bars
 je_the_first_carlist_war_score_bar: "게릴라 국면"
 je_the_first_carlist_war_score_bar_desc: "크리스티나파 점수: [GetGlobalVariable('spa_carlist_war_score').GetValue|v0]"
 je_the_first_carlist_war_score_bar_second_desc: "카를로스파 점수: [GetGlobalVariable('spc_carlist_war_score').GetValue|v0]"
 # Scripted Buttons
 je_the_first_carlist_war_royal_expedition: "왕실 원정 시작"
 je_the_first_carlist_war_royal_expedition_desc: "우리 병력이 흐트러진 상황은 절대 바람직하지 않다. 날마다 크리스티나파의 세력이 더 강해진다. 왕은 서로 다른 병력을 통합해야만 하며, 언제 적을 공격하고 수도를 되찾을지 숙고해야 한다."
 je_the_first_carlist_flush_them_out: "쓸어버려라"
 je_the_first_carlist_flush_them_out_desc: "반란군의 대세가 끊어졌으니, 이제 공세를 퍼부어야 할 때가 왔다."
# (생략)
 CARLIST_WAR_ROYAL_EXPEDITION_MINIMUM_SCORE: "#b 점수#!가 최소 [SCOPE.ScriptValue('carlist_war_royal_expedition_min_score')|v0]점임"
```

```yml
# 출처: game/localization/korean/JE_lobby_text_l_korean.yml
l_korean:
# (생략)
 je_the_first_carlist_war_lobby: "페르난도 7세의 사망은 스페인에서 또다시 전쟁이 추악한 모습을 드러내게 만들었다. 1830년 국사조칙의 정당성을 문제 삼으며, 고인의 동생 카를로스는 어린 이사벨 여왕의 자유주의 정부에 맞서 보수 세력을 결집했다. 스페인의 운명은 이제 기로에 놓여 있다."
```

```yml
# 출처: game/localization/korean/journal_entries_l_korean.yml
l_korean:
# (생략)
 je_standard_completion_header: "#title 완료 조건:\n#!"
# (생략)
 je_standard_on_completion_header: "#title 완료 시:#!\n$EFFECT$"
# (생략)
 je_standard_completion_conclusion_desc: "$concept_journal_entry$ 종결 성공"
# (생략)
 je_group_global_international_situations: "국제 정세"
```

`je_the_first_carlist_war_reason` 첫 문단은 변화 요인의 효과까지 설명한다. 모드에서는 그 효과를 빼고, 다른 곳에서 알 수 없는 필수 작동 방식만 별도 문단에 쓴다. “쓸어버려라”처럼 명령형인 원문도 모드 버튼에 옮길 때는 “반란군 소탕”처럼 명사형으로 바꾼다. 이 두 번째 표현은 모드용 작례다.

## 같은 순서의 빈 틀

각 틀은 위 세 발췌를 한 번씩 이어 놓은 작업용 목록이다. `# 견본`을 빼고 언어 머리줄로 시작한다. 기존 파일에 붙일 때는 머리줄도 뺀다. 키 앞은 한국어 원문과 같은 공백 한 칸이다.

- `my_`는 임시 이름이다. 실제 키는 저널 ID와 각 필드가 지정한 이름에 맞춘다. 새 모드 고유 이름에는 `eafp_`를 쓴다. 공용 결말과 그룹을 그대로 쓰면 마지막 네 줄은 세 파일 모두에서 빼고 기존 번역을 참조한다.
- 빈 따옴표는 작업할 자리다. 문안과 함께 해당 저널이 쓰는 치환식과 서식도 넣는다. 이 전쟁을 번역한다면 두 점수의 `|v0`과 버튼 조건의 `[SCOPE.ScriptValue('carlist_war_royal_expedition_min_score')|v0]`을 보존한다. 별도 효과 머리말을 만드는 경우 `\n$EFFECT$`까지 넣는다.
- `je_the_first_carlist_war`는 `outcome`의 `trigger`에 `is_goal_complete`가 없어 `_goal`을 두지 않는다. 대상 저널이 이 조건을 쓰면 세 언어에 `<ID>_goal`을 보탠다. 이 사례에 없는 `_concluded`와 `_progress`는 [본문의 키 표](../SKILL.md)대로 제목과 진행 문구의 표시 방식을 확인한 뒤 필요한 줄만 보탠다.

### 한국어

바닐라 `game/localization/korean/ip4_carlist_war_l_korean.yml`과 같은 머리줄을 쓴다. 모드의 파일 위치 예는 `mod/localization/korean/eafp_concessions_in_china_l_korean.yml`이다.

```yml
# 견본
l_korean:
 my_war: ""
 my_war_reason: ""
 my_war_status: ""
 my_war_status_royal_expedition: ""
 my_war_complete: ""

 my_war_score_bar: ""
 my_war_score_bar_desc: ""
 my_war_score_bar_second_desc: ""

 my_war_royal_expedition: ""
 my_war_royal_expedition_desc: ""
 my_flush_them_out: ""
 my_flush_them_out_desc: ""
 my_war_royal_expedition_minimum_score: ""

 my_war_lobby: ""

 my_standard_completion_header: ""
 my_standard_on_completion_header: ""
 my_standard_completion_conclusion_desc: ""
 my_group_global_international_situations: ""
```

### 영어

바닐라 `game/localization/english/ip4_carlist_war_l_english.yml`과 같은 머리줄을 쓴다. 모드의 파일 위치 예는 `mod/localization/english/eafp_concessions_in_china_l_english.yml`이다.

```yml
# 견본
l_english:
 my_war: ""
 my_war_reason: ""
 my_war_status: ""
 my_war_status_royal_expedition: ""
 my_war_complete: ""

 my_war_score_bar: ""
 my_war_score_bar_desc: ""
 my_war_score_bar_second_desc: ""

 my_war_royal_expedition: ""
 my_war_royal_expedition_desc: ""
 my_flush_them_out: ""
 my_flush_them_out_desc: ""
 my_war_royal_expedition_minimum_score: ""

 my_war_lobby: ""

 my_standard_completion_header: ""
 my_standard_on_completion_header: ""
 my_standard_completion_conclusion_desc: ""
 my_group_global_international_situations: ""
```

### 중국어 간체

바닐라 `game/localization/simp_chinese/ip4_carlist_war_l_simp_chinese.yml`과 같은 머리줄을 쓴다. 모드의 파일 위치 예는 `mod/localization/simp_chinese/eafp_concessions_in_china_l_simp_chinese.yml`이다.

```yml
# 견본
l_simp_chinese:
 my_war: ""
 my_war_reason: ""
 my_war_status: ""
 my_war_status_royal_expedition: ""
 my_war_complete: ""

 my_war_score_bar: ""
 my_war_score_bar_desc: ""
 my_war_score_bar_second_desc: ""

 my_war_royal_expedition: ""
 my_war_royal_expedition_desc: ""
 my_flush_them_out: ""
 my_flush_them_out_desc: ""
 my_war_royal_expedition_minimum_score: ""

 my_war_lobby: ""

 my_standard_completion_header: ""
 my_standard_on_completion_header: ""
 my_standard_completion_conclusion_desc: ""
 my_group_global_international_situations: ""
```
