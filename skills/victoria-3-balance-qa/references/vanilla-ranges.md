# 바닐라 수치 다시 세기

`game/`은 Victoria 3 1.15.3의 `game` 폴더, `mod/`는 저장소 뿌리다.

같은 키의 크기를 가늠할 때는 첫 표를 쓴다. 실제 보상을 정할 때는 [부여 경로별 비교](#부여-경로별-비교)처럼 대상과 기간을 맞춘다. 이 표의 최솟값과 최댓값은 관측값이다. 허용 한계는 변경 목적에 따라 따로 정한다.

## 정적 보정치의 범위

`game/common/static_modifiers/` 바로 아래 `.txt` 77개 중 74개를 셌다. `00_code_static_modifiers.txt`는 `base_values` 같은 기본 수치를 따로 보려고 뺐다. `00_test_modifiers.txt`와 `99_global_je_test.txt`도 뺐다. 이 범위에는 발동 여부를 가리지 않고 정의된 값이 들어간다. 모드 열은 `709169ca` 시점의 `mod/common/static_modifiers/` 22개 파일에서 같은 방식으로 센 줄 수다.

한 줄에 키 하나와 십진수 하나가 있는 대입문을 1건으로 센다. 앞뒤 공백과 뒤쪽 주석은 허용한다. 주석 처리한 줄, 식, 변수, 한 줄에 여러 필드가 있는 경우는 뺀다. 같은 값이 다른 곳에 또 있으면 각각 센다. 수치는 표시 전 원값이다. 파일 수는 해당 키가 나온 바닐라 파일을 부호와 관계없이 한 번씩 센 값이다. 각 칸은 **건수 · 최소 / 중앙 / 최대** 순서다. 대시는 0건이다. 위 74개 파일에서 아래 키에 0을 직접 대입한 줄은 없었다.

| 키 | 모드 건수 | 바닐라 파일 수 | 음수 | 양수 |
|---|---:|---:|---|---|
| `interest_group_approval_add` | 70 | 51 | 516 · -15 / -2 / -1 | 378 · 1 / 2 / 20 |
| `country_authority_cost_add` | 58 | 11 | — | 16 · 1 / 62.5 / 200 |
| `country_legitimacy_base_add` | 46 | 40 | 85 · -50 / -10 / -1 | 126 · 3 / 5 / 75 |
| `state_radicals_from_political_movements_mult` | 42 | 27 | 30 · -0.5 / -0.125 / -0.05 | 57 · 0.025 / 0.1 / 2 |
| `country_expenses_add` | 37 | 42 | — | 142 · 0.1 / 1 / 57700 |
| `interest_group_ig_landowners_approval_add` | 31 | 11 | 9 · -5 / -2 / -1 | 12 · 2 / 3 / 5 |
| `country_prestige_mult` | 26 | 37 | 52 · -0.5 / -0.125 / -0.02 | 125 · 0.01 / 0.1 / 0.3 |
| `country_bureaucracy_mult` | 26 | 29 | 64 · -0.25 / -0.1 / -0.02 | 32 · 0.05 / 0.1 / 0.25 |
| `interest_group_pol_str_mult` | 21 | 35 | 130 · -0.9 / -0.1 / -0.05 | 197 · 0.05 / 0.15 / 0.75 |
| `state_tax_capacity_mult` | 21 | 7 | 3 · -0.5 / -0.25 / -0.05 | 4 · 0.05 / 0.125 / 0.2 |
| `country_authority_add` | 21 | 12 | 5 · -50 / -25 / -0.1 | 62 · 2 / 50 / 250 |
| `building_throughput_add` | 19 | 11 | 12 · -0.85 / -0.2 / -0.03 | 6 · 0.05 / 0.175 / 0.5 |
| `country_authority_mult` | 15 | 38 | 95 · -0.5 / -0.1 / -0.05 | 69 · 0.05 / 0.1 / 0.5 |
| `state_pop_qualifications_mult` | 12 | 6 | — | 8 · 0.02 / 0.1 / 0.2 |
| `country_prestige_add` | 9 | 21 | 31 · -100 / -15 / -10 | 102 · 2 / 20 / 100 |
| `interest_group_ig_landowners_pol_str_mult` | 7 | 11 | 9 · -0.75 / -0.2 / -0.1 | 17 · 0.03 / 0.15 / 0.5 |
| `country_qualification_growth_full_acceptance_mult` | 4 | 0 | — | — |

저장소 뿌리에서 PowerShell로 실행한다. `$key`를 바꿔 다른 행을 조사한다. 중앙값은 수치순으로 정렬한 가운데 값이며, 짝수 건이면 가운데 두 값의 평균이다. `$rows`에는 파일명과 해당 줄도 남는다.

```powershell
$game = 'D:\SteamLibrary\steamapps\common\Victoria 3\game'
$static = @(Get-ChildItem "$game\common\static_modifiers" -File -Filter '*.txt' |
    Where-Object Name -NotIn '00_code_static_modifiers.txt','00_test_modifiers.txt','99_global_je_test.txt')
$static.Count

function Measure-BalanceRange([decimal[]]$Values) {
    $v = @($Values | Sort-Object)
    $n = $v.Count
    if (!$n) { return 'n=0' }
    $i = [int][math]::Floor($n / 2)
    $median = ($v[$i] + $v[$n - 1 - $i]) / 2
    "n=$n  $($v[0]) / $median / $($v[-1])"
}

function Get-BalanceSample($Files, [string]$Key) {
    $pattern = '^\s*' + [regex]::Escape($Key) + '\s*=\s*([+-]?\d+(?:\.\d+)?)\s*(?:#.*)?$'
    $Files | Select-String -Encoding UTF8 -CaseSensitive -Pattern $pattern | ForEach-Object {
        [pscustomobject]@{
            File = $_.Filename
            Line = $_.LineNumber
            Value = [decimal]::Parse($_.Matches[0].Groups[1].Value, [cultureinfo]::InvariantCulture)
        }
    }
}

$key = 'interest_group_pol_str_mult'
$rows = @(Get-BalanceSample $static $key)
@($rows.File | Sort-Object -Unique).Count
$negative = @($rows | Where-Object Value -LT 0)
$negative | Group-Object File | Sort-Object Name | Format-Table Count, Name
Measure-BalanceRange $negative.Value
Measure-BalanceRange @($rows | Where-Object Value -GT 0 | Select-Object -ExpandProperty Value)
@($rows | Where-Object Value -EQ 0).Count
```

첫 예에서 대상 파일은 74개다. 양쪽 부호를 합쳐 35개 파일에서 키가 나온다. 그중 28개 파일에서 음수 130건이 나오며 중앙값은 -0.1이다. 모드 열을 확인할 때는 `$static` 대신 다음 묶음을 쓴다. 체크아웃이 달라지면 건수도 달라질 수 있다.

```powershell
$modFiles = Get-ChildItem -LiteralPath 'common/static_modifiers' -File -Filter '*.txt'
@(Get-BalanceSample $modFiles $key).Count
```

## 법률과 생산 방식

`game/common/laws/00_citizenship.txt`에서 수용 단계별 월간 자격 진전을 센다. `game/common/production_methods/07_government.txt`에서는 대학의 주 자격 보정치를 센다. 서로 다른 키와 적용 단위이므로 두 결과를 합치지 않는다.

| 파일과 키 | 건수 | 최소 / 중앙 / 최대 |
|---|---:|---|
| 시민권 `country_qualification_growth_violent_hostility_mult` | 6 | -0.5 / -0.5 / -0.5 |
| 시민권 `country_qualification_growth_cultural_erasure_mult` | 6 | -0.3 / -0.3 / -0.3 |
| 시민권 `country_qualification_growth_open_prejudice_mult` | 6 | -0.1 / -0.1 / -0.1 |
| 시민권 `country_qualification_growth_second_rate_citizen_mult` | 0 | — |
| 시민권 `country_qualification_growth_full_acceptance_mult` | 0 | — |
| 시민권 `country_political_strength_full_acceptance_mult` | 4 | 0.1 / 0.15 / 0.25 |
| 대학 `state_pop_qualifications_mult` | 3 | 0.1 / 0.15 / 0.2 |

```powershell
$law = Get-Item "$game\common\laws\00_citizenship.txt"
$rows = @(Get-BalanceSample $law 'country_qualification_growth_violent_hostility_mult')
Measure-BalanceRange $rows.Value
$pm = Get-Item "$game\common\production_methods\07_government.txt"
$rows = @(Get-BalanceSample $pm 'state_pop_qualifications_mult')
Measure-BalanceRange $rows.Value
```

`game/common/production_method_groups/07_government.txt`의 `pmg_base_building_university`에서 `pm_scholastic_education`, `pm_philosophy_department`, `pm_analytical_philosophy_department`를 확인한다. 이 셋은 같은 생산 방식 그룹의 선택지다. 세 수치를 합산하면 대학 한 곳의 효과를 과대평가한다.

### 번영과 권세

- `game/common/defines/00_defines.txt`에서 기업 번영 보너스의 `COMPANY_PROSPERITY_BONUS_ACTIVATION_THRESHOLD`는 100, `COMPANY_PROSPERITY_BONUS_DEACTIVATION_THRESHOLD`는 75다. `game/localization/korean/concepts_l_korean.yml`의 `concept_prosperity_desc`는 100에 도달하면 활성화되고 75 미만으로 내려가면 해제된다고 설명한다. 번영이 80인 관측 한 건으로는 적용 여부를 판정할 수 없다.
- `mod/documentation/triggers.log`의 `is_powerful` 설명과 `game/common/defines/00_defines.txt`의 `POWERFUL_IG_THRESHOLD` 주석은 `influential`이라고 적었다. `game/localization/korean/triggers_l_korean.yml`의 `TRIGGER_IS_POWERFUL`은 `concept_powerful`을 가리킨다. `game/localization/korean/concepts_l_korean.yml`에서 `concept_powerful`은 권세, `concept_influential`은 유력이다. 판정에는 화면의 권세를 쓴다.

### 만결과 사대부제의 비교 단위

커밋 `24f4d83d`에서 만결과 사대부제가 함께 바뀌었다. `mod/common/static_modifiers/eafp_chi_modifiers.txt`의 `chi_manchu_vacancies_1_modifier`부터 `chi_manchu_vacancies_4_modifier`까지 네 단계에서 수용 단계별 자격 진전 항목 16개가 빠졌다. 그중 하나는 원래 0이었다. `country_qualification_growth_full_acceptance_mult`는 2, 3, 4, 5로 남았다. `game/common/modifier_type_definitions/06_country_modifier_types.txt`에서 `percent = yes`이므로 표시값은 각각 +200%, +300%, +400%, +500%다. 시민권법과 고용 제한을 고정하고 수용 단계별 자격 진전을 비교한다.

`mod/common/ideologies/eafp_ig_ideologies_flavored.txt`의 `REPLACE:ideology_scholar_paternalistic`은 경제 체제 8개와 무역 정책 4개의 선호를 추가했다. 여기서는 법률별 찬반과 실제 제정 빈도를 나눠 본다.

## 부여 경로별 비교

아래 두 키 중 하나가 든 정의를 먼저 찾고, `game/events/`와 `game/common/journal_entries/`에서 그 이름을 직접 쓰는 `add_modifier`를 모두 대조했다. 공용 효과 안에서 대신 부여하는 경우는 이 집계 밖이다. 한 보정치 이름과 기간의 조합을 한 건으로 센다. 같은 효과가 양쪽 분기에 있어도 한 건이다. 발동 횟수와 대상 수는 가중치로 쓰지 않았다. 다른 효과가 함께 붙는 사례도 들어 있다.

| 표본 | 계수 건수 | 계수 최소 / 중앙 / 최대 | 일수 건수 | 일수 최소 / 중앙 / 최대 |
|---|---:|---|---:|---|
| 저널 결말의 양수 `country_prestige_mult`, 감쇠 필드 생략 | 8 | 0.05 / 0.075 / 0.25 | 6 | 1825 / 1825 / 3650 |
| 위 보상 중 기간이 명시된 것 | 6 | 0.05 / 0.05 / 0.25 | 6 | 1825 / 1825 / 3650 |
| 이벤트 선택지의 음수 `interest_group_pol_str_mult`, `is_decaying = yes`, 한 집단 대상 | 18 | -0.45 / -0.1 / -0.1 | 18 | 913 / 1825 / 3650 |
| 위 불이익 중 3,650일 | 6 | -0.45 / -0.225 / -0.1 | 6 | 3650 / 3650 / 3650 |
| 3,650일에 여러 집단 대상도 포함 | 8 | -0.45 / -0.2 / -0.05 | 8 | 3650 / 3650 / 3650 |
| 바로 위 8건에서 `mon_state_formation.7` 제외 | 4 | -0.2 / -0.15 / -0.05 | 4 | 3650 / 3650 / 3650 |

**전체 기간 분포**는 두 키로 좁히기 전의 직접 호출 위치를 각각 센다. `days`에 쓴 `normal_modifier_time`, `short_modifier_time`, `long_modifier_time`, `very_long_modifier_time`, 기간 생략, 그 밖의 표기 순으로 이벤트 4,451곳은 2,443 / 726 / 644 / 256 / 204 / 178곳, 저널 178곳은 46 / 6 / 45 / 23 / 48 / 10곳이다. `days = 1825`처럼 일수를 직접 쓴 경우는 기타에 넣었다.

이벤트 4,521곳에서 표시용 `show_as_tooltip` 70곳을 뺐다. 저널 326곳에서는 `show_as_tooltip` 44곳, `event_outcome_effect_desc` 103곳, `event_outcome_activated_effect_desc` 1곳을 뺐다. `map_tooltip`도 제외 대상이며 이번에는 0곳이다. 근거는 `mod/documentation/effects.log`의 `show_as_tooltip`과 `game/common/journal_entries/journal_entries.md`다. `hidden_effect`와 `custom_tooltip` 안의 숨은 효과는 포함한다. `game/common/journal_entries/07_zaibatsu.txt`의 `add_modifier = modifier_zaibatsu_oligarchy`처럼 이름만 쓰는 형식도 기간 생략에 넣었다.

### 저널에서 확인한 곳

- `game/common/journal_entries/00_oregon.txt`의 `je_oregon`과 `game/common/journal_entries/00_german_unification.txt`의 `je_schleswig_holstein_question`을 `game/common/static_modifiers/content_1_modifiers.txt`의 `oregon_resolved`, `schleswig_holstein_question_solver`와 각각 짝짓는다. `je_oregon`은 완료 효과의 `else` 분기에서만 `oregon_resolved`를 직접 준다.
- `game/common/journal_entries/03_korea.txt`의 `je_korean_rebellion`은 정부와 반군의 승리 결말에 `modifier_victory_in_korean_intervention`이 한 번씩 나온다. `every_scope_je_involved`에서 승리한 쪽을 지지했고 `scope:china_scope` 또는 `scope:japan_scope`와 일치하는 참가국을 고른다. 전자는 `c:KOR`의 `overlord`, 후자는 `c:JAP`을 저장한 값이다. `game/common/static_modifiers/07_sphere_of_influence_4_modifiers.txt`에서 패배 쪽 `modifier_failed_korean_intervention`은 위신 -0.15와 영향력 -0.10이라 제외했다.
- `game/common/journal_entries/06_spanish_africa.txt`의 `je_conquest_of_tetouan`, `je_western_saharan_conquest`, `je_guinean_conquest`에서 해당 보상을 주는 분기만 골랐다. `game/common/static_modifiers/spanish_africa_modifiers.txt`에서 세 보상 모두 위신 0.05에 정통성 10과 군부 찬성 3도 붙는다. 기간을 명시한 6건 중 3건이 이 연쇄에 속한다.
- `game/common/journal_entries/06_cuba.txt`의 `je_cuba_la_vida_dulce`와 `je_cuba_independencia`는 각각 `game/common/static_modifiers/cuban_modifiers.txt`의 `cuba_dominate_market`(0.2)과 `cuba_libre_total`(0.1)을 준다. 기간을 생략해 계수 집계에만 넣었다. 뒤쪽에는 `country_prestige_add = 25`도 있다.
- `game/common/journal_entries/06_the_carlist_wars.txt`의 `je_the_first_carlist_war`는 `effect_all_involved`에서 `carlist_war_spc_reward`를 20년간 준다. `game/common/static_modifiers/00_ip4_04_modifiers.txt`에서 위신 계수는 0.1이지만 부여할 때 `is_decaying = yes`라서 감쇠 필드 생략 표본에서 뺐다.

### 이벤트에서 확인한 곳

- `game/events/agitators_events/historic_agitator_events.txt`의 `historical_agitators.3.a`, `historical_agitators.10.a`, `historical_agitators.12.a`와 `game/common/static_modifiers/agitators_5_modifiers.txt`의 추방 보정치 세 개를 본다.
- `game/events/agitators_events/revolution_events_02.txt`의 `revolution_pulse_events.24.b`에서 `if`와 `else`가 모두 `game/common/static_modifiers/agitators_4_revolution_modifiers.txt`의 `modifier_surgical_reprisal`을 쓴다.
- `game/events/balkans_events/montenegro_events.txt`의 `mon_state_formation.7`에서 선택지 `.b`, `.c`, `.e`, `.g`는 `scope:devout`에 각각 다른 불이익을 준다. `game/common/static_modifiers/montenegrin_modifiers.txt`의 `mon_devout_angry_2`부터 `mon_devout_angry_5`까지는 찬성과 인구층 유치에도 불이익이 있다. 한 집단에 주는 3,650일 표본 6건 중 4건이 이 이벤트에 몰려 있다.
- `game/events/hawaii_events.txt`의 `hawaii_events.2.b`에서 `game/common/static_modifiers/03_event_ig_opinion_modifiers.txt`의 `deporting_disloyal_igs`를 기업가에게 준다. 같은 선택지의 `multiplier = 0.5`는 `national_defence_modifier`에만 붙는다.
- `game/events/brazil/vargas.txt`의 `BRZ_vargas.8.a`는 `random_interest_group`에 `modifier_repressed_by_integralists`를 913일간 준다. `game/common/static_modifiers/content_204_modifiers.txt`의 계수는 -0.1이다.
- `game/events/soi_events/00_lobbies_events_04.txt`의 아래 10곳은 `scope:relevant_ig` 또는 `scope:first_party_member` 하나에 -0.1을 1,825일간 준다. 같은 이름의 중복을 합치면 8건이다. 앞의 일곱 정의는 `game/common/static_modifiers/07_sphere_of_influence_4_modifiers.txt`, 마지막 정의는 `game/common/static_modifiers/content_304_modifiers.txt`에 있다.

| 선택지 | 보정치 |
|---|---|
| `lobby_events.1.c`, `lobby_events.3.c`, `lobby_events.5.c` | `modifier_lobby_attempt_failed` |
| `lobby_events.8.b` | `modifier_party_position_rejected` |
| `lobby_events.9.c` | `modifier_rejected_military_support` |
| `lobby_events.10.c` | `modifier_rejected_western_ties` |
| `lobby_events.12.c` | `modifier_lobby_philistinism` |
| `lobby_events.14.b` | `modifier_commercial_lobby_disregarded` |
| `lobby_events.18.b` | `modifier_jingoism_not_wanted` |
| `fund_lobbies_events.2.b` | `modifier_foreign_influence_concerns` |

「사라지는 권세」는 지주 한 집단에 붙는다. 여러 집단에 동시에 줄 수 있는 아래 경로는 한 집단 표본에서 뺐다.

- `game/events/red_scare_events.txt`의 `red_scare.1.a`와 `red_scare.1.b`는 `every_interest_group`에 각각 `modifier_red_scared`(-0.2)와 `modifier_red_scared_reactionary`(-0.05)를 준다. 두 정의는 `game/common/static_modifiers/content_204_modifiers.txt`에 있다. 둘 다 3,650일이라 기간만 맞춘 비교에는 넣었다.
- `game/events/brazil/vargas.txt`의 `BRZ_populism.7.b`는 `every_member`에 `modifier_fraud_accusations_brazil`을 913일간 준다. `game/events/peoples_springtime.txt`의 `peoples_springtime.9`는 `every_interest_group`에 `modifier_revolution_defeated_light`를 12개월간 준다. 두 경로 모두 3,650일 표본에서도 빠진다.

### 위 표본을 다시 계산하기

Windows PowerShell 5.1에서 첫 명령의 `$game`과 `Measure-BalanceRange`를 그대로 쓴다. 여기서는 호출과 대조하기 전에 정의를 빼지 않도록 `game/common/static_modifiers/`의 77개 파일을 모두 읽는다. 위와 같은 한 줄 수치 대입문에서 정치적 힘 보정치 이름 329개, 위신 보정치 이름 187개를 얻었다. 다른 키를 조사할 때는 `Get-BalanceDefinitions`에 넘기는 키와 아래의 부호·대상 조건을 바꾼다.

`$found`에는 표시용을 포함해 두 키 중 하나가 든 보정치를 직접 쓰는 673곳이 남는다. `File`은 `game/` 아래 경로다. `Path`는 바깥 블록부터 부여 위치까지 순서대로 보여 준다. `Term`의 `-`는 기간 생략, `Decay`의 빈칸은 감쇠 필드 생략이다.

```powershell
function Get-BalanceDefinitions([string]$Key) {
    $result = @{}
    $pattern = '^\s*' + [regex]::Escape($Key) + '\s*=\s*([+-]?\d+(?:\.\d+)?)\s*(?:#.*)?$'
    foreach ($f in Get-ChildItem "$game\common\static_modifiers" -File -Filter '*.txt') {
        $id = $null
        foreach ($line in [IO.File]::ReadLines($f.FullName)) {
            if ($line -cmatch '^\s*([\w.-]+)\s*=\s*\{') { $id = $Matches[1] }
            if ($line -cmatch $pattern) {
                if (!$id -or $result.ContainsKey($id)) { throw "$($f.Name) $id" }
                $result[$id] = [decimal]$Matches[1]
            }
        }
    }
    $result
}
$power = Get-BalanceDefinitions 'interest_group_pol_str_mult'
$prestige = Get-BalanceDefinitions 'country_prestige_mult'

function Get-BalanceCalls($Folder) {
    $token = [regex]'"(?:\\.|[^"\\])*"|#[^\n]*|\badd_modifier\s*=\s*"?([\w.-]+)"?|(?:([\w.:-]+)\s*\??=\s*)?\{|}'
    $tip = '/(show_as_tooltip|event_outcome_effect_desc|event_outcome_activated_effect_desc|map_tooltip)/'
    foreach ($f in Get-ChildItem "$game\$Folder" -Recurse -File -Filter '*.txt') {
        $s = [IO.File]::ReadAllText($f.FullName)
        $line = 1
        $last = 0
        $stack = [Collections.Generic.List[string]]::new()
        foreach ($m in $token.Matches($s)) {
            if ($m.Value[0] -in '#','"') { continue }
            if ($m.Value -eq '}') {
                $tag = $stack[-1]
                $stack.RemoveAt($stack.Count - 1)
                if ($tag -cne 'add_modifier') { continue }
                $body = $s.Substring($start, $m.Index - $start) -replace '#[^\n]*',''
            } elseif ($m.Groups[1].Success) {
                $at = $m.Index
                $body = 'name = ' + $m.Groups[1].Value
            } else {
                $stack.Add($m.Groups[2].Value)
                if ($stack[-1] -ceq 'add_modifier') {
                    $at = $m.Index
                    $start = $at + $m.Length
                }
                continue
            }
            $line += [regex]::Matches($s.Substring($last, $at - $last), '\n').Count
            $last = $at
            $path = $stack -join '/'
            if ($body -cnotmatch '\bname\s*=\s*"?([\w.-]+)') { throw $f.FullName }
            $id = $Matches[1]
            $term = if ($body -cmatch '\b(days|months|years)\s*=\s*([^\s}]+)') {
                $Matches[1] + '=' + $Matches[2]
            } else { '-' }
            [pscustomobject]@{
                File = $f.FullName.Substring($game.Length + 1)
                Line = $line
                Path = $path
                Name = $id
                Term = $term
                Decay = [regex]::Match($body, '\bis_decaying\s*=\s*(\w+)').Groups[1].Value
                Scaled = $body -cmatch '\bmultiplier\s*='
                Preview = "/$path/" -cmatch $tip
            }
        }
        if ($stack.Count) { throw $f.FullName }
    }
}
$eventCalls = @(Get-BalanceCalls 'events')
$journalCalls = @(Get-BalanceCalls 'common\journal_entries')
$calls = $eventCalls + $journalCalls
$found = @($calls | Where-Object { $power.ContainsKey($_.Name) -or $prestige.ContainsKey($_.Name) })
$listed = @($found | Where-Object { !$_.Preview } | Sort-Object File, Line)
$report = Join-Path $env:TEMP "victoria-3-balance-$PID.tsv"
# $report에 파일:줄, 저널 또는 이벤트, 보정치, 정의 값, 기간, 감쇠, 대상 순으로 저장한다.
$wrappers = '^(option|immediate|outcome|effect|if|else_if|else|hidden_effect|custom_tooltip|random_list|\d+)$'
$listed | ForEach-Object {
    $entry, $path = $_.Path -split '/', 2
    $target = ($path -split '/' -notmatch $wrappers) -join '/'
    if (!$target) { $target = 'root' }
    $value = if ($power.ContainsKey($_.Name)) { $power[$_.Name] } else { $prestige[$_.Name] }
    "$($_.File):$($_.Line)", $entry, $_.Name, $value, $_.Term, $_.Decay, $target -join "`t"
} | Set-Content -LiteralPath $report -Encoding UTF8
$listed.Count
```

원문에서 `File`과 `Name`으로 호출을 찾는다. `Path`를 따라 분기와 실제 대상을 확인하고 제외한 이유를 기록한다. `Preview`가 참인 곳은 표시만 하므로 먼저 뺀다. `Scaled`가 참이면 배율을 확인한 뒤 따로 센다. 이번에 고른 표본에는 배율이 없었다.

1. 저널은 `outcome`의 `effect` 또는 `effect_all_involved`에서 국가에 주는 양수 위신 보상을 고른다. 위신 17곳 중 음수 7곳과 감쇠를 명시한 양수 1곳을 뺐다. 남은 9곳에서 한국의 두 승리 분기를 합치면 8건이다.
2. 이벤트는 음수에 감쇠가 붙은 28곳 중 `option` 안의 26곳을 쓴다. `game/events/iberia_events/after_revolution_technical.txt`의 `after_revolution_technical.1`과 `game/events/peoples_springtime.txt`의 `peoples_springtime.91`은 `immediate`에서 주므로 뺐다.
3. 이번 선택지에서 여러 집단에 줄 수 있는 곳은 `every_interest_group`과 `every_member` 안의 5곳이다. 나머지 21곳에서 `modifier_surgical_reprisal`의 두 분기와 `modifier_lobby_attempt_failed`의 세 호출을 각각 한 건으로 합치면 18건이다. 패치 후에는 새 대상과 기간 표기가 생겼는지 다시 본다.

아래 명령은 이벤트와 저널 순으로 전체 기간 분포를 보인다. 이어서 위 표 순서대로 계수와 일수를 한 줄씩 출력한다. `game/common/script_values/event_values.txt`에서 `long_modifier_time`은 3,650일이다. 기간을 생략한 건은 일수 계산에서 뺀다.

```powershell
foreach ($batch in $eventCalls, $journalCalls) {
    $batch | Group-Object Preview | Format-Table Count, Name
    $batch | Where-Object { !$_.Preview } | Group-Object Term | Sort-Object Count -Descending |
        Format-Table Count, Name
}
$je = @($journalCalls | Where-Object {
    !$_.Preview -and $_.Path -cmatch '/outcome/effect(_all_involved)?(/|$)' -and
    $prestige.ContainsKey($_.Name) -and $prestige[$_.Name] -gt 0 -and !$_.Decay
})
$options = @($eventCalls | Where-Object {
    !$_.Preview -and $_.Path -cmatch '/option(/|$)' -and $_.Decay -ceq 'yes' -and
    $power.ContainsKey($_.Name) -and $power[$_.Name] -lt 0
})
if (@($je + $options | Where-Object Scaled).Count) { throw '배율이 붙은 사례를 먼저 분리한다.' }
$je = @($je | Sort-Object Name, Term -Unique)
$single = @($options | Where-Object {
    $_.Path -cnotmatch '/every_(interest_group|member)(/|$)'
} | Sort-Object Name, Term -Unique)
$allLong = @($options | Where-Object Term -EQ 'days=long_modifier_time' |
    Sort-Object Name, Term -Unique)
$singleLong = @($single | Where-Object Term -EQ 'days=long_modifier_time')

$duration = @{}
Get-Content "$game\common\script_values\event_values.txt" -Encoding UTF8 | ForEach-Object {
    if ($_ -cmatch '^(\w+_modifier_time)\s*=\s*(\d+)\s*(?:#.*)?$') {
        $duration['days=' + $Matches[1]] = [int]$Matches[2]
    }
}
function Show-BalanceSample($Rows, $Values) {
    Measure-BalanceRange @($Rows | ForEach-Object { $Values[$_.Name] })
    $days = foreach ($r in $Rows) {
        if ($r.Term -eq '-') { continue }
        if (!$duration.ContainsKey($r.Term)) { throw $r.Term }
        $duration[$r.Term]
    }
    Measure-BalanceRange $days
}
Show-BalanceSample $je $prestige
Show-BalanceSample @($je | Where-Object Term -NE '-') $prestige
Show-BalanceSample $single $power
Show-BalanceSample $singleLong $power
Show-BalanceSample $allLong $power
Show-BalanceSample @($allLong | Where-Object Path -NotLike 'mon_state_formation.7/*') $power
```
