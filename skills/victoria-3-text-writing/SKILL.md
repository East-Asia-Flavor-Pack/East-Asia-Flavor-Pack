---
name: victoria-3-text-writing
description: Draft, rewrite, translate, or review player-facing Victoria 3 mod localization for East Asia Flavor Pack. Use for events, journals, buttons, tooltips, historical voice, and vanilla punctuation in English, Korean, or Simplified Chinese. Use the general Victoria 3 modding skill for scripting-only work.
---

# Victoria 3 Text Writing

Write localization that is structurally valid, historically grounded, and clearly divided by UI function. Match the current feature's terminology and voice without copying its mistakes.

## Preserve Existing Implementation

Use the feature's existing keys, scopes, variables, conditions, and localization branches. Do not add gameplay variables, duplicate feature logic, or extract one-use effects/triggers into scripted helpers merely to support new wording. If the authorized task also includes script changes, follow the required reuse and state rules in [Victoria 3 Modding](../victoria-3-modding/SKILL.md#required-reuse-existing-systems-and-minimize-new-state): trace and extend the existing system first, derive conditions from existing state where possible, and justify any necessary new state or shared helper.

## Workflow

1. Read the script that consumes the text before drafting.
   - Identify every referenced title, `desc`, `flavor`, option, journal, status, progress, button, and tooltip key.
   - Follow `first_valid` and `triggered_desc` branches. Variants such as `.t1`, `.d2`, `.f.japan`, or nonconsecutive option letters are real only when the script references them.
   - Note the viewpoint, scopes, event outcome, and information the player already sees in effects or tooltips.
   - When adding a Korean writing rule, record the vanilla version, script field or documented default lookup, and matching Korean file and key. Check the GUI when the rule depends on where a field appears. Describe stylistic tendencies as observations and label authored examples separately from quotations.

2. Read comparable localization in this order:
   - the same EAFP feature and language;
   - nearby EAFP content for the same country, institution, or era;
   - current installed vanilla text at `D:\SteamLibrary\steamapps\common\Victoria 3\game`;
   - strong workshop examples at `D:\SteamLibrary\steamapps\workshop\content\529340`.
   Treat workshop prose as comparative evidence, not as a syntax or quality authority. Preserve established EAFP names, transliterations, concepts, and key conventions unless the user asks to revise them.

3. Assign one job to each field before writing.
   - Event title: identify or frame the moment.
   - Event description: report what happened, where, to whom, and why a decision is needed.
   - Flavor: make the event felt through a scene, voice, image, quotation, or concise document excerpt.
   - Option: express the state's response and foreshadow its direction.
   - Journal title: name the sustained problem or project.
   - Journal reason: establish context, stakes, opposition, and the strategic objective.
   - Goal, status, progress, and tooltip: explain mechanics and current conditions.
   - Button description: depict the action and its scene. Leave out conditions, costs, figures, durations, and results; those belong in the button tooltip.
   - Also assign a speaker and register to each key. Event narration, character dialogue, state decisions, court documents, and system UI text must not all use the same sentence endings or level of formality.

4. Draft the authored language first, then localize meaning rather than sentence order.
   - Keep all script expressions and formatting tokens unchanged across languages.
   - Rebuild rhythm, honorifics, particles, and idiom for the target language.
   - Follow [vanilla punctuation by language](references/localization-syntax.md#vanilla-punctuation-by-language) when drafting, translating, or editing. For visible punctuation, matching vanilla fields in the target language take precedence over the source text and inconsistent nearby mod entries. Avoid both forms of East Asian corner quotes.
   - If no source language is identified, treat the most complete nearby EAFP language as the semantic source and state that assumption.

5. Review the text in context.
   - Ensure the description and flavor do not retell the same paragraph.
   - Ensure every option is distinguishable before reading its mechanical effects.
   - Ensure journal narrative and mechanical instructions are visually and rhetorically separable.
   - Read dynamic substitutions aloud as if populated; repair grammar around them without changing the expression.

6. Validate keys, tokens, and file format before finishing.
   - Review the edited values in each language for quote nesting, paired marks, ellipses, separators, and spacing. For punctuation-only edits, confirm that wording, numbers, and game syntax are unchanged.
   - Preserve the neighboring `:0`/`:1` or unversioned key convention.
   - Preserve the language header and exact key spelling.
   - Save edited mod text as UTF-8 with BOM and CRLF.
   - Search for every touched key in both script and all supported localization folders.

## References

Read the references required by the task:

- Read the [Korean event examples](references/vanilla-korean-events.md) when writing Korean event titles, descriptions, flavor, or choices. Each case pairs the installed vanilla script with its Korean lines, including conditional variants and source attribution.
- When drafting or revising event flavor, choose the effect the passage should have alongside its description and options. The [Korean vanilla flavor guide](references/vanilla-korean-flavor.md) compares narrative forms, their effects, and how the same voice changes across outcomes.
- Read the [Korean journal examples](references/vanilla-korean-journals.md) when writing Korean journal entries. Follow the examples for default keys, conditional reasons, goals, status, progress bars, buttons, and concluded entries.
- [references/writing-style.md](references/writing-style.md): read whenever authoring or substantially revising events, journal entries, options, or historical flavor. Its voice matrix defines the speaker, tense, formality, and sentence endings for each text type.
- [references/localization-syntax.md](references/localization-syntax.md): read whenever editing localization files, dynamic text, conditional variants, or multiple languages.
- [references/corpus-notes.md](references/corpus-notes.md): read when choosing comparison sources, calibrating length, resolving a style dispute, or refreshing the guidance against installed mods.

## Historical Voice and Accuracy

- Use period vocabulary only when it remains clear in the UI. Prefer a controlled nineteenth-century register over theatrical archaism.
- Reflect the institution or speaker's worldview without silently converting it into neutral historical fact.
- Do not fabricate a historical quotation, title, date, office, or attribution. If an exact quotation is unverified, use an unattributed fictional vignette or clearly paraphrase the idea.
- For East Asian court, petition, edict, and classical registers, preserve established EAFP terminology and ranks. Use archaic Korean or literary Chinese selectively and consistently, not as decoration in otherwise modern prose.
- Do not paste a long primary source merely because it is available. Condense it to the part that dramatizes the event unless the document itself is the event's subject.

## Delivery

When asked only to draft text, return complete key families grouped by language and briefly flag any missing script scope or unresolved historical fact. When asked to implement, edit the existing localization files and report which keys were added or revised. Do not alter gameplay effects merely to make prose easier to write.
