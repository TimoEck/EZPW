# EZPW

Sichere deutsche Passphrasen und Passwörter im Terminal.

```text
$ ezpw
unruhen-operette-zufahrt-laute-radrennen-gazellen
Stärke: 78 Bit
```

Eine Passphrase aus sechs zufälligen Wörtern lässt sich leichter merken und tippen als `x7#Qk!9p`, und sie ist trotzdem deutlich stärker.

- Zufall über Pythons `secrets`-Modul (kryptografisch sicher)
- Deutsche Wortliste mit 7776 Wörtern, ohne Umlaute, damit sie sich auf jeder Tastatur tippen lässt. Sie ist fest im Code eingebaut und wird bei jedem Start über ihre Prüfsumme kontrolliert
- Zeigt die Stärke in Bit an
- Keine Abhängigkeiten, läuft komplett offline

## Installation

```bash
pipx install ezpw
```

oder ohne Installation einmalig starten:

```bash
uvx ezpw
```

## Benutzung

| Befehl | Ergebnis |
|---|---|
| `ezpw` | Passphrase aus 6 Wörtern |
| `ezpw -w 5` | 5 Wörter |
| `ezpw -g -z` | Wörter großgeschrieben und eine Ziffer am Ende, für Seiten mit solchen Regeln |
| `ezpw -t " "` | Leerzeichen statt Bindestrich |
| `ezpw -p 20` | Passwort mit 20 Zeichen (Klein-, Großbuchstaben, Ziffern, Sonderzeichen) |
| `ezpw -p 20 -e` | Passwort ohne Sonderzeichen |
| `ezpw -a 5` | 5 Stück auf einmal |
| `ezpw -k` | zusätzlich in die Zwischenablage kopieren |
| `ezpw -s` | nur das Ergebnis, ohne Hinweise |

Das Ergebnis steht auf stdout, Hinweise auf stderr. So funktioniert zum Beispiel `ezpw -s | pbcopy`.

## Wie stark ist stark genug?

Jedes Wort bringt knapp 13 Bit (log₂ 7776). Unter 60 Bit gibt EZPW einen Hinweis aus.

| Wörter | Bit | Wofür |
|---|---|---|
| 4 | 52 | zu schwach |
| 5 | 65 | Konten mit Sperre nach Fehlversuchen |
| 6 | 78 | Standard, auch für Master-Passwörter |
| 7 | 90 | Verschlüsselung (Festplatte, Backups) |

Am besten verwahrt ein Passwort-Manager deine Passwörter. Dann brauchst du dir nur noch dessen Master-Passphrase zu merken. Wo eine Seite Passkeys anbietet, sind diese noch sicherer.

## Sicherheit

- **Wortliste:** Die Wörter stehen in `_wortliste.py`, ihre SHA-256-Prüfsumme steht getrennt davon in `generator.py`. Wurde die Liste verändert, bricht ezpw mit einer Fehlermeldung ab, statt sie zu benutzen.
- **Herkunft des Pakets:** Neue Versionen veröffentlicht ausschließlich der Workflow [publish.yml](.github/workflows/publish.yml) per [Trusted Publishing](https://docs.pypi.org/trusted-publishers/), ohne API-Token. PyPI zeigt zu jeder Datei eine Attestation, die belegt, aus welchem Commit dieses Repos sie gebaut wurde.

## Entwicklung

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -e .
python -m unittest discover -s tests
```

Neue Version veröffentlichen: `__version__` in `src/ezpw/__init__.py` erhöhen, mergen und auf GitHub ein Release mit dem passenden Tag erstellen (z. B. `v2.1.0`). Den Rest erledigt die GitHub Action.

## Lizenz

Der Code steht unter der MIT-Lizenz.

Die Wortliste stammt aus [dys2p/wordlists-de](https://github.com/dys2p/wordlists-de) und wird unter CC0 genutzt, siehe [WORTLISTE_LIZENZ.txt](src/ezpw/WORTLISTE_LIZENZ.txt).
