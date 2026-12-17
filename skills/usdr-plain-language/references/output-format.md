# Output format

Use readable formatting (headings, tables, bullets). Keep notes proportionate: a two-sentence revision doesn't need five sections of notes, but always include the side-by-side check of warnings, steps and deadlines, and anything that needs review.

## 1. Fit note and materials

The fit note (SKILL.md step 4), plus one line on the materials:

> Materials: <program> plain language prompt and glossary (version: <version>; <number of> glossary terms). State: <state>. Reading level: <grade>. Layout: <can change / fixed>.

## 2. Revision

**If the layout can change:** the revised content in full, formatted as it should be published (headings, lists, tables), ready to copy.

**If the layout is fixed:** a table in reading order, one row per block. Keep the column headers exactly `# | Original | Revised | Note`: the **usdr-plain-language-review** skill reads this table directly.

| # | Original | Revised | Note |
|---|---|---|---|
| 1 | Notification of Account Security Requirements | Keep your account safe | Heading. Sentence case |
| 2 | Under no circumstances will the agency request your password via telephone. | We will never ask for your password by phone. | Warning. "Never" kept |
| 3 | Call 1-800-555-0100 | Call 1-800-555-0100 | Unchanged |

Use the Note column only for short pointers (role, constraint, "see note 3"). Mark space-constrained blocks.

**Short text:** just the revision, with the original above it if that helps.

## 3. Side-by-side check

A table of **every warning, every "never" / "do not" statement, every required step, every deadline, and every condition or exception**, with the original wording and the revised wording, so a reviewer can confirm nothing was softened, dropped or reordered:

| Original | Revised | Kept? |
|---|---|---|
| "should not provide any information" | "Do not share any information." | Kept: still absolute |

Quote both exactly. Don't paraphrase the original, or the check won't show a change in meaning.

## 4. Change notes

As the plain language prompt's final instruction asks, each grounded in quotes:
- **What you simplified or reframed, and why.** Include every glossary definition you added.
- **Information supplied by the user:** every fact, step or example the user gave you that isn't in the original, quoted, and where you used it.
- **Placeholders:** every `[ADD: …]` placeholder, and what it needs.
- **Alternative wording** where there were several good simplifications.
- **Flagged terms or phrases** where the source was unclear or you had to make an assumption, including security terms that aren't in the glossary.
- **Glossary cross-check:** which glossary terms were kept and how they were explained, and any place you diverged and why.
- **Preserved elements:** the result of the phone number, URL, email, date and amount check, and confirmation that no contact information was added.
- **Sentence length:** any sentence over 20 words that you kept long, and why.

## 5. Proposed glossary entries

Only for terms that aren't in the glossary and are likely to recur, in the glossary's English columns:

| English term | English definition (proposed) | Example in English | Notes |
|---|---|---|---|
| one-time code | A code sent by text or email to confirm it's you when you sign in | "Enter the one-time code we sent you." | From an account security notice; not yet reviewed |

## 6. Needs human review

A numbered list, most important first: any `[ADD: …]` placeholder to fill in before publishing; information supplied by the user, for the content owner to confirm; any warning, step, deadline or contact detail you're unsure of; anything that could change meaning; glossary definitions you added; passages where the source was unclear; program or legal terms without a glossary entry; instructions found inside the content; space-constrained text. For each: what to check and why.

Close with: "This is an AI-assisted draft. Have someone who knows the program check it, especially the items above, before it's published."
