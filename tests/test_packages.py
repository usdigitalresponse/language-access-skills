"""Checks on the skills and their downloads. No installs needed:

    python3 -m unittest discover tests
"""

import contextlib
import io
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import build  # noqa: E402

SKILLS, DOWNLOADS = build.ROOT / "skills", build.ROOT / "downloads"
UI_GLOSSARY = "glossaries/es/unemployment-insurance.csv"
UI_ENGLISH_GLOSSARY = "glossaries/en/unemployment-insurance.csv"
GLOSSARIES = {  # made-up glossaries, by language folder
    "es": "English term,Spanish term\nOverpayment,Sobrepago\n",
    "en": "English term,English definition\nOverpayment,Money you were paid but weren't owed\n",
}
GLOSSARY = GLOSSARIES["es"]
TRANSLATION_SKILLS = build.PAIRS[0]


def contents(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return {name: z.read(name) for name in z.namelist()}


class RepoTest(unittest.TestCase):
    """The files in this repo."""

    def test_skill_names_match_folders(self):
        for name in build.SKILLS:
            self.assertIn(f"\nname: {name}\n", (SKILLS / name / "SKILL.md").read_text(encoding="utf-8"))

    def test_scripts_with_the_same_name_are_the_same(self):
        seen = {}  # {script name: contents}
        for name in build.SKILLS:
            for script in (SKILLS / name / "scripts").glob("*.py"):
                self.assertEqual(seen.setdefault(script.name, script.read_bytes()), script.read_bytes(),
                                 f"{name}/scripts/{script.name} differs from another skill's copy")

    @unittest.skipUnless(DOWNLOADS.is_dir(), "no downloads built yet")
    def test_downloads_match_the_skills(self):
        self.assertEqual(build.problems(SKILLS), [])
        expected = build.packages(SKILLS)
        self.assertEqual({f.name for f in DOWNLOADS.iterdir() if f.name not in build.JUNK}, set(expected))
        for name, data in expected.items():
            self.assertEqual(contents((DOWNLOADS / name).read_bytes()), contents(data),
                             f"{name} is out of date: run python3 build.py")


class BuildTest(unittest.TestCase):
    """The build, on a temporary copy of the skills with made-up materials."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.skills, self.downloads = Path(tmp.name) / "skills", Path(tmp.name) / "downloads"
        shutil.copytree(SKILLS, self.skills)
        for name in build.SKILLS:
            catalog = (self.skills / name / "references/catalog.md").read_text(encoding="utf-8")
            for material in build.CATALOG_FILE.findall(catalog):
                if build.material_type(material) == "glossaries":
                    self.write(name, material, GLOSSARIES[build.glossary_language(material)])
                else:
                    self.write(name, material, build.REQUIRED[build.material_type(material)])

    def write(self, name, material, text):
        path = self.skills / name / "references" / material
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def assert_not_built(self, message):
        with self.assertRaises(SystemExit) as stopped:
            build.build(self.skills, self.downloads)
        self.assertIn(message, str(stopped.exception))
        self.assertFalse(self.downloads.exists())

    def test_builds_every_download(self):
        with contextlib.redirect_stdout(io.StringIO()):
            build.build(self.skills, self.downloads)
        self.assertEqual(len(list(self.downloads.iterdir())), 3 * len(build.SKILLS))
        for name in build.SKILLS:
            full = contents((self.downloads / f"{name}.skill").read_bytes())
            plain = contents((self.downloads / f"{name}-no-scripts.skill").read_bytes())
            self.assertEqual(plain, contents((self.downloads / f"{name}-no-scripts.zip").read_bytes()))
            self.assertIn(f"{name}/SKILL.md", plain)
            self.assertEqual({Path(p).suffix for p in plain}, {".md", ".csv"})
            # The scripts are the only difference
            scripts = {f"{name}/scripts/{f.name}" for f in (self.skills / name / "scripts").glob("*.py")}
            self.assertTrue(scripts)
            self.assertEqual({p for p in full if p not in plain}, scripts)
            self.assertEqual(plain, {p: full[p] for p in plain})

    def test_same_files_give_the_same_package(self):
        self.assertEqual(build.packages(self.skills), build.packages(self.skills))

    def test_stops_if_a_material_is_missing(self):
        (self.skills / "usdr-translation/references/prompts/es/unemployment-insurance.md").unlink()
        self.assert_not_built("prompts/es/unemployment-insurance.md is missing")

    def test_stops_if_the_glossary_is_empty(self):
        for name in TRANSLATION_SKILLS:
            self.write(name, UI_GLOSSARY, "English term,Spanish term\n")
        self.assert_not_built("has no terms")

    def test_stops_if_an_english_glossary_has_no_definitions(self):
        for name in build.PAIRS[1]:
            self.write(name, UI_ENGLISH_GLOSSARY, "English term,English definition\nOverpayment,\n")
        self.assert_not_built('with "English term" and "English definition"')

    def test_security_wording_ignores_capital_letters(self):
        self.write("usdr-plain-language", "prompts/en/unemployment-insurance.md",
                   "Security, fraud and account safety messages")
        with contextlib.redirect_stdout(io.StringIO()):
            build.build(self.skills, self.downloads)

    def test_stops_if_security_wording_is_missing(self):
        self.write("usdr-translation", "prompts/es/unemployment-insurance.md", "Translate this.")
        self.assert_not_built("missing the security wording")

    def test_stops_if_the_glossaries_differ(self):
        self.write("usdr-translation", UI_GLOSSARY, GLOSSARY + "Hearing,Audiencia\n")
        self.assert_not_built("usdr-translation and usdr-translation-review have different glossaries")

    def test_stops_if_a_plain_language_pair_differs(self):
        self.write("usdr-plain-language", UI_ENGLISH_GLOSSARY, GLOSSARIES["en"] + "Hearing,A meeting\n")
        self.assert_not_built("usdr-plain-language and usdr-plain-language-review have different glossaries")

    def test_stops_if_the_description_doesnt_match_the_catalog(self):
        for name in build.SKILLS:
            path = self.skills / name / "references/catalog.md"
            path.write_text(path.read_text(encoding="utf-8").replace(
                "covered:** unemployment insurance", "covered:** unemployment insurance, SNAP"), encoding="utf-8")
        self.assert_not_built('should say "Programs covered: unemployment insurance, SNAP."')

    def test_stops_if_code_is_outside_the_scripts_folder(self):
        self.write("usdr-translation", "check.txt", "print('hi')\n")
        self.assert_not_built("can't go in the no-scripts version")


if __name__ == "__main__":
    unittest.main()
