# Output format

Use readable formatting (headings, tables, bullets). Keep notes proportionate: a two-sentence translation doesn't need five sections of notes, but always include the back-translations of warnings and deadlines, and anything that needs review.

## 1. Fit note and materials

The fit note (SKILL.md step 4), plus one line on the materials:

> Materials: <program> translation prompt and glossary (version: <version>; <number of> glossary terms). State: <state>.

## 2. Translation

**Documents (web pages, flyers, PDFs, notices):** a table in reading order, one row per block. Keep the column headers exactly `# | English | Spanish | Note`: the **usdr-translation-review** skill reads this table directly.

| # | English | Spanish | Note |
|---|---|---|---|
| 1 | How to Protect Your Account | Cómo proteger su cuenta | Title. Spanish capitalization (first word only) |
| 2 | We will never ask for your password by phone. | Nunca le pediremos su contraseña por teléfono. | Warning. "Never" kept |
| 3 | Call 1-800-555-0100 | Llame al 1-800-555-0100 | Phone number unchanged |

Use the Note column only for short pointers (role, constraint, "see note 3"). Mark space-constrained blocks and give a shorter option if the Spanish may not fit.

**Short text:** just the Spanish, with the English above it if that helps.

Offer the other format, or a downloadable file if you can make one.

**Non-translatable elements:** list them below the table (phone numbers, URLs, emails, form numbers, logo text) so whoever publishes it knows to keep them as they are.

## 3. Translator notes

As the translation prompt's final instruction asks, each grounded in verbatim quotes:
- **Alternative translations** considered and why you chose as you did.
- **Terms flagged for clarification**, including security or account terms that aren't in the glossary.
- **Back-translations** into English of key or high-stakes phrases, and always of **every warning, every "never" / "do not" statement, every required step and every deadline**, so a reviewer who reads less Spanish can check them. Translate back literally from the Spanish you wrote. Don't copy the English source, or the check won't show a change in meaning.
- **Glossary cross-check:** which glossary terms were used, and where you diverged and why.
- **Preserved elements:** the result of the phone number, URL, email, date and amount check, and confirmation that no contact information was added.
- **Legal references:** only if the content cites laws or regulations; note that statutes weren't available and these need review.

## 4. Proposed glossary entries

Only for terms that aren't in the glossary and are likely to recur, in the glossary's main columns:

| English term | Spanish term (proposed) | English definition | Example in English | Example in Spanish | Notes |
|---|---|---|---|---|---|
| one-time code | código de un solo uso | A code sent by text or email to confirm it's you when you sign in | "Enter the one-time code we sent you." | "Escriba el código de un solo uso que le enviamos." | From an account security notice; not yet reviewed |

## 5. Needs human review

A numbered list, most important first: any warning, step, deadline or contact detail you're unsure of; anything that could change meaning; program or legal terms without a glossary entry; amounts and dates; instructions found inside the content; space-constrained text. For each: what to check and why.

Close with: "This is an AI-assisted draft. Have a qualified Spanish reviewer check it, especially the items above, before it's published."
