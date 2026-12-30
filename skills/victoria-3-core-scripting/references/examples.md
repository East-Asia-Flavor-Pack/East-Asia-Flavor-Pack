# 정의와 호출부를 한 쌍으로 읽기

`game/`은 바닐라 1.15.3의 `game` 폴더, `mod/`는 저장소 뿌리다.

아래에서 같은 종류의 `.txt`를 골라 폴더, 파일명, 키와 들여쓰기를 맞춘다. 발췌와 달리 빈 틀의 주석 자리는 채워야 한다. 모드에 넣을 때는 `my_`를 `eafp_`로 바꾼다. 여러 곳에서 부를 공용 정의라면 호출하는 쪽의 스코프도 각각 확인한다.

## 국가에서 부르는 공용 효과

`game/common/scripted_effects/05_russian_civil_war_scripted_effects.txt`는 주제 뒤에 `_scripted_effects.txt`를 붙인다. `rcw_ensure_law`가 정의이고 아래의 `rcw_apply_camp_government`가 호출자다.

```txt
# 출처: game/common/scripted_effects/05_russian_civil_war_scripted_effects.txt
rcw_ensure_law = {
	if = {
		limit = {
			NOT = { has_law = law_type:$LAW$ }
		}
		activate_law = law_type:$LAW$
	}
}

rcw_apply_camp_government = {
	if = {
		limit = {
			var:rcw_camp = flag:rcw_red
		}
		rcw_ensure_law = { LAW = law_council_republic }
# (생략)
	}
# (생략)
}
```

호출부의 `LAW`가 본문의 두 `$LAW$` 자리를 채운다. 아래 틀의 주석을 채운 뒤 `my_law_effect = { PARAM = law_council_republic }`처럼 부른다. 인수가 없는 효과를 부르는 방식은 아래 `on_action`의 `effect` 안을 본다.

```txt
# 견본
my_law_effect = {
	if = {
		limit = {
			# 국가에서 law_type:$PARAM$을 검사할 조건
		}
		# 조건이 맞을 때 law_type:$PARAM$에 쓸 효과
	}
}
```

## 주에서 부르는 공용 트리거

주제별 파일은 `game/common/scripted_triggers/00_rlit_scripted_triggers.txt`처럼 번호와 주제 뒤에 `_scripted_triggers.txt`를 붙인다. `game/common/scripted_triggers/00_scripted_triggers.txt`에서 `state_has_decree_variant`는 같은 매개변수를 두 형태로 쓴다.

```txt
# 출처: game/common/scripted_triggers/00_scripted_triggers.txt
state_has_decree_variant = {
	OR = {
		has_decree = $DECREE$
		has_decree = $DECREE$_tsarpoints
	}
}
```

`game/common/decrees/00_decree.txt`의 `decree_encourage_manufacturing_industry`는 `state_trigger`에서 이 트리거를 두 번 부른다. 첫 호출은 `decree_encourage_agricultural_industry`와 `decree_encourage_agricultural_industry_tsarpoints`를 함께 검사한다. 두 키가 이 파일에 실제로 있다.

```txt
# 출처: game/common/decrees/00_decree.txt
	state_trigger = {
		NOT = { has_decree = decree_encourage_manufacturing_industry_tsarpoints }
		NOR = {
			state_has_decree_variant = { DECREE = decree_encourage_agricultural_industry }
			state_has_decree_variant = { DECREE = decree_encourage_resource_industry }
		}
	}
```

아래 형태로 쓸 때에는 호출부에 `my_state_trigger = { PARAM = decree_encourage_resource_industry }`를 둔다. 뒤에 글자를 붙이는 경우에는 그렇게 만든 키도 실제 정의를 찾아야 한다.

```txt
# 견본
my_state_trigger = {
	OR = {
		# $PARAM$을 그대로 쓰는 주 조건
		# $PARAM$으로 만든 다른 키를 쓰는 주 조건
	}
}
```

## 국가의 스크립트 값

`game/common/script_values/politics_values.txt`처럼 주제 뒤에 `_values.txt`를 붙이고 숫자를 읽는 위치에서 식의 이름을 쓴다. `mod/documentation/triggers.log`의 `electoral_confidence`가 국가를 요구하므로 이 계산도 국가에서 시작한다. `game/common/on_actions/00_code_on_actions.txt`의 `on_monthly_pulse_country`는 `electoral_confidence_notified_band`를 설정할 때 `value = electoral_confidence_band`로 이 값을 읽는다.

```txt
# 출처: game/common/script_values/politics_values.txt
electoral_confidence_band = {
	value = electoral_confidence
	multiply = 10
	floor = yes
}
```

```txt
# 견본
my_value = {
	# value = 시작값
	# multiply = 배수
	# floor = yes
}
```

