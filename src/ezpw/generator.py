"""Erzeugt Passphrasen und Passwörter mit kryptografisch sicherem Zufall."""

from __future__ import annotations

import math
import secrets
import string
from functools import lru_cache
from importlib.resources import files

SONDERZEICHEN = string.punctuation
ZEICHENKLASSEN_VOLL = (string.ascii_lowercase, string.ascii_uppercase, string.digits, SONDERZEICHEN)
ZEICHENKLASSEN_EINFACH = (string.ascii_lowercase, string.ascii_uppercase, string.digits)


@lru_cache(maxsize=1)
def wortliste() -> tuple[str, ...]:
    """Die deutsche Wortliste (7776 Wörter, siehe WORTLISTE_LIZENZ.txt)."""
    text = files("ezpw").joinpath("wortliste_de.txt").read_text(encoding="utf-8")
    return tuple(text.split())


def passphrase(woerter: int = 6, trenner: str = "-", gross: bool = False, ziffer: bool = False) -> str:
    """Zufällige Wörter aus der Wortliste, verbunden mit `trenner`.

    `gross` schreibt jedes Wort groß, `ziffer` hängt eine Ziffer an. Beides hilft
    bei Seiten, die Großbuchstaben oder Ziffern verlangen.
    """
    if woerter < 1:
        raise ValueError("Mindestens ein Wort.")
    liste = wortliste()
    teile = [secrets.choice(liste) for _ in range(woerter)]
    if gross:
        teile = [w.capitalize() for w in teile]
    ergebnis = trenner.join(teile)
    if ziffer:
        ergebnis += trenner + secrets.choice(string.digits)
    return ergebnis


def passwort(laenge: int = 20, einfach: bool = False) -> str:
    """Zufälliges Passwort, das jede Zeichenklasse mindestens einmal enthält.

    `einfach` lässt Sonderzeichen weg, für Seiten, die sie nicht annehmen.
    """
    klassen = ZEICHENKLASSEN_EINFACH if einfach else ZEICHENKLASSEN_VOLL
    if laenge < len(klassen):
        raise ValueError(f"Mindestens {len(klassen)} Zeichen.")
    alphabet = "".join(klassen)
    # Neu ziehen, bis jede Klasse vorkommt: so bleibt jede Position gleich zufällig.
    while True:
        ergebnis = "".join(secrets.choice(alphabet) for _ in range(laenge))
        if all(any(z in klasse for z in ergebnis) for klasse in klassen):
            return ergebnis


def entropie_passphrase(woerter: int, ziffer: bool = False) -> float:
    """Stärke einer Passphrase in Bit."""
    bits = woerter * math.log2(len(wortliste()))
    return bits + (math.log2(10) if ziffer else 0)


def entropie_passwort(laenge: int, einfach: bool = False) -> float:
    """Stärke eines Passworts in Bit (leicht aufgerundet, da jede Klasse vorkommen muss)."""
    klassen = ZEICHENKLASSEN_EINFACH if einfach else ZEICHENKLASSEN_VOLL
    return laenge * math.log2(sum(len(k) for k in klassen))
