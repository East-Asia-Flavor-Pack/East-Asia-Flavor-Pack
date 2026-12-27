# Victoria 3 Localization Syntax for Writers

## File and Entry Shape

Use the language-specific folder, filename suffix, and header:

```yml
l_english:
 my_namespace.1.t: "A New Beginning"
```

```yml
l_korean:
 my_namespace.1.t: "새로운 시작"
```

```yml
l_simp_chinese:
 my_namespace.1.t: "新的开始"
```

Existing files may use `key:0`, `key:1`, or unversioned `key:`. The number is localization version metadata, not part of the key. Preserve the convention of the file being edited; do not normalize a file merely for consistency.

Keep one localization value on one physical line. Encode visible paragraph breaks as `\n\n` and line breaks as `\n`.

## Key Families

### Events

The common family is:

```yml
 my_namespace.1.t: "Title"
 my_namespace.1.d: "Description"
 my_namespace.1.f: "Flavor"
 my_namespace.1.a: "First option"
 my_namespace.1.b: "Second option"
```

This is a convention, not a generator. The event script is authoritative. Conditional blocks may reference keys such as `.ta`, `.t1`, `.d.japan`, `.f2`, or any other valid identifier. Localize every referenced branch and do not create speculative variants.

### Journal Entries

For a journal key `je_example`:

- `je_example` is the title.
- `je_example_reason` supplies the reason when the JE omits `reason`. An explicit `reason` can select a key or conditional branches.
- If the active title uses scoped data, supply `je_example_concluded` as the static title for the concluded list.
- `je_example_status` is the fallback returned when no scripted `status_desc` is defined.
- `je_example_progress` is the fallback returned when no scripted `progress_desc` is defined.
- `_goal`, `_complete`, `_fail`, `_invalid`, and tooltip keys are used only when the script or UI references them.

In vanilla 1.15.2 each `outcome` can reference distinct `header`, `effect_header`, and `conclusion_desc` keys. A goal condition can have its own `custom_tooltip` inside `outcome.trigger`. Trace separately any `scripted_button` and `scripted_progress_bar` definitions the journal uses. The [Korean journal examples](vanilla-korean-journals.md) pair these fields with their displayed text.

## Dynamic Localization

Preserve expressions character-for-character unless the script scope itself is being fixed:

```yml
 $other_loc_key$
 [ROOT.GetCountry.GetName]
 [SCOPE.sCountry('target_country').GetName]
 [SCOPE.sCharacter('minister').GetFullName]
 [GetLawType('law_free_trade').GetName]
 [GetStateRegion('STATE_SEOUL').GetName]
 [GetScriptedValue('example_value')|0]
 [Concept('concept_journal_entry', '$concept_journal_entries$')]
 [concept_journal_entry]
```

- `$key$` can insert another localization value. In a format string, the caller can also supply a substitution, as with `$EFFECT$` in a journal outcome’s `effect_header`. Preserve the placeholder when translating.
- Bracket expressions evaluate game data. Do not translate identifiers inside them.
- Formatters after `|` control number, sign, percent, precision, or casing. Preserve them deliberately.
- `GetName` may include game formatting; `GetNameNoFormatting` is useful inside quotations, possessives, or an existing style span. Follow current vanilla or nearby EAFP usage for the same object type.
- A saved scope must exist at the time the text is rendered. If it may be absent, the script needs a conditional localization branch; prose cannot repair an invalid scope.

When translating, compare token sets between languages. Every source token should normally appear exactly once in each translation unless grammar or an intentional omission demands otherwise.

## Formatting and Icons

Common paired spans include:

```text
#bold important text#!
#italic quoted or literary text#!
#v highlighted value#!
#positive_value beneficial text#!
#negative_value harmful text#!
```

The corpus also contains legacy or alias forms such as `#b`, `#BOLD`, color tags, `#lore`, `#tooltippable`, and icons such as `@money!`. Preserve a nearby working pattern rather than inventing a new tag. Every opened formatting span needs a closing `#!` in the correct nesting order.

Use `$EFFECT_LIST_BULLET$` or the bullet convention already established by the relevant vanilla/EAFP UI. Do not put manual mechanics into narrative text when a custom tooltip can display them more clearly.

## Vanilla Punctuation by Language

Compare the same kind of field under `game/localization/<language>/`. When possible, look up the same vanilla key across the target languages. Follow each language's usual treatment of dialogue, attribution, titles, and UI labels. A speaker's pause and a compact progress label can require different punctuation.

