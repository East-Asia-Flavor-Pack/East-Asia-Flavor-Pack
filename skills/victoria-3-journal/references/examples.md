# 저널과 연결된 정의 대조하기

`game/`은 바닐라 설치본의 `game` 폴더, `mod/`는 저장소 뿌리다. 발췌에 표시한 `# (생략)`은 연결을 설명하는 데 필요 없는 구간이다. 수정할 때는 그 파일의 원문 전체를 연다.

모드의 연결을 볼 때는 `mod/common/history/countries/`의 `kor - korea.txt`가 여는 `je_korean_kings_health`를 찾는다. `mod/common/journal_entries/eafp_korean_journal.txt`는 `mod/common/scripted_buttons/eafp_korea_buttons.txt`의 `eafp_scripted_button_health_walk`와 `mod/common/scripted_progress_bars/eafp_kor_progress_bars.txt`의 `eafp_progress_bar_kings_health`를 연결한다.

## 버튼으로 완료 조건 바꾸기

`game/common/history/global/00_global.txt`의 `GLOBAL`은 대상 국가마다 `ip4_content`를 확인하고 `modifier_not_recognized_by_spain`을 붙인 뒤 `je_spanish_american_independence`를 연다. 버튼이 이 보정치를 지우면 저널의 완료 조건이 성립한다. 저널과 버튼에서 같은 키를 찾는다.

```txt
# 출처: game/common/journal_entries/06_spanish_new_world.txt
je_spanish_american_independence = {
	icon = "gfx/interface/icons/event_icons/event_scales.dds"

	group = je_group_historical_content
	dlc = dlc016

	activation_description = {
		always = yes
	}

	scripted_button = button_proclaim_independence

	immediate = {
		c:SPA ?= {
			save_scope_as = spain_scope
		}
	}

	outcome = {
		header = je_standard_completion_header
		effect_header = je_standard_on_completion_header
		color = "gold_positive"
		conclusion_desc = je_standard_completion_conclusion_desc
		trigger = {
			NOT = {
				has_modifier = modifier_not_recognized_by_spain
			}
			custom_tooltip = {
				text = je_spanish_american_reconquista_tt
				NOT = {
					has_modifier = modifier_not_recognized_by_spain
				}
			}
		}
		effect = {
			show_as_tooltip = {
				add_modifier = {
					name = modifier_renewed_diplomatic_efforts
					days = long_modifier_time
				}
			}
			trigger_event = {
				id = spanish_new_world_events.5
			}
			if = {
				limit = {
					c:SPA ?= {
						any_scope_state = {
							is_incorporated = yes
							is_in_geographic_region = geographic_region_europe
							any_scope_culture = {
								has_homeland = prev
								culture_can_have_mass_migration_to_country = root
							}
						}
					}
				}
				custom_tooltip = je_spanish_american_optional_tt
			}
		}
	}

	weight = 6000


	should_be_pinned_by_default_uninvolved_or_context = yes
}
```

```txt
# 출처: game/common/scripted_buttons/06_reconquista_buttons.txt
button_proclaim_independence = {
	name = "button_proclaim_independence"
	desc = "button_proclaim_independence_desc"

	visible = {
		always = yes
		NOT = {
			has_variable = button_proclaim_independence_var
		}
	}

	possible = {
		trigger_if = {
			limit = {
				exists = c:SPA
			}
			calc_true_if = {
				amount >= 2
				root.naval_power_projection > c:SPA.naval_power_projection
				root.army_power_projection > c:SPA.army_power_projection
				root.prestige > c:SPA.prestige
			}

		}
		trigger_if = {
			limit = {
				NOT = {
					exists = c:SPA
				}
			}
			always = yes
		}
	}

	effect = {
		remove_modifier = modifier_not_recognized_by_spain
		set_variable = button_proclaim_independence_var
		add_modifier = {
			name = modifier_a_show_of_strength
			days = normal_modifier_time
		}
	}

	ai_chance = {
		value = 10
	}
}
```

