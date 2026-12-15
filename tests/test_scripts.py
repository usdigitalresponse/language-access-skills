"""Checks on the scripts that come with the skills."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "skills" / "usdr-translation" / "scripts"


def run(script, *texts):
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for i, text in enumerate(texts):
            path = Path(tmp) / f"{i}.txt"
            path.write_text(text, encoding="utf-8")
            paths.append(path)
        result = subprocess.run([sys.executable, SCRIPTS / script, *paths],
                                capture_output=True, encoding="utf-8", check=True)
    return json.loads(result.stdout)


class CompareElementsTest(unittest.TestCase):
    def test_unchanged(self):
        for english, spanish in [
            ("Call 1-800-555-0100 by January 15, 2027.", "Llame al 1-800-555-0100 antes del 15 de enero de 2027."),
            ("Visit ui.example.gov/reset.", "Visite ui.example.gov/reset para continuar."),
            ("Open 8:00 a.m. to 4:30 p.m.", "Abierto de 8:00 a.m. a 4:30 p.m."),
            ("You owe $1,000 (0.9%).", "Debe $1,000 (0.9%)."),
            ("Call (800) 555-HELP.", "Llame al 1-800-555-HELP."),
            ("Report 100 SNAP cases.", "Informe 100 casos de SNAP."),
        ]:
            with self.subTest(english):
                self.assertTrue(run("compare_elements.py", english, spanish)["all_match"])

    def test_changed(self):
        for kind, english, spanish in [
            ("phone_numbers", "Call 800-555-0100", "Llame al 800-555-0199"),
            ("lettered_phone_numbers", "Call 1-800-555-HELP", "Llame al 1-800-555-AYUDA"),
            ("urls", "Go to ui.example.gov/reset", "Vaya a ui.example.gov/cambiar"),
            ("urls", "Go to uihelp.info", "Vaya a uihelp.co"),
            ("emails", "fraud@example.gov", "fraude@example.gov"),
            ("hashtags", "#StopFraud", "#AltoFraude"),
            ("other_numbers", "Text 55512", "Envíe un mensaje al 55513"),
        ]:
            with self.subTest(english):
                report = run("compare_elements.py", english, spanish)
                self.assertFalse(report["all_match"])
                self.assertTrue(report[kind]["missing_from_translation"])
                self.assertTrue(report[kind]["added_in_translation"])

    def test_swapped(self):
        report = run("compare_elements.py", "Help: 800-555-0100. Fraud: 800-555-0111.",
                     "Ayuda: 800-555-0111. Fraude: 800-555-0100.")
        self.assertTrue(report["phone_numbers"]["order_changed"])
        self.assertFalse(report["all_match"])


class CheckGlossaryTest(unittest.TestCase):
    GLOSSARY = ("Title row,\nEnglish term,Spanish term \nClaim *,Solicitud\nAble (to work)*,Apto/a (para trabajar)\n"
                "Suitable new job/work,Trabajo/empleo adecuado\nPersonal identification number (PIN),"
                "Número de identificación personal (PIN)\n")

    def check(self, english, spanish):
        report = run("check_glossary.py", self.GLOSSARY, english, spanish)
        return [[t["english"] for t in report[k]] for k in ("found", "not_found")]

    def test_approved_term_used(self):
        self.assertEqual(self.check("Your claims", "Sus solicitudes"), [["Claim *"], []])
        self.assertEqual(self.check("Enter your PIN", "Escriba su PIN"),
                         [["Personal identification number (PIN)"], []])
        self.assertEqual(self.check("Are you able to work?", "¿Está apta para trabajar?"),
                         [["Able (to work)*"], []])

    def test_other_term_used(self):
        self.assertEqual(self.check("Your claim", "Su reclamo"), [[], ["Claim *"]])

    def test_web_addresses_are_not_terms(self):
        glossary = "English term,Spanish term\nUnemployment Insurance (UI),Seguro de desempleo\n"
        report = run("check_glossary.py", glossary, "Visit ui.example.gov or email ui@example.gov.",
                     "Visite ui.example.gov o escriba a ui@example.gov.")
        self.assertEqual(report["found"] + report["not_found"], [])
        report = run("check_glossary.py", glossary, "Apply for UI by 8 a.m.", "Solicite el seguro de desempleo.")
        self.assertEqual([t["english"] for t in report["found"]], ["Unemployment Insurance (UI)"])

    def test_alternatives_share_the_rest_of_the_term(self):
        self.assertEqual(self.check("You must work.", "Debe trabajar."), [[], []])
        self.assertEqual(self.check("Suitable new work", "Empleo adecuado"), [["Suitable new job/work"], []])


if __name__ == "__main__":
    unittest.main()
