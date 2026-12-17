#!/usr/bin/env python3
"""Build the files that people download and add to their AI assistant.

Run it from the repo, with nothing to install:

    python3 build.py

What it does
------------
1. Checks that every skill is ready (see `problems`). If anything is wrong,
   it lists every problem and stops without writing any files.
2. Packages each folder in skills/ into three downloads:

    downloads/<skill>.skill               with scripts (Claude)
    downloads/<skill>-no-scripts.skill    without scripts (ChatGPT)
    downloads/<skill>-no-scripts.zip      the same files, to unzip (Gemini)

Why there are versions without scripts
--------------------------------------
The scripts check phone numbers, links, amounts and glossary terms. Claude can
run them. ChatGPT accepts them but can't open them, and Gemini rejects any
skill that contains them. A .skill file is a zip file with a different ending.

When to run it
--------------
After any change in skills/. Commit the new downloads with the change:
tests/test_packages.py fails if they're out of date.
"""

import csv
import io
import re
import sys
import zipfile
from pathlib import Path

# --- Settings ---------------------------------------------------------------

ROOT = Path(__file__).resolve().parent

# The skills to package, in pairs: a skill and the skill that reviews its work.
# Each name is a folder in skills/. The two skills in a pair must use the same
# programs, materials version and glossaries (see `problems`).
PAIRS = [
    ("usdr-translation", "usdr-translation-review"),
    ("usdr-plain-language", "usdr-plain-language-review"),
]
SKILLS = [name for pair in PAIRS for name in pair]

# The folder in each skill that's left out of the no-scripts version.
SCRIPTS_FOLDER = "scripts"

# The only file types allowed in the no-scripts version, so that code can't
# end up in it by accident.
NO_SCRIPTS_TYPES = {".md", ".csv"}

# Files that computers create on their own, which never belong in a download.
JUNK = {"__pycache__", ".DS_Store", ".pytest_cache"}

# Columns every glossary must have: "English term", plus a second column that
# depends on the glossary's language folder, such as glossaries/es/. A term
# counts only if both are filled in. check_glossary.py looks for the Spanish
# columns too.
ENGLISH_COLUMN = "English term"
SPANISH_COLUMN = "Spanish term"
SECOND_COLUMN = {
    "es": SPANISH_COLUMN,  # translation glossaries
    "en": "English definition",  # plain language glossaries
}

# Wording each prompt and rubric must contain, by the folder it's in, ignoring
# capital letters. These are the rules that protect readers from scams, so an
# update must not drop them.
REQUIRED = {
    "prompts": "Security, Fraud and Account Safety",
    "rubrics": "limits this score to 2",
}

# Zip files record a date and permissions for each file. Using the same ones
# every time means a download only changes when its contents do.
ZIP_DATE = (2026, 1, 1, 0, 0, 0)  # year, month, day, hour, minute, second
FILE_PERMISSIONS = 0o644  # the owner can edit; everyone else can only read
ZIP_PERMISSIONS_SHIFT = 16  # zip stores permissions in the upper 16 bits

# --- What to look for in each skill's references/catalog.md -----------------

# A file the catalog points to, such as `glossaries/es/unemployment-insurance.csv`
CATALOG_FILE = re.compile(r"`(?P<path>(?:prompts|rubrics|glossaries)/[^`]+)`")
# The line "**Programs covered:** unemployment insurance"
PROGRAMS = re.compile(r"\*\*Programs covered:\*\* (?P<programs>.+)")
# The line "**Materials version:** 1.0"
VERSION = re.compile(r"\*\*Materials version:\*\* (?P<version>.+)")
# The Status cell of a row whose materials aren't final
DRAFT_STATUS = "| Draft |"


# --- Reading the skills -----------------------------------------------------

def read_catalog(skills, name):
    """The text of a skill's catalog, which lists its programs and materials."""
    return (skills / name / "references" / "catalog.md").read_text(encoding="utf-8")


def programs_covered(catalog):
    """The catalog's "Programs covered" value."""
    return PROGRAMS.search(catalog).group("programs").strip()


def materials_version(catalog):
    """The catalog's "Materials version" value."""
    return VERSION.search(catalog).group("version").strip()


def material_type(material):
    """The folder a material is in: "prompts", "rubrics" or "glossaries"."""
    folder, _, _ = material.partition("/")
    return folder


def glossary_language(material):
    """The language folder a glossary is in, such as "es" in glossaries/es/."""
    return Path(material).parts[1]


def glossary_terms(data, second_column=SPANISH_COLUMN):
    """Count the glossary's complete entries: those with an English term and
    something in the second column (see SECOND_COLUMN).

    The column names must be in the first row. If a title is above them, the
    columns aren't found and the count is 0, which stops the build.
    """
    # "utf-8-sig" ignores the invisible marker that Excel adds to CSV files
    text = io.StringIO(data.decode("utf-8-sig"), newline="")
    return sum(
        1 for row in csv.DictReader(text)
        if (row.get(ENGLISH_COLUMN) or "").strip() and (row.get(second_column) or "").strip()
    )


# --- Checking that the skills are ready -------------------------------------