1. `game/common/scripted_buttons/`의 버튼은 `visible`로 노출 여부를, `possible`로 실행 가능 여부를 정한다. `effect`에 실제 처리를 넣고 `ai_chance`는 국가 기준으로 짠다. `cost`는 표시만 한다. `game/common/scripted_buttons/08_tsarpoints_buttons.txt`의 `je_tsarpoints_button_1`처럼 지불 가능 여부와 차감을 나눠 쓴다.
2. `autocomplete = yes`면 갱신 때 보이고 실행 가능한 국가마다 자동 실행한다. `selected`는 완료 표시다. 같은 파일의 `je_tp_great_reform_serfdom_button`처럼 실행 후 `possible`도 거짓으로 바꿔야 반복을 막는다. `cooldown`만 두면 끝났을 때 다시 실행될 수 있다.

## 버튼과 월간 증감이 같은 막대를 바꾸는 경우

`je_caudillo`는 군부가 정부에 없고 막대가 0 이하면 완료된다. 군부가 정부에 있고 1200 이상이면 실패한다. 버튼은 저널 스코프에서 막대에 100을 더한다. 월간 변동은 막대 정의에 따로 들어 있다.

```txt
# 출처: game/common/journal_entries/02_caudillo.txt
je_caudillo = {
	icon = "gfx/interface/icons/ig_icons/armed_forces.dds"

	group = je_group_internal_affairs

	activation_description = {
		always = yes
	}

	# see also: exiling an armed forces character depletes the progress bar

	scripted_button = caudillo_decree_button

	scripted_progress_bar = je_caudillo_progress_bar
# (생략)
	outcome = {
		header = je_standard_completion_header
		effect_header = je_standard_on_completion_header
		color = "gold_positive"
		conclusion_desc = je_standard_completion_conclusion_desc
		trigger = {
			ig:ig_armed_forces ?= {
				is_in_government = no
			}
			custom_tooltip = {
				text = caudillo_complete
				"scope:journal_entry.scripted_bar_progress(je_caudillo_progress_bar)" <= 0
			}
		}
		effect = {
			trigger_event = { id = caudillo.2 popup = yes }
# (생략)
		}
	}

	outcome = {
		header = je_standard_failure_header
		effect_header = je_standard_on_failure_header
		color = "blue_negative"
		conclusion_desc = je_standard_failure_conclusion_desc
		trigger = {
			ig:ig_armed_forces ?= {
				is_in_government = yes
			}
			custom_tooltip = {
				text = je_caudillo_goal_tt
				"scope:journal_entry.scripted_bar_progress(je_caudillo_progress_bar)" >= 1200
			}
		}
		effect = {
			trigger_event = { id = caudillo.3 popup = yes }
# (생략)
		}
	}
# (생략)
	should_be_pinned_by_default_uninvolved_or_context = yes
}
```

```txt
# 출처: game/common/scripted_buttons/caudillo_buttons.txt
caudillo_decree_button = {
	name = "caudillo_decree_button"
	desc = "caudillo_decree_button_desc"

	visible = { always = yes }

	possible = {
		ig:ig_armed_forces ?= {
			is_in_government = yes
			is_powerful = yes
		}
		NOT = { has_modifier = caudillo_rule_by_decree_modifier }
	}

	effect = {
		custom_tooltip = {
			text = gain_caudillo_points
			je:je_caudillo ?= {
				add_progress = { value = 100 name = je_caudillo_progress_bar }
			}
		}
		add_modifier = {
			name = caudillo_rule_by_decree_modifier
			days = normal_modifier_time
		}
	}
}
```