| Language | Quotations and titles | Pauses, lists, and spacing |
|---|---|---|
| Korean | Use `\"대사\"` for dialogue and `\"작품명\"` for a quoted work. Use `'인용'` for an inner quote or a short highlighted term. Attach particles directly, as in `\"$NVT$\"을`. | Use `...` for a pause, with a space before the next word in running text. Prefer `갑, 을, 병` for lists and `항목: 값` for labels. |
| English | Use straight double quotes for speech and quoted works, single quotes inside them, and straight apostrophes in contractions and possessives. | Use `...` for a pause, `A, B, and C` for a list, and `Label: value` for a label. Follow comparable vanilla usage for dashes and attributions. |
| Simplified Chinese | Use `“对话”`, nested `‘引语’`, and `《作品名》` for works. | Use `，。！？：；（）`, `、` for lists, `……` for pauses, and `——` for a prose dash or attribution. Omit padding around Chinese punctuation. Keep `·` in names and work/chapter titles where appropriate. |

These are EAFP defaults for the three locales. Do not use corner quotes (U+300C through U+300F), including in new source notes. Choose separators by meaning. A map tooltip can use a colon before its status and parentheses around its owner. Keep numerical signs, decimal points, thousands separators, and ranges distinct from prose.

The table's short examples are illustrative. Two vanilla comparisons from Victoria 3 1.15.3 show the conventions in context.

- `events/japan_events/ep2_japan_political_events.txt` selects `japan_politics.1.f` as `flavor`. Compare the quotation and work attribution in `ep2_04_l_korean.yml` and its English and Simplified Chinese counterparts.
- In `events/agitators_events/agitators_election_events.txt` the option `name` selects `agitators_election_events.35.a`. Its value in `agitators_4_l_korean.yml` and the English equivalent end in `...`. The Simplified Chinese value ends in `……`.

## String Delimiters, Paragraphs, and Comments

- Keep the outer ASCII double quotes in all three languages. For visible straight double quotes, `\"` is the usual EAFP escape. Some English files use literal inner double quotes. Preserve working serialization when the displayed punctuation already matches vanilla.
- Edit prose separately from keys, version suffixes, comments, and markup. Protect `[SCOPE.sCountry('target_country').GetName]`, `$KEY$`, `#b;italic text#!` delimiters, tooltip arguments, icons, and `\n` escapes. Avoid global character replacement. In particular, `#!` closes formatting and the apostrophes in scope calls delimit arguments.
- Use `\n\n` between prose paragraphs, a quotation and attribution, or narrative and mechanics. Use a single `\n` for list rows or dialogue turns when a full paragraph break is unnecessary.
- An inline `# comment` after the closing value is not player-facing. Preserve useful source or translator notes, but do not expose TODOs as localization.

## Conditional Text

Event and journal scripts often select text through:

```txt
desc = {
    first_valid = {
        triggered_desc = {
            desc = my_namespace.1.d1
            trigger = { ... }
        }
        triggered_desc = {
            desc = my_namespace.1.d2
            trigger = { always = yes }
        }
    }
}
```

The final `always = yes` branch is a fallback. Each branch should describe only facts guaranteed by its trigger. Keep shared wording semantically aligned so that a variant does not accidentally change unrelated facts, tense, or viewpoint.

## Multilingual Consistency

Check parity at three levels:

1. **Keys:** the same live key exists in every language the feature supports.
2. **Tokens:** dynamic expressions, formatting tags, icons, and referenced loc keys are preserved.
3. **Meaning:** stakes, agency, uncertainty, and option intent are the same even when syntax differs.

Do not translate proper names blindly. Search existing localization first:

```powershell
rg -n "Gwanghwamun|광화문|光化门" localization "D:\SteamLibrary\steamapps\common\Victoria 3\game\localization"
```

For Korean dynamic nouns, follow established particle helpers:

```yml
 [SCOPE.sCountry('target').GetName](이)가
 [SCOPE.sCountry('target').GetName](을)를
 [SCOPE.sCountry('target').GetName](와)과
```

Do not add English spaces around Chinese substitutions unless required for a foreign name or UI token.

## Writer-Focused Validation

For a touched feature, use targeted searches rather than scanning only the localization file:

```powershell
rg -n "my_namespace\.1|je_my_feature" events common localization
rg -n "title =|desc =|flavor =|name =|status_desc|progress_desc" events common\journal_entries
rg -n "my_namespace\.1\.(t|d|f|[a-z])" localization
```

Then check:

- each script-referenced key exists;
- no live key exists only in a `.disable` file;
- the correct language header is present;
- outer quotes, formatting spans, and dynamic brackets are balanced;
- options match their effects and `ai_chance` intent;
- conditional variants have a fallback where the script expects one;
- text files are UTF-8 with BOM and CRLF;
- in-game `error.log` shows no missing localization or invalid localization function after runtime testing.
