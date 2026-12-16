import contextlib
import io
import string
import unittest
from unittest import mock

from ezpw.cli import main
from ezpw.generator import (
    WortlisteFehler,
    entropie_passphrase,
    entropie_passwort,
    passphrase,
    passwort,
    pruefe_wortliste,
    wortliste,
)


class Wortliste(unittest.TestCase):
    def test_7776_eindeutige_woerter(self):
        liste = wortliste()
        self.assertEqual(len(liste), 7776)
        self.assertEqual(len(set(liste)), 7776)

    def test_nur_kleinbuchstaben_ohne_umlaute(self):
        self.assertTrue(all(set(w) <= set(string.ascii_lowercase) for w in wortliste()))

    def test_veraendertes_wort_faellt_auf(self):
        veraendert = ("passwort",) + wortliste()[1:]
        with self.assertRaises(WortlisteFehler):
            pruefe_wortliste(veraendert)

    def test_fehlendes_wort_faellt_auf(self):
        with self.assertRaises(WortlisteFehler):
            pruefe_wortliste(wortliste()[:-1])


class Passphrase(unittest.TestCase):
    def test_standard_sechs_woerter(self):
        teile = passphrase().split("-")
        self.assertEqual(len(teile), 6)
        self.assertTrue(all(t in wortliste() for t in teile))

    def test_gross_und_ziffer(self):
        teile = passphrase(4, trenner=".", gross=True, ziffer=True).split(".")
        self.assertEqual(len(teile), 5)
        self.assertTrue(all(t[0].isupper() for t in teile[:4]))
        self.assertIn(teile[4], string.digits)

    def test_zufaellig(self):
        self.assertEqual(len({passphrase() for _ in range(50)}), 50)

    def test_mindestens_ein_wort(self):
        with self.assertRaises(ValueError):
            passphrase(0)

    def test_entropie(self):
        self.assertAlmostEqual(entropie_passphrase(6), 77.55, places=1)


class Passwort(unittest.TestCase):
    def test_laenge_und_alle_klassen(self):
        for _ in range(200):
            pw = passwort(8)
            self.assertEqual(len(pw), 8)
            for klasse in (string.ascii_lowercase, string.ascii_uppercase, string.digits, string.punctuation):
                self.assertTrue(any(z in klasse for z in pw))

    def test_einfach_ohne_sonderzeichen(self):
        for _ in range(200):
            self.assertTrue(passwort(12, einfach=True).isalnum())

    def test_zu_kurz(self):
        with self.assertRaises(ValueError):
            passwort(3)

    def test_entropie(self):
        self.assertAlmostEqual(entropie_passwort(20), 131.09, places=1)


class Kommandozeile(unittest.TestCase):
    def ausfuehren(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_standard(self):
        code, out, err = self.ausfuehren()
        self.assertEqual(code, 0)
        self.assertEqual(len(out.strip().split("-")), 6)
        self.assertIn("78 Bit", err)

    def test_anzahl_und_passwort(self):
        _, out, _ = self.ausfuehren("-p", "16", "-a", "3")
        zeilen = out.split()
        self.assertEqual(len(zeilen), 3)
        self.assertTrue(all(len(z) == 16 for z in zeilen))

    def test_warnung_bei_schwacher_phrase(self):
        _, _, err = self.ausfuehren("-w", "3")
        self.assertIn("Achtung", err)

    def test_still(self):
        _, _, err = self.ausfuehren("-s")
        self.assertEqual(err, "")

    def test_kaputte_wortliste_bricht_ab(self):
        with mock.patch("ezpw.cli.passphrase", side_effect=WortlisteFehler("kaputt")):
            code, out, err = self.ausfuehren()
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("kaputt", err)

    def test_ungueltige_eingabe(self):
        with self.assertRaises(SystemExit):
            self.ausfuehren("-p", "2")


if __name__ == "__main__":
    unittest.main()
