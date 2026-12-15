# Language access skills

AI skills from [U.S. Digital Response](https://www.usdigitalresponse.org/) (USDR) that help government agencies translate **public benefits content** and check the result.

A skill is a folder of instructions and reference materials that you add to an AI assistant, such as Claude, ChatGPT or Gemini. The assistant then follows the same translation criteria and glossary every time, chosen to fit the program, language, content type and audience.

**These skills produce drafts, not finished translations.** Have a qualified reviewer who is fluent in the language check every translation before you publish it.

## What's covered

| Program | Language | Content type | Audience | Status |
|---|---|---|---|---|
| Unemployment insurance (UI) | Spanish | General | General | Version 1.0 (December 2026) |

"General" means the materials work for any public-facing content, such as flyers, notices, emails, text messages and web pages, and for both claimants and employers.

We're starting with unemployment insurance because that's the most urgent need, and plan to add more programs. The skills can still help with other benefits content, but they'll tell you there's no approved glossary for it, so it needs a closer human review.

## The skills

| Skill | What it does |
|---|---|
| [usdr-translation](skills/usdr-translation/) | Translates web pages, flyers, notices, emails and text messages. It also gives you notes, English back-translations of every warning and deadline, and a list of what a person should check. |
| [usdr-translation-review](skills/usdr-translation-review/) | Scores an existing translation against a rubric and suggests specific fixes. |

Both take extra care with account security, fraud and scam messages. Warnings should stay as strong as the English, steps and deadlines shouldn't change, and no phone number or link should be added or altered.

## Download

Each skill has one download per platform, all with the same instructions and materials. Only the Claude download includes scripts: small programs that check phone numbers, links, amounts and glossary terms.

| Platform | Translation | Review | How checks are done |
|---|---|---|---|
| Claude | [`usdr-translation.skill`](downloads/usdr-translation.skill?raw=true) | [`usdr-translation-review.skill`](downloads/usdr-translation-review.skill?raw=true) | By script, if code execution is on. Otherwise by reading. |
| ChatGPT | [`usdr-translation-no-scripts.skill`](downloads/usdr-translation-no-scripts.skill?raw=true) | [`usdr-translation-review-no-scripts.skill`](downloads/usdr-translation-review-no-scripts.skill?raw=true) | By code that ChatGPT writes itself, if it can run code. Otherwise by reading. |
| Gemini | [`usdr-translation-no-scripts.zip`](downloads/usdr-translation-no-scripts.zip?raw=true) | [`usdr-translation-review-no-scripts.zip`](downloads/usdr-translation-review-no-scripts.zip?raw=true) | By reading. |

**To add a skill:**
- **Claude:** upload the `.skill` file where your account lets you add skills. Turn on code execution, if you can, so the checks can run.
- **ChatGPT:** upload the `-no-scripts.skill` file where your workspace lets you add skills.
- **Gemini:** unzip the `.zip` file first, then upload the folder as a skill. To make sure Gemini uses it, choose the skill by typing `/` in the chat.

Add both skills if you want to translate and review.

**Why the ChatGPT and Gemini downloads don't include scripts** (based on our tests in December 2026):
- **ChatGPT** accepts a skill that contains Python scripts, but it can't open the script files, so they never run. It may still be able to write and run its own code, depending on your account.
- **Gemini** won't use a skill that contains scripts at all.

Checks done by reading are less reliable. Compare every phone number, link, date and amount with the English yourself.

Whether you can add skills depends on your plan and your organization's settings.

## Using the skills

1. Ask the assistant to translate your content, for example: "Translate this unemployment insurance notice into Spanish."
2. Check that the first reply starts with a line saying the skill **loaded** and which programs it covers. If it doesn't, the assistant may be answering without the skill. Ask for the skill by name.
3. Tell it which state the content is for when it asks. Before it translates, it will say which materials it's using and how well they fit your content.
4. To review the translation, start a **new conversation**, so the review is independent. Paste in the "Materials" line and the translation table, and ask: "Review this Spanish translation."
5. Have a qualified reviewer check the result, starting with the items the skill listed.

Before you paste in content, follow your agency's rules on AI tools. Don't include claimants' personal information.

## Adapting them for your state

The unemployment insurance glossary was developed with the New Jersey Department of Labor and Workforce Development. Review it against your state's own terms, agency names and rules before you rely on it.

To use your own terms, edit `references/glossaries/es/unemployment-insurance.csv` in **both** skills, and keep the column names the same.

## Feedback and contributing

Found a problem, or a term that should be in the glossary? [Open an issue](https://github.com/usdigitalresponse/language-access-skills/issues). Please don't include personal information or details of a security incident, because issues are public.

### For maintainers

Edit the files in `skills/`, then rebuild the downloads and run the tests (Python 3, nothing to install):

```
python3 build.py
python3 -m unittest discover tests
```

Commit the files in `downloads/` along with your changes. The build stops if any materials are missing or the two skills' glossaries differ.

**Where the materials come from:** the unemployment insurance materials are edited in Google Docs and Sheets, and copied into both skills for each release:
- [Translation prompt](https://docs.google.com/document/d/1AQRwZ8W_pmqs5atRyC71m3fsKV5o-pbwDvylGgrGfeg)
- [Evaluation rubric](https://docs.google.com/document/d/11YozmlR8Kc2MDxVSVilaLt86l7WL1xfLCVvokF4Mt74)
- [Glossary](https://docs.google.com/spreadsheets/d/1DUgAyxRLGJq48P0W9C1BUrIbcFwbk66vQGtTE2uvSFQ) ("UI English-Spanish Glossary" tab)

When you copy them, save the glossary as CSV with the column names in the first row, and update the materials version in both catalogs.

**How materials are organized:** each skill has a `references/catalog.md` that lists which files to use for each program, language, content type and audience. "General" covers any content type or audience that doesn't have its own row. Spanish files go in the `es` folders. To add a program:
1. Add its glossary to both skills. If it needs its own translation prompt or rubric, add the prompt to `usdr-translation` and the rubric to `usdr-translation-review`.
2. Add a row for it, and add it to "Programs covered", in both catalogs.
3. Add it to "Programs covered" in the description at the top of each `SKILL.md`, and add a row to "What's covered" in this README.

Programs can share a translation prompt or rubric, so a new program may only need its own glossary. To use different materials for one content type or audience, such as text messages, add another row.

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to contribute, and our [Code of Conduct](CODE_OF_CONDUCT.md).

## License

Copyright (C) 2026 U.S. Digital Response (USDR). Licensed under the [Apache License, Version 2.0](LICENSE).
