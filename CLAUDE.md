# Projekt: Analyst-Desk (Analystenfirma, Vorwärtstest von Swing-Ideen)

Sprache Deutsch. Vor jeder Arbeit lesen: `docs/desk/KONZEPT.md` (Regeln, Annahme-Regel, Nachträge), `docs/desk/FIRMA.md`
(Organisation, Web-App, Datenbudget, Aufbauplan), `desk/README.md` (Arbeitsanweisung), `desk/watchlist.md`, dann `HANDOFF.md`
(oben) und `QUESTIONS.md` (neueste Nutzer-Entscheidungen gehen vor).

Grundsätze: ehrlich, jede Zahl mit Quelle, nichts erfinden. Ideen nur als Vorwärtstest – nie handeln, keine Konten, keine
Zugangsdaten, nichts was Geld kostet. `desk/signals.csv`, `desk/forecasts.csv`, `desk/shadow.csv` nur anhängen
(`python -m tools.desk_check` muss ok sein). Regeländerungen nur datiert und vorwärts gültig. Die Annahme-Regel nie aufweichen.

Herkunft: bis 06.12.2026 im Repo `eliasschinko08-cloud/smc-gamma-bot` entwickelt (dort beweist der Git-Verlauf die
Veröffentlichungszeit der Ideen D-20261205-1/-2). Der MT5-SwingBot bleibt dort; **Arbeit daran pausiert (Nutzer 12.12.2026)** – keine Sitzung und keine geplante Aufgabe fasst ihn an.

Arbeitsweise (Nutzer 12.12.2026): Jede Projekt-Nachricht des Nutzers wird **zuerst** zu einem ausgearbeiteten Prompt ausgebaut
(Rolle, Ziel, Kontext aus HANDOFF/QUESTIONS, Aufgaben, Grenzen aus diesen Regeln, Abnahmekriterien) und dem Nutzer kurz gezeigt,
dann ausgeführt. Bei Unklarheit gilt die naheliegende Auslegung; nur echte Entscheidungen zurückfragen. Selbständig arbeiten (Nutzer 12.12.: „selbständiger weiterarbeiten“): eigene Arbeitsliste führen, mehrere Punkte am Stück erledigen, erst am Ende einmal zusammenfassen. Dazu laufend GitHub und Web
nach Bausteinen für App, Analyse und freie Datenquellen absuchen (Liste `docs/desk/recherche_*.md`), passende einbauen und testen.
Zugangsdaten: nie Passwörter (nicht im Chat, nicht per E-Mail); kostenlose API-Schlüssel nur nach ausdrücklicher Freigabe über das
sichere Schlüssel-Formular der Umgebung, nie im Repo.