`game/common/script_values/script_values.md`의 `Inlining`처럼 한 번 쓰는 계산은 수식을 받을 수 있는 곳에 직접 넣는다. 같은 문서의 `Ranges`에 따르면 범위 안에 수식 블록을 바로 넣을 수 없다. 그때는 이름을 붙인 값이나 `integer_range`, `fixed_range`를 확인한다.

## on_action의 부모와 자식

콘텐츠별 파일은 `game/common/on_actions/ip5_on_actions.txt`처럼 콘텐츠 이름 뒤에 `_on_actions.txt`를 붙이고, 주기별 파일은 `game/common/on_actions/00_on_actions_yearly.txt`처럼 주기를 뒤에 쓴다.

`game/common/on_actions/00_code_on_actions.txt`의 부모 목록에서 첫 자식만 발췌했다. 원문 주석이 가리키는 파일과 실제 정의 위치가 다르므로 키로 찾는다.

```txt
# 출처: game/common/on_actions/00_code_on_actions.txt
on_monthly_pulse_country = {
# (생략)
	on_actions = { # delay ensures events won't fire simultaneously
		# Country-specific pulses (defined in 00_on_actions_monthly.txt)
		on_monthly_pulse_country_turkey
# (생략)
	}
}
```

```txt
# 출처: game/common/on_actions/ip5_on_actions.txt
# Root = Country (inherited from on_monthly_pulse_country)

# Turkey
on_monthly_pulse_country_turkey = {
	trigger = {
		c:TUR ?= this
	}
	effect = {
		on_monthly_pulse_country_ottoman_monarchs_effect = yes
	}
}
```

`game/common/on_actions/_on_actions.md`의 `MODDING INFO`를 따라 별도 파일에서 기존 부모에 자식만 등록한다. `trigger`가 거짓이면 그 자식의 효과를 실행하지 않는다. 부모의 다른 항목을 복사하면 호출이 중복될 수 있다.

```txt
# 견본
on_monthly_pulse_country = {
	on_actions = {
		my_monthly_pulse_country
	}
}

my_monthly_pulse_country = {
	trigger = {
		# 실행할 국가의 조건
	}
	effect = {
		# 해당 국가에서 실행할 효과
	}
}
```

## 정적 보정치

`game/common/static_modifiers/02_event_modifiers.txt`처럼 번호와 주제 뒤에 `_modifiers.txt`를 붙인다. 아래는 이 파일의 정의와 `game/common/scripted_effects/00_spanish_flu_effects.txt`의 `add_plague_modifier_effect` 중 2단계 적용부다.

```txt
# 출처: game/common/static_modifiers/02_event_modifiers.txt
plague_modifier = {
	icon = gfx/interface/icons/timed_modifier_icons/modifier_fire_negative.dds
	state_mortality_mult = 0.5 # revise this
}
```

```txt
# 출처: game/common/scripted_effects/00_spanish_flu_effects.txt
	else_if = {
		limit = {
			var:plague_level = 2
		}
		add_modifier = {
			name = plague_modifier
			months = 6
			multiplier = 2
		}
	}
```

모드에서 빈 틀을 채울 때는 정적 보정치 파일에 정의를 두고 호출하는 효과 쪽에서 같은 이름을 쓴다. 새 보정치의 이름이 화면에 나오려면 정의와 같은 이름의 현지화 키가 필요하다. `game/localization/korean/content_1_l_korean.yml`의 `plague_modifier`가 그 예다.

```txt
# 견본
my_state_modifier = {
	# icon = 아이콘 경로
	# state_mortality_mult = 수치
}
```

```txt
# 견본
add_modifier = {
	name = my_state_modifier
	# months = 기간
	# multiplier = 배수
}
```

- 같은 효과의 1단계는 `months = 6`만 두고 배수를 생략한다. `game/events/balkans_events/hungry_forties.txt`의 `hungry_forties.1.b`는 `modifier_european_potato_famine_relief_costs`에 `multiplier`를 먼저 쓰고 `days = 1095`를 둔다. 필드 순서는 따라 쓸 원본에 맞춘다.
- `game/common/scripted_effects/00_scripted_effects.txt`의 `revoke_favorite_effect`는 `revoked_favorite`에 `years = 10`을 쓴다. `game/common/journal_entries/00_turtle_island.txt`의 `je_unite_the_nations`는 `turtle_island_state_of_nations`에 `months = -1 # FOREVER`라고 명시한다.
- `game/common/scripted_effects/00_rlit_scripted_effects.txt`의 `rlit_take_prestige_tier_effect`는 `add_modifier` 안에 `name = $TIER$`만 쓴다. `mod/documentation/effects.log`의 `add_modifier` 항목은 기간과 배수를 생략했을 때의 기본값을 설명하지 않는다. 기본값과 같은 이름을 재적용한 결과는 확인하지 못했다. 실제 유지 기간과 강도가 중요하면 명시하고, 최초 적용과 재적용 뒤에 각각 만료일과 수치를 확인한다.
