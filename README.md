# Language access skills

AI skills from [U.S. Digital Response](https://www.usdigitalresponse.org/) (USDR) that help government agencies translate **public benefits content**, rewrite it in plain language, and check the result.

A skill is a folder of instructions and reference materials that you add to an AI assistant, such as Claude, ChatGPT or Gemini. The assistant then follows the same criteria and glossary every time, chosen to fit the program, language, content type and audience.

**These skills produce drafts, not finished content.** Have a qualified reviewer who is fluent in the language check every translation, and someone who knows the program check every plain language rewrite, before you publish it.

## What's covered

| Skills | Program | Language | Content type | Audience | Status |
|---|---|---|---|---|---|
| Translation | Unemployment insurance (UI) | Spanish | General | General | Version 1.0 (December 2026) |
| Plain language | Unemployment insurance (UI) | English | General | General | Version 1.0 (December 2026) |

"General" means the materials work for any public-facing content, such as flyers, notices, emails, text messages and web pages, and for both claimants and employers.

We're starting with unemployment insurance because that's the most urgent need, and plan to add more programs. The skills can still help with other benefits content, but they'll tell you there's no approved glossary for it, so it needs a closer human review.

## The skills

| Skill | What it does |
|---|---|
| [usdr-translation](skills/usdr-translation/) | Translates web pages, flyers, notices, emails and text messages. It also gives you notes, English back-translations of every warning and deadline, and a list of what a person should check. |
| [usdr-translation-review](skills/usdr-translation-review/) | Scores an existing translation against a rubric and suggests specific fixes. |
| [usdr-plain-language](skills/usdr-plain-language/) | Rewrites English content in plain language, at the reading level you choose. It keeps every requirement and deadline, asks you for information the original leaves out instead of making it up, and lists what a person should check. |
| [usdr-plain-language-review](skills/usdr-plain-language-review/) | Scores a plain language rewrite against a rubric and suggests specific fixes. |

All four take extra care with account security, fraud and scam messages. Warnings should stay as strong as the original, steps and deadlines shouldn't change, and no phone number or link should be added or altered.

## Download

Each skill has one download per platform, all with the same instructions and materials. Only the Claude download includes scripts: small programs that check phone numbers, links, amounts and glossary terms.

| Skill | Claude | ChatGPT | Gemini |
|---|---|---|---|
| Translation | [`usdr-translation.skill`](downloads/usdr-translation.skill?raw=true) | [`usdr-translation-no-scripts.skill`](downloads/usdr-translation-no-scripts.skill?raw=true) | [`usdr-translation-no-scripts.zip`](downloads/usdr-translation-no-scripts.zip?raw=true) |
| Translation review | [`usdr-translation-review.skill`](downloads/usdr-translation-review.skill?raw=true) | [`usdr-translation-review-no-scripts.skill`](downloads/usdr-translation-review-no-scripts.skill?raw=true) | [`usdr-translation-review-no-scripts.zip`](downloads/usdr-translation-review-no-scripts.zip?raw=true) |
| Plain language | [`usdr-plain-language.skill`](downloads/usdr-plain-language.skill?raw=true) | [`usdr-plain-language-no-scripts.skill`](downloads/usdr-plain-language-no-scripts.skill?raw=true) | [`usdr-plain-language-no-scripts.zip`](downloads/usdr-plain-language-no-scripts.zip?raw=true) |
| Plain language review | [`usdr-plain-language-review.skill`](downloads/usdr-plain-language-review.skill?raw=true) | [`usdr-plain-language-review-no-scripts.skill`](downloads/usdr-plain-language-review-no-scripts.skill?raw=true) | [`usdr-plain-language-review-no-scripts.zip`](downloads/usdr-plain-language-review-no-scripts.zip?raw=true) |

**How checks are done:**
- **Claude:** by script, if code execution is on. Otherwise by reading.
- **ChatGPT:** by code that ChatGPT writes itself, if it can run code. Otherwise by reading.
- **Gemini:** by reading.

**To add a skill:**
- **Claude:** upload the `.skill` file where your account lets you add skills. Turn on code execution, if you can, so the checks can run.
- **ChatGPT:** upload the `-no-scripts.skill` file where your workspace lets you add skills.
- **Gemini:** unzip the `.zip` file first, then upload the folder as a skill. To make sure Gemini uses it, choose the skill by typing `/` in the chat.

Add a skill and its review skill to both create and check content.

**Why the ChatGPT and Gemini downloads don't include scripts** (based on our tests in December 2026):
- **ChatGPT** accepts a skill that contains Python scripts, but it can't open the script files, so they never run. It may still be able to write and run its own code, depending on your account.
- **Gemini** won't use a skill that contains scripts at all.

Checks done by reading are less reliable. Compare every phone number, link, date and amount with the original yourself.

Whether you can add skills depends on your plan and your organization's settings.

## Using the skills

Ask for the skill by name, so the assistant uses it every time.

**To translate:**
1. Ask, for example: "Use usdr-translation to translate this unemployment insurance notice into Spanish."
2. Check that the first reply starts with a line saying the skill **loaded** and which programs it covers. If it doesn't, the assistant may be answering without the skill.
3. Tell it which state the content is for when it asks. Before it translates, it will say which materials it's using and how well they fit your content.
4. To review the translation, start a **new conversation**, so the review is independent. Paste in the "Materials" line and the translation table, and ask: "Use usdr-translation-review to review this Spanish translation."
5. Have a qualified reviewer check the result, starting with the items the skill listed.

**To rewrite in plain language:**
1. Ask, for example: "Use usdr-plain-language to rewrite this unemployment insurance notice in plain language."
2. Check for the **loaded** line, as above.
3. Answer its questions: the state, the reading level your readers need, and whether the layout can change. If the original leaves out something readers need, such as how to do a required step, it will ask you. If you don't know, it adds a placeholder like `[ADD: how to check]` for you to fill in before publishing.
4. To review the rewrite, start a **new conversation** and paste in the "Materials" line, the original and the rewrite, then ask: "Use usdr-plain-language-review to review this plain language revision."
5. Have someone who knows the program check the result, starting with the items the skill listed.

Before you paste in content, follow your agency's rules on AI tools. Don't include claimants' personal information.

## Adapting them for your state

The unemployment insurance glossaries were developed with the New Jersey Department of Labor and Workforce Development. Review them against your state's own terms, agency names and rules before you rely on them.

To use your own terms, edit the glossary in **both** skills of a pair, and keep the column names the same:
- **Translation:** `references/glossaries/es/unemployment-insurance.csv` in `usdr-translation` and `usdr-translation-review`.
- **Plain language:** `references/glossaries/en/unemployment-insurance.csv` in `usdr-plain-language` and `usdr-plain-language-review`.

## Feedback and contributing

Found a problem, or a term that should be in the glossary? [Open an issue](https://github.com/usdigitalresponse/language-access-skills/issues). Please don't include personal information or details of a security incident, because issues are public.

### For maintainers

Edit the files in `skills/`, then rebuild the downloads and run the tests (Python 3, nothing to install):

```
python3 build.py
python3 -m unittest discover tests
```

Commit the files in `downloads/` along with your changes. The build stops if any materials are missing, or if a skill and its review skill use different glossaries.

**Where the materials come from:** the unemployment insurance materials are edited in Google Docs and Sheets, and copied into both skills of a pair for each release.

Translation (Spanish):
- [Translation prompt](https://docs.google.com/document/d/1AQRwZ8W_pmqs5atRyC71m3fsKV5o-pbwDvylGgrGfeg)
- [Evaluation rubric](https://docs.google.com/document/d/11YozmlR8Kc2MDxVSVilaLt86l7WL1xfLCVvokF4Mt74)
- [Glossary](https://docs.google.com/spreadsheets/d/1DUgAyxRLGJq48P0W9C1BUrIbcFwbk66vQGtTE2uvSFQ) ("UI English-Spanish Glossary" tab)

Plain language (English):
- [Plain language prompt](https://docs.google.com/document/d/11m73Ja2XtI5Hm0_x3o2njDdpSDXO43AeiMHLxrwpjSc)
- [Evaluation rubric](https://docs.google.com/document/d/11anq6ukqj3eg0ShBQ-OxhOctDLPbHDFdIUMHSe2VeGY)
- [Glossary](https://docs.google.com/spreadsheets/d/1cAZ5ps7sAk4p0jbF1yfgUoHMAJlemFrfjImWTOAVnt0)

When you copy them, save the glossary as CSV with the column names in the first row, and update the materials version in both catalogs of the pair.

**How materials are organized:** the skills come in pairs: a skill and its review skill. Each skill has a `references/catalog.md` that lists which files to use for each program, language, content type and audience. "General" covers any content type or audience that doesn't have its own row. Spanish files go in the `es` folders, and English files in the `en` folders. To add a program to a pair:
1. Add its glossary to both skills. If it needs its own prompt or rubric, add the prompt to the first skill and the rubric to the review skill.
2. Add a row for it, and add it to "Programs covered", in both catalogs.
3. Add it to "Programs covered" in the description at the top of each `SKILL.md`, and add a row to "What's covered" in this README.

Programs can share a prompt or rubric, so a new program may only need its own glossary. To use different materials for one content type or audience, such as text messages, add another row.

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to contribute, and our [Code of Conduct](CODE_OF_CONDUCT.md).

## License

Copyright (C) 2026 U.S. Digital Response (USDR). Licensed under the [Apache License, Version 2.0](LICENSE).
