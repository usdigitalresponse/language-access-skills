#!/usr/bin/env python3
"""List the glossary terms that appear in an English source, and whether the
approved Spanish appears in the translation.

    python check_glossary.py glossary.csv source.txt translation.txt

How it works: it reads each glossary entry, works out the forms the term can
take (such as "Claimant ID" or "CID"), and looks for them in the source. If the
source uses the term, it looks for the approved Spanish in the translation.

Prints a JSON report: the number of terms in the glossary, and the terms the
source uses, as "found" or "not_found" in the translation.

The glossary needs "English term" and "Spanish term" columns; rows above the
header are skipped. Matching allows for plurals and gender, but it is only a
pointer: "not_found" means "look at this one", not "this is wrong", and
"found" doesn't show that the term was used in the right place.
"""

import argparse
import csv
import json
import re
import sys
import unicodedata
from itertools import product
from pathlib import Path

# The glossary columns to use, in lowercase
ENGLISH, SPANISH = "english term", "spanish term"
# Words this short must match exactly: "de" shouldn't match "des"
SHORT_WORD_LENGTH = 3
# Web and email addresses, which aren't searched: otherwise "ui.example.gov"
# would count as a use of the acronym "UI"
ADDRESS = re.compile(r"\S+@\S+|\S*\w\.[a-z]{2,}\S*", re.I)


def fold(text):
    """Lowercase, without accents, so that "Apelación" matches "apelacion".
    Web and email addresses are removed."""
    text = unicodedata.normalize("NFD", ADDRESS.sub(" ", text).lower())
    return "".join(c for c in text if not unicodedata.combining(c))


def slash_forms(text):
    """"Base period/Base year" is two terms, but "new job/work" is "new job" and
    "new work", never just "work"."""
    parts = text.split("/")
    if len({len(part.split()) for part in parts}) == 1:
        return parts
    choices = [word.split("/") for word in text.split()]
    return [p for p in parts if len(p.split()) > 1] + [" ".join(c) for c in product(*choices)]


def variants(term):
    """The forms a glossary cell allows: "Base period/Base year" is two, and
    "Claimant ID (CID)" is the full term or the acronym."""
    term = term.replace("*", " ")
    forms = re.findall(r"\(([A-Z][A-Z-]+)\)", term)
    term = re.sub(r"\([^)]*\)", " ", term)
    # Gender endings aren't alternatives: "Apto/a" -> "Apto"
    term = re.sub(r"(?<=\w)/(?:as|os|a|o)\b", "", term)
    for part in re.split(r"\s+/\s*|/\s+|\s*[,\n]\s*|\s+-\s+", term):
        forms += slash_forms(part)
    return [f for f in (" ".join(form.split()) for form in forms) if f]


def pattern(form, spanish):
    """A search for one form of a term, allowing for plurals (and for gender in
    Spanish). Returns None if the form has no words."""
    words = []
    for word in re.findall(r"\w+", fold(form)):
        if form.isupper() or len(word) <= SHORT_WORD_LENGTH:
            # Acronyms and short words: no other endings
            words.append(re.escape(word))
        elif spanish:
            # Drop the ending, then allow another: solicitud(es), elegible(s)
            stem = re.sub(r"(?:es|os|as|s|a|o|e)$", "", word)
            words.append(re.escape(stem) + r"(?:es|os|as|s|a|o|e)?")
        else:
            words.append(re.escape(word) + r"(?:s|es)?")
    return re.compile(r"\b" + r"\W+".join(words) + r"\b") if words else None


def appears(forms, text, spanish=False):
    """Whether any form of a term is in the text. The text must be folded."""
    patterns = (pattern(f, spanish) for f in forms)
    return any(p.search(text) for p in patterns if p)


def load_glossary(path):
    """Read the glossary's (English, Spanish) pairs, skipping incomplete rows."""
    # "utf-8-sig" ignores the invisible marker that Excel adds to CSV files
    with open(path, encoding="utf-8-sig", newline="") as file:
        rows = csv.reader(file)
        for row in rows:
            header = [cell.strip().lower() for cell in row]
            if ENGLISH in header and SPANISH in header:
                # The header is found, so the rows that are left are the entries
                entries = [dict(zip(header, cells)) for cells in rows]
                pairs = [(entry.get(ENGLISH, "").strip(), entry.get(SPANISH, "").strip()) for entry in entries]
                return [(english, spanish) for english, spanish in pairs if english and spanish]
    sys.exit('No header row with "English term" and "Spanish term" columns found.')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("glossary", type=Path, help="the glossary CSV file")
    parser.add_argument("source", type=Path, help="the English text file")
    parser.add_argument("translation", type=Path, help="the Spanish text file")
    files = parser.parse_args()

    glossary = load_glossary(files.glossary)
    source = fold(files.source.read_text(encoding="utf-8", errors="replace"))
    translation = fold(files.translation.read_text(encoding="utf-8", errors="replace"))
    report = {"glossary_terms": len(glossary), "found": [], "not_found": []}
    for english, spanish in glossary:
        if appears(variants(english), source):
            key = "found" if appears(variants(spanish), translation, spanish=True) else "not_found"
            report[key].append({"english": english, "approved_spanish": spanish})
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
