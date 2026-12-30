# 이벤트 한국어 원문 두 벌과 세 언어의 빈 틀

`game/`은 바닐라 1.15.3의 `game` 폴더, `mod/`는 동아시아 플레이버 팩 저장소 뿌리다.

[이벤트 문안 작업 순서](../SKILL.md)에 따라 스크립트에서 키를 먼저 옮긴다. 아래 발췌는 언어 헤더와 해당 이벤트의 제목부터 마지막 선택지 문구까지를 담았다. `# (생략)`은 헤더와 첫 키 사이의 다른 문구를 건너뛴 자리다.

## 통상법을 고르는 세 선택지

`game/events/japan_events/ep2_sakoku_events.txt`의 `ep2_sakoku.2`를 연다. `title`, `desc`, `flavor` 다음에 어떤 선택이 남는지 읽고, 각 `option`의 `name`과 `activate_law`를 아래 문구와 맞춘다.

```yml
# 출처: game/localization/korean/ep2_sakoku_l_korean.yml
l_korean:
# (생략)
 ep2_sakoku.2.t: "자물쇠 따기"
 ep2_sakoku.2.d: "안팎으로 소란이 치솟는 상황에서, [GetLawType('law_bakufu').GetName]는 [GetLawType('law_sakoku').GetName]의 즉각적인 종료를 밀어붙이기로 했다."
 ep2_sakoku.2.f: "상인들이 몰려들어 세관을 가득 채웠다. 곤란해하는 관료가 홀로 이들을 맞이하고 있었다. \"네, 당연히 국가는 더 이상 쇄국을 유지하지 않겠다는 소립니다.\"\n\n관리자를 향해 군중의 수많은 질문이 포효하듯 밀려들었다. \"그러면 뭐가 되냐고요? 저... 저도 잘 모르겠습니다. 아마 이제... 아니, 잠깐만요. 그러니까 이건... 이번 결정은 저나 여러분이 내릴 수 있는 게 아닙니다, 이렇게 그냥 막 하시면...\"\n\n대답할 때마다 더 많은 질문이 생겨났다. 관료는 생각했다. #italic 나라가 그냥 외톨이였을 때는 일이 훨씬 더 쉬웠는데 말이지.#!"
 ep2_sakoku.2.a: "[ROOT.GetCountry.GetNameNoFormatting]의 미래는 [GetLawType('law_mercantilism').GetName]에 있다."
 ep2_sakoku.2.b: "[GetLawType('law_free_trade').GetName]이 [ROOT.GetCountry.GetNameNoFormatting](을)를 자유롭게 하리라."
 ep2_sakoku.2.c: "[GetLawType('law_protectionism').GetName]가 있다면 외국의 이해를 살피며 신중하게 거래할 수 있다."
```

| 키 | 해당 선택지의 조건 | 채택하는 법 |
|---|---|---|
| `ep2_sakoku.2.a` | 별도 `trigger` 없이 `default_option = yes` | `law_mercantilism` |
| `ep2_sakoku.2.b` | `exists = scope:free_trade_ig` | `law_free_trade` |
| `ep2_sakoku.2.c` | `exists = scope:protectionism_ig` | `law_protectionism` |

`.b`의 ‘자유롭게 하리라’에는 국명이 들어가고 `.c`의 ‘신중하게 거래할 수 있다’에는 국명이 없다. 세 선택지의 문장 구조를 억지로 맞추면 원문에 없던 대괄호 식까지 옮기기 쉽다. `.f`에서는 `\"`가 관료의 발언을 구분하고 `#italic`과 `#!`가 그의 속생각을 감싼다.

## 진영에 따라 이름이 다른 한 선택지

`game/events/iberia_events/carlist_war_events.txt`의 `carlist_war.1`을 연다. 아래 두 `name`은 같은 `option`에 들어 있다. `c:SPA` 쪽에서는 `.a`를, `c:SPC` 쪽에서는 `.a.spc`를 읽는다.

```txt
# 출처: game/events/iberia_events/carlist_war_events.txt
	option = {
		name = {
			trigger = { c:SPA ?= this }
			text = carlist_war.1.a
		}
		name = {
			trigger = { c:SPC ?= this }
			text = carlist_war.1.a.spc
		}
# (생략)
	}
```