def material_problem(references, material):
    """What's wrong with one file listed in a catalog, or None if it's fine."""
    path = references / material
    if not path.is_file():
        return f"references/{material} is missing"

    if material_type(material) == "glossaries":
        second_column = SECOND_COLUMN.get(glossary_language(material))
        if not second_column:
            return f"{material} is in a language folder that SECOND_COLUMN in build.py doesn't list"
        if not glossary_terms(path.read_bytes(), second_column):
            return (f"{material} has no terms, or its first row isn't a header "
                    f'with "{ENGLISH_COLUMN}" and "{second_column}"')
        return None

    wording = REQUIRED[material_type(material)]
    if wording.lower() not in path.read_text(encoding="utf-8").lower():
        return f'{material} is missing the security wording "{wording}"'
    return None


def all_the_same(values):
    """Whether every value in a list is equal."""
    return all(value == other for value in values for other in values)


def problems(skills):
    """List everything that should stop a build. An empty list means it's ready.

    For each skill, checks that:
    - the description in SKILL.md names the same programs as the catalog,
      because assistants use the description to decide when to use the skill
    - every file in the catalog exists and is usable (see `material_problem`)
    - the no-scripts version would contain only allowed file types

    Then checks that the two skills in each pair have the same programs,
    materials version and glossaries. Otherwise, the review could mark down
    correct work.
    """
    found = []
    for pair in PAIRS:
        found += pair_problems(skills, pair)
    return found


def pair_problems(skills, pair):
    """The problems in one pair of skills (see `problems`)."""
    found = []
    programs, versions, glossaries = [], [], []  # one entry per skill, to compare

    for name in pair:
        references = skills / name / "references"
        catalog = read_catalog(skills, name)
        covered = programs_covered(catalog)

        description = f"Programs covered: {covered}."
        if description not in (skills / name / "SKILL.md").read_text(encoding="utf-8"):
            found.append(f'{name}: the description in SKILL.md should say "{description}"')

        skill_glossaries = {}  # {path in the catalog: contents}
        for material in CATALOG_FILE.findall(catalog):
            problem = material_problem(references, material)
            if problem:
                found.append(f"{name}: {problem}")
            if material_type(material) == "glossaries" and (references / material).is_file():
                skill_glossaries[material] = (references / material).read_bytes()

        for path in skill_files(skills / name, scripts=False):
            if Path(path).suffix not in NO_SCRIPTS_TYPES:
                found.append(f"{path} can't go in the no-scripts version (only .md and .csv files)")

        programs.append(covered)
        versions.append(materials_version(catalog))
        glossaries.append(skill_glossaries)

    names = " and ".join(pair)
    if not all_the_same(programs):
        found.append(f"{names} cover different programs: {programs}")
    if not all_the_same(versions):
        found.append(f"{names} have different materials versions: {versions}")
    if not all_the_same(glossaries):
        found.append(f"{names} have different glossaries")
    return found


def is_draft(catalog):
    """Whether the catalog marks its version, or any of its rows, as a draft."""
    return "draft" in materials_version(catalog).lower() or DRAFT_STATUS in catalog


# --- Making the downloads ---------------------------------------------------

def skill_files(folder, scripts=True):
    """Collect the files for one version of a skill.

    Returns {path inside the download: contents}. Paths start with the skill's
    name, so unzipping a download gives one folder. Files are sorted so they're
    always in the same order. `scripts=False` leaves out the scripts folder.
    """
    files = {}
    for file in sorted(folder.rglob("*")):
        path = file.relative_to(folder)
        is_junk = not JUNK.isdisjoint(path.parts)
        is_script = folder / SCRIPTS_FOLDER in file.parents
        if file.is_file() and not is_junk and (scripts or not is_script):
            files[f"{folder.name}/{path.as_posix()}"] = file.read_bytes()
    return files


def zip_bytes(files):
    """Zip the files from `skill_files` in memory and return the zip's contents."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for path, data in files.items():
            info = zipfile.ZipInfo(path, date_time=ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = FILE_PERMISSIONS << ZIP_PERMISSIONS_SHIFT
            archive.writestr(info, data)
    return buffer.getvalue()


def packages(skills):
    """Make every download in memory. Returns {file name: contents}.

    Nothing is saved here, so the tests can compare the result with the files
    in downloads/.
    """
    built = {}
    for name in SKILLS:
        with_scripts = zip_bytes(skill_files(skills / name))
        no_scripts = zip_bytes(skill_files(skills / name, scripts=False))
        built[f"{name}.skill"] = with_scripts
        built[f"{name}-no-scripts.skill"] = no_scripts
        built[f"{name}-no-scripts.zip"] = no_scripts
    return built


def build(skills, downloads):
    """Check the skills, then save the downloads. Stops if there are problems."""
    found = problems(skills)
    if found:
        sys.exit("Not built:\n- " + "\n- ".join(found))

    downloads.mkdir(exist_ok=True)
    for name, data in packages(skills).items():
        (downloads / name).write_bytes(data)
        print(f"Built {downloads.name}/{name}")

    # Drafts can be built for testing, so this is a reminder and not an error
    drafts = [name for name in SKILLS if is_draft(read_catalog(skills, name))]
    if drafts:
        print(f"Note: these catalogs still mark materials as a draft: {', '.join(drafts)}. "
              "Update the version and status when the materials are final.")


if __name__ == "__main__":
    build(ROOT / "skills", ROOT / "downloads")
