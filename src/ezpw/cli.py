"""Kommandozeile: `ezpw` gibt eine Passphrase aus, `ezpw -p 20` ein Passwort."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys

from . import __version__
from .generator import WortlisteFehler, entropie_passphrase, entropie_passwort, passphrase, passwort

# Unter dieser Stärke gibt ezpw einen Hinweis aus.
MINDEST_BIT = 60

ZWISCHENABLAGE = (
    ["pbcopy"],
    ["wl-copy"],
    ["xclip", "-selection", "clipboard"],
    ["clip"],
)


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="ezpw",
        description="Sichere deutsche Passphrasen und Passwörter.",
        epilog="Beispiele:  ezpw   |   ezpw -w 5 -g -z   |   ezpw -p 24   |   ezpw -k",
    )
    p.add_argument("-w", "--woerter", type=int, default=6, metavar="N", help="Anzahl Wörter (Standard: 6)")
    p.add_argument("-t", "--trenner", default="-", metavar="ZEICHEN", help="Zeichen zwischen den Wörtern (Standard: -)")
    p.add_argument("-g", "--gross", action="store_true", help="Wörter großschreiben")
    p.add_argument("-z", "--ziffer", action="store_true", help="eine Ziffer anhängen")
    p.add_argument("-p", "--passwort", type=int, metavar="LÄNGE", help="statt Passphrase ein Passwort dieser Länge")
    p.add_argument("-e", "--einfach", action="store_true", help="Passwort ohne Sonderzeichen")
    p.add_argument("-a", "--anzahl", type=int, default=1, metavar="N", help="wie viele erzeugen (Standard: 1)")
    p.add_argument("-k", "--kopieren", action="store_true", help="in die Zwischenablage kopieren")
    p.add_argument("-s", "--still", action="store_true", help="nur das Ergebnis ausgeben, ohne Hinweise")
    p.add_argument("--version", action="version", version=f"ezpw {__version__}")
    return p


def kopieren(text: str) -> bool:
    for befehl in ZWISCHENABLAGE:
        if shutil.which(befehl[0]):
            try:
                subprocess.run(befehl, input=text.encode(), check=True, capture_output=True)
                return True
            except (OSError, subprocess.CalledProcessError):
                continue
    return False


def main(argv: list[str] | None = None) -> int:
    p = parser()
    args = p.parse_args(argv)

    if args.anzahl < 1:
        p.error("--anzahl muss mindestens 1 sein.")

    try:
        if args.passwort is not None:
            ergebnisse = [passwort(args.passwort, args.einfach) for _ in range(args.anzahl)]
            bits = entropie_passwort(args.passwort, args.einfach)
        else:
            ergebnisse = [
                passphrase(args.woerter, args.trenner, args.gross, args.ziffer) for _ in range(args.anzahl)
            ]
            bits = entropie_passphrase(args.woerter, args.ziffer)
    except ValueError as fehler:
        p.error(str(fehler))
    except WortlisteFehler as fehler:
        print(f"ezpw: Fehler: {fehler}", file=sys.stderr)
        return 1

    # Ergebnis auf stdout, Hinweise auf stderr: so lässt sich ezpw in Skripten verwenden.
    print("\n".join(ergebnisse))

    hinweise = [f"Stärke: {bits:.0f} Bit"]
    if bits < MINDEST_BIT:
        hinweise.append(f"Achtung: unter {MINDEST_BIT} Bit. Mehr Wörter oder Zeichen nehmen.")
    if args.kopieren:
        if kopieren("\n".join(ergebnisse)):
            hinweise.append("In die Zwischenablage kopiert.")
        else:
            hinweise.append("Kein Programm für die Zwischenablage gefunden (pbcopy, wl-copy, xclip, clip).")
    if not args.still:
        print("  ".join(hinweise), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