```yml
# 출처: game/localization/korean/ip4_carlist_war_l_korean.yml
l_korean:
# (생략)
 carlist_war.1.t: "왕실 원정"
 carlist_war.1.d: "[SCOPE.sCharacter('spc_carlos').GetFullName](이)가 병력을 모아 수도를 향해 강하게 밀고 나가려 하고 있다. 크리스티나파는 이 공격을 예상해 대비했다. $SPA$의 미래가 바로 지금, 여기 [SCOPE.sState('capital_scope').GetStateRegion.GetCityHubName]의 문 앞에서 결정될 것이다."
 carlist_war.1.f: "병사들의 행렬은 하비에르의 눈이 닿는 곳까지 멀리 펼쳐져 있었으며, 무너진 바위와 듬성듬성 자란 덤불들 사이로 뱀처럼 이어졌다. 만 명의 병사들이 걸어가며 차올린 숨 막히는 먼지구름에 제복은 모두 회색으로 물들었고, 원래의 파란색과 흰색마저 더는 볼 수 없게 가려져 버렸다. 행렬 뒤쪽에서는 식욕은 엄청나고, 끝도 없이 불평해 대는 성직자와 #italic 오할라테로스#!가 말을 타고 있었다. 그들 앞으로는 자유주의자들이 있었으며, 이들이 가져온 모든 강철과 화약이 가득 준비되어 있었다.\n\n아침에 탄띠를 확인했더니 카트리지가 다섯 개 남아 있었다. 이제 저 자유주의자들이 카트리지를 딱 네 개만 가지고 있기를 바랄 수밖에 없었다."
 carlist_war.1.a: "왕실과 나라를 위해!"
 carlist_war.1.a.spc: "디오스, 파트리아, 레이!"
```

두 외침은 각 진영의 태도를 드러낸다. 선택지의 `show_as_tooltip`에 있는 `the_last_stand`와 `galvanized_forces`를 각각 다른 행동으로 해석해 공격과 후퇴를 고르는 문구를 만들면 실제 선택과 어긋난다.

## 빈 틀

각 언어에서 첫 묶음은 위의 통상법 사례를, 둘째 묶음은 진영별 외침 사례를 비웠다. 필요한 묶음만 고른다. `my_policy.1`과 `my_expedition.1`은 임시 이름이다. `.a.spc`까지 포함해 각 키 전체를 실제 스크립트의 우변으로 바꾼다. 조건에 쓰이지 않는 예시 키는 남기지 않는다.

`# 견본`은 문서용 표지다. 새 파일은 언어 헤더부터 시작한다. 기존 파일에서는 해당 헤더 아래에 키만 추가한다. 빈 따옴표 안을 모두 채운 뒤 [세 언어 대조](../SKILL.md#6-끝내기-전에-대조한다)를 진행한다.

### 한국어

```yml
# 견본
l_korean:
 my_policy.1.t: ""
 my_policy.1.d: ""
 my_policy.1.f: ""
 my_policy.1.a: ""
 my_policy.1.b: ""
 my_policy.1.c: ""

 my_expedition.1.t: ""
 my_expedition.1.d: ""
 my_expedition.1.f: ""
 my_expedition.1.a: ""
 my_expedition.1.a.spc: ""
```

### 영어

```yml
# 견본
l_english:
 my_policy.1.t: ""
 my_policy.1.d: ""
 my_policy.1.f: ""
 my_policy.1.a: ""
 my_policy.1.b: ""
 my_policy.1.c: ""

 my_expedition.1.t: ""
 my_expedition.1.d: ""
 my_expedition.1.f: ""
 my_expedition.1.a: ""
 my_expedition.1.a.spc: ""
```

### 중국어 간체

```yml
# 견본
l_simp_chinese:
 my_policy.1.t: ""
 my_policy.1.d: ""
 my_policy.1.f: ""
 my_policy.1.a: ""
 my_policy.1.b: ""
 my_policy.1.c: ""

 my_expedition.1.t: ""
 my_expedition.1.d: ""
 my_expedition.1.f: ""
 my_expedition.1.a: ""
 my_expedition.1.a.spc: ""
```
