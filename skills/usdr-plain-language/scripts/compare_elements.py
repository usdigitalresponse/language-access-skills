#!/usr/bin/env python3
"""Compare the elements a translation must keep unchanged: URLs, email
addresses, phone numbers, hashtags, dollar amounts, percentages and other numbers.

    python compare_elements.py source.txt translation.txt

How it works: it finds every element in each text, tidies them so that
formatting differences don't count (such as "(800) 555-0100" and
"800-555-0100"), then compares the two lists.

Prints a JSON report. For each kind of element, it shows what's in the source,
what's missing from or added in the translation, and whether the order changed
(which can mean two phone numbers or amounts were swapped). "all_match" is true
if there are no differences at all.

Some differences are expected: a translation may spell out small numbers
("3" -> "tres") or write dates differently ("1/3/2028" -> "3 de enero de 2028").
Check each difference in context.
"""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

# How to recognize each kind of element. Order matters: each kind is removed before the next is matched (emails
# before URLs, so an email's domain isn't counted as a URL)
PATTERNS = {
    "emails": re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b"),
    "urls": re.compile(r"\b(?:https?://|www\.)\S+|\b[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}\b(?:/\S*)?", re.I),
    "hashtags": re.compile(r"#\w*[^\W\d]\w*"),
    # Numbers with letters, like 1-800-555-HELP
    "lettered_phone_numbers": re.compile(r"(?:\b1[\s.-]?)?(?:\(\d{3}\)\s?|\b\d{3}[.-])(?=[\d.-]*[A-Z])[A-Z\d]+(?:[.-][A-Z\d]+)*\b"),
    "phone_numbers": re.compile(r"(?:\+?1[\s.-]?)?\(?\b\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}\b"),
    "dollar_amounts": re.compile(r"\$\s?\d[\d,]*(?:\.\d+)?"),
    "percentages": re.compile(r"\b\d+(?:[.,]\d+)?\s?%"),
}
# The parts of a URL: "https://" (optional), "example.gov", "/reset"
URL_PARTS = re.compile(r"^(?P<scheme>(?:https?://)?)(?P<host>[^/]*)(?P<path>.*)$", re.I)
# Any other number, once the elements above are removed
NUMBER = re.compile(r"\b\d[\d,]*(?:\.\d+)?\b")
# Stripped from both ends of a match (sentence punctuation, quotes, «»)
EDGE_PUNCTUATION = ".,;:()\"'“”‘’«»"
# A U.S. phone number without the country code (1)
PHONE_NUMBER_LENGTH = 10


def normalize(kind, value):
    """Tidy one element so that only real differences count, not formatting."""
    value = value.strip(EDGE_PUNCTUATION)
    if kind == "emails":
        return value.lower()
    if kind == "urls":
        # Hosts aren't case-sensitive; paths can be, so keep the path's case
        url = URL_PARTS.match(value)
        return url["scheme"].lower() + url["host"].lower() + url["path"]
    if kind == "lettered_phone_numbers":
        # Keep letters and digits only, without the country code
        return re.sub(r"[\W_]", "", value).removeprefix("1")
    if kind == "phone_numbers":
        # Keep digits only, without the country code
        return re.sub(r"\D", "", value)[-PHONE_NUMBER_LENGTH:]
    return re.sub(r"\s", "", value)


def extract(text):
    """Find every element in a text. Returns {kind: elements, in order}."""
    found = {}
    remaining = text
    for kind, pattern in PATTERNS.items():
        values = [normalize(kind, m) for m in pattern.findall(remaining)]
        found[kind] = values
        remaining = pattern.sub(" ", remaining)
    found["other_numbers"] = [n.strip(EDGE_PUNCTUATION) for n in NUMBER.findall(remaining)]
    return found


def compare(source, translation):
    """Report the differences between two results from `extract`."""
    report = {}
    for kind in source:
        # Counters keep track of repeats, so a number used twice in the source
        # and once in the translation is reported as missing
        missing = Counter(source[kind]) - Counter(translation[kind])
        added = Counter(translation[kind]) - Counter(source[kind])
        report[kind] = {
            "in_source": source[kind],
            "missing_from_translation": sorted(missing.elements()),
            "added_in_translation": sorted(added.elements()),
            "order_changed": not missing and not added and source[kind] != translation[kind],
        }
    report["all_match"] = all(not r["missing_from_translation"] and not r["added_in_translation"]
                              and not r["order_changed"]
                              for r in report.values())
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path, help="the English text file")
    parser.add_argument("translation", type=Path, help="the translated text file")
    files = parser.parse_args()

    report = compare(extract(files.source.read_text(encoding="utf-8", errors="replace")),
                     extract(files.translation.read_text(encoding="utf-8", errors="replace")))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