```txt
# 출처: game/common/scripted_progress_bars/00_victoria_progress_bars.txt
 je_caudillo_progress_bar = {
	name = "je_caudillo_progress_bar"
	desc = "je_caudillo_progress_bar_desc"

	default_bad = yes
	is_inverted = yes

	default = yes

	monthly_progress = {
		progress_condition = {
			limit = {
				ig:ig_armed_forces ?= {
					is_powerful = yes
				}
			}
			add = {
				desc = "je_caudillo_progress_from_armed_forces_powerful"
				value = 1
			}
		}
# (생략)
	}

	start_value = 600
	min_value = 0
	max_value = 1200

 }
```

원문은 `default_bad`와 `default`를 함께 켰다. `game/common/scripted_progress_bars/scripted_progress_bars.md`는 기본 모양 중 하나를 고르도록 안내한다. 두 설정이 충돌할 때의 우선순위는 확인하지 못했다. 필요하면 두 설정을 각각 하나만 남긴 화면과 비교한다. 새 막대에서는 원하는 모양 하나를 고른다. `is_inverted = yes`는 수치가 줄어드는 쪽을 긍정적으로 본다.

1. 막대 정의는 `game/common/scripted_progress_bars/`와 같은 상대 경로에 둔다. 저널 문서의 경로 설명에는 `common`이 빠져 있다. `start_value`와 `min_value`·`max_value`를 맞춘다. `weekly_progress`·`monthly_progress`·`yearly_progress`는 같은 주기의 저널 펄스보다 **먼저** 계산한다. 월간 펄스에서 바꾼 값은 이미 끝난 그 달의 `monthly_progress` 계산에 반영되지 않는다.
2. 미충족 원인까지 표시하려면 `progress_condition` 안에 `limit`을 두고 증감 항목에 `desc`와 `value`를 쓴다. 일반 `if`나 이름 있는 스크립트 값 내부의 조건은 목록에 안 나온다. `progress_condition` 안에 `format`을 쓰면 미충족 표시를 덮는다.
3. `mod/documentation/effects.log`의 `add_progress`는 증감, `set_bar_progress`는 대입이다. 둘 다 저널 스코프에서 `name`과 `value`를 준다. 끝값 도달이 결말이라면 `outcome`의 `trigger`에서 `scripted_bar_progress`와 다른 요건을 함께 검사한다. 막대 표시만으로 이 조건을 대신하지 않는다.
4. 기본 목표 막대는 별개다. 활성 시 `current_value`와 `goal_add_value`를 합쳐 목표를 정하고 `progressbar = yes`로 표시한다. `game/common/journal_entries/00_opium_wars.txt`의 `je_opium_obsession`은 `scope:journal_entry = { is_goal_complete = yes }`에 다른 완료 조건도 함께 둔다.

`game/common/scripted_progress_bars/00_ip4_victoria_progress_bars.txt`의 `je_ip4_coup_progress_bar`는 `weekly_progress` 안에서 `owner`로 국가에 들어간다. `min_value`·`max_value`에 계산식을 쓰면 범위를 적용하거나 표시할 때 저널 스코프에서 다시 계산한다. 현재값이 같은데 표시 비율이 달라지면 상한·하한도 대조한다.

## 국가 소멸과 태그 변경

`mod/documentation/triggers.log`의 `exists`는 참조할 객체가 있는지, `is_country_alive`는 나라가 지도에 주를 가지고 상호작용할 수 있는지 검사한다. `game/events/american_civil_war/acw_je_events.txt`의 `acw_je_events.1`은 `c:CSA` 또는 `c:FSA`를 넘긴다. `game/common/journal_entries/00_acw_entries.txt`의 `je_acw_war`는 `scope:target = { is_country_alive = no }`를 완료 조건으로 쓴다.

태그가 바뀐 뒤에도 같은 당사자를 따라가야 한다면 `mod/common/scripted_triggers/eafp_boshin_war_triggers.txt`의 `eafp_boshin_sabaku_alive`처럼 저장한 국가를 확인한다. `mod/common/journal_entries/eafp_boshin_war.txt`의 `je_boshin_war`는 양측의 생존 조합을 검사하고 막부 승리 때 저장한 나라에 `change_tag = JAP`를 실행한다.
