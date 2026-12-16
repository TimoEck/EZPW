"""Erzeugt Passphrasen und Passwörter mit kryptografisch sicherem Zufall."""

from __future__ import annotations

import hashlib
import math
import secrets
import string
from functools import lru_cache

from ._wortliste import WOERTER

# Prüfsumme der Wortliste (Wörter mit Zeilenumbruch verbunden). Sie steht bewusst
# hier und nicht in _wortliste.py: Wer nur die Liste ändert, fällt auf.
WORTLISTE_SHA256 = "46466b16ad2717972044443deb1952a20fc17d500461e156ea1c093857a229b3"
WORTLISTE_LAENGE = 7776

SONDERZEICHEN = string.punctuation
ZEICHENKLASSEN_VOLL = (string.ascii_lowercase, string.ascii_uppercase, string.digits, SONDERZEICHEN)
ZEICHENKLASSEN_EINFACH = (string.ascii_lowercase, string.ascii_uppercase, string.digits)


class WortlisteFehler(RuntimeError):
    """Die Wortliste ist verändert oder beschädigt."""


def pruefe_wortliste(woerter: tuple[str, ...]) -> None:
    """Bricht ab, wenn die Liste nicht genau die erwartete ist."""
    summe = hashlib.sha256("\n".join(woerter).encode("utf-8")).hexdigest()
    if summe != WORTLISTE_SHA256:
        raise WortlisteFehler("Die Wortliste wurde verändert (Prüfsumme stimmt nicht). Bitte ezpw neu installieren.")
    # Doppelte Absicherung, falls jemand Liste und Prüfsumme zusammen ändert.
    if len(woerter) != WORTLISTE_LAENGE or len(set(woerter)) != WORTLISTE_LAENGE:
        raise WortlisteFehler(f"Die Wortliste muss {WORTLISTE_LAENGE} verschiedene Wörter enthalten.")
    if not all(w.isascii() and w.isalpha() and w.islower() for w in woerter):
        raise WortlisteFehler("Die Wortliste darf nur Kleinbuchstaben ohne Umlaute enthalten.")


@lru_cache(maxsize=1)
def wortliste() -> tuple[str, ...]:
    """Die geprüfte deutsche Wortliste (siehe WORTLISTE_LIZENZ.txt)."""
    pruefe_wortliste(WOERTER)
    return WOERTER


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
