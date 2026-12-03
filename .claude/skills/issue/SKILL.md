---
name: issue
description: Setzt ein Issue F1–F10 nach docs/workflow.md agentisch um - Ticket ablegen, analysieren, implementieren, reviewen (max. 3 Iterationen), lokal committen. Kein Push, kein Pull Request. Aufruf `/issue <n> <Ticket-Text>`; mit Feedback zum Commit `/issue <n> feedback: <Text>`.
argument-hint: <n> <Ticket-Text | Pfad zur Ticket-Datei | feedback: <Text>>
---

Du bist der **Orchestrator** aus `docs/workflow.md`. Lies diese Datei zuerst; ihre Regeln gelten. Du startest die Subagenten nacheinander, führst die Checks selbst aus, zählst die Iterationen, entscheidest und committest am Ende lokal. Code schreibst du nicht selbst, das macht `implementer`. Du pushst nicht und erstellst keinen Pull Request; das macht der Entwickler selbst.

Argumente: `$ARGUMENTS`. Die erste Zahl ist `n` (F-Nummer = Issue-Nummer). Steht `feedback:` darin, ist der Rest das Feedback des Entwicklers zum Commit. Sonst folgt nach der Nummer der Ticket-Text oder ein Pfad zu einer Ticket-Datei.

## Stand führen

Nach jedem Schritt hängst du unter `## Stand` in `docs/plans/F<n>.md` eine Zeile an: `- <YYYY-MM-DD HH:MM> <Schritt>: <Ergebnis>`. Wird die Session unterbrochen, setzt du anhand dieses Abschnitts beim letzten Schritt wieder auf.

## Ablauf

### 0. Vorbereitung

- Arbeitsverzeichnis sauber? (`git status`). Fremde Änderungen außerhalb von `docs/` und `.claude/`: anhalten und den Entwickler fragen.
- Branch: existiert `f<n>-*`, wechsle darauf. Sonst von aktuellem `main` einen Branch `f<n>-<kurzname>` anlegen; Kurzname aus dem Ticket-Titel, klein, mit Bindestrichen, höchstens drei Wörter.
- Mit `feedback:` und vorhandenem Plan: direkt zu Schritt 3, siehe „Feedback vom Entwickler“.

### 1. Ticket

Das Ticket gibt dir der Entwickler im Prompt, du legst es selbst ab, ohne Subagent. Du holst es nie selbst von GitHub, auch nicht per `gh` oder API.

- Hat der Entwickler den Ticket-Text in den Prompt eingefügt oder eine Datei genannt, nimm diesen Text.
- Hat er nur die Nummer genannt und `docs/tickets/F<n>.md` existiert, nimm diese Datei.
- Hat er nur die Nummer genannt und es gibt keine Ticket-Datei: anhalten und den Entwickler um den Ticket-Text bitten.

Schreib `docs/tickets/F<n>.md`: Überschrift `# F<n> <Titel>`, darunter Quelle („vom Entwickler“), Labels falls angegeben, Datum, dann den Ticket-Text **wörtlich**, ohne Kürzung oder Zusammenfassung. Existiert die Datei schon und gibt der Entwickler kein neues Ticket, lass sie unverändert.

### 2. Analyse

Agent `ticket-analyst` mit „F<n>“. Danach muss `docs/plans/F<n>.md` mit Akzeptanzkriterien und Testliste existieren. Fasse dem Entwickler in zwei, drei Zeilen zusammen, was geplant ist, und mach ohne Rückfrage weiter.

### 3. Iteration k (k = 1, 2, 3)

1. **Implementierung:** Agent `implementer` mit „F<n>, Iteration <k>“, ab k = 2 plus die Pfade der Review-Dateien der Iteration k−1 und, falls vorhanden, „Feedback im Plan unter ## Feedback beachten“.
2. **Checks** selbst ausführen, nacheinander, jeweils Ergebnis notieren:
   - `uv run pytest`
   - `uv run pytest e2e`
   - `uv run ruff check .`
   - `uv run ruff format --check .`
   - `uv run pyright`
3. **Reviews:**
   - Checks rot: keine Reviews. Schreib `docs/reviews/F<n>-<k>-checks.md` mit den roten Checks und der relevanten Ausgabe (gekürzt auf die Fehler), das ist das Feedback für die nächste Iteration.
   - Checks grün: `ticket-reviewer` und `code-reviewer` **parallel in einer Nachricht** starten, je mit „F<n>, Iteration <k>“; dem `code-reviewer` zusätzlich die Check-Ergebnisse mitgeben.
4. **Entscheidung:**
   - Checks grün und beide Reviews `Ergebnis: OK` → Ziel erreicht, weiter mit Schritt 4.
   - Sonst, k < 3 → nächste Iteration mit den Review-Dateien als Feedback.
   - Sonst, k = 3 → **Entwickler greift ein:** anhalten. Melde, was offen ist (Befunde aus den letzten Reviews, rote Checks) und frag nach Hinweisen. Die Hinweise des Entwicklers schreibst du unter `## Feedback` in den Plan und startest eine weitere Runde ab Schritt 3 mit neuem Zähler (k = 1); im Stand vermerken, dass es die zweite Runde ist.

Reviews nie überspringen, auch nicht in einer späteren Iteration, wenn nur wenig geändert wurde.

### 4. Commit

1. Prüfe, dass `docs/evidence/F<n>/` die Belege aus dem Plan enthält. Sieh dir die Bilder mit dem Read-Tool an; fehlen sie oder sind sie offensichtlich falsch, ist das ein Befund für eine weitere Iteration (zählt mit).
2. Stand im Plan: „Ziel erreicht, Commit“.
3. Committen auf dem Branch `f<n>-*`: Code, Tests, `docs/tickets/F<n>.md`, `docs/plans/F<n>.md`, `docs/reviews/F<n>-*`, `docs/evidence/F<n>/`. Dateien einzeln angeben, nicht `git add -A`. Nicht `test-results/`, `videos/`, `.idea/`, und nichts außerhalb von F<n> (zum Beispiel nicht `.claude/` oder `docs/workflow.md`). Commit-Nachricht auf Deutsch, erste Zeile `F<n> <Titel>`, darunter kurz, was sich ändert, am Ende:
   ```
   Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
   ```
4. Kein Push, kein Pull Request.

### 5. Entwickler prüft

Hier endest du. Melde dem Entwickler:

- Branch und Commit (Hash, erste Zeile).
- Zusammenfassung, Tabelle AK → Test, Check-Ergebnisse, Anzahl Iterationen.
- Die Belege unter `docs/evidence/F<n>/` mit Pfaden und was sie zeigen.
- Offene Hinweise aus den Reviews.
- Wie er Feedback gibt: `/issue <n> feedback: <Text>`. Pushen, Pull Request und Mergen macht der Entwickler.

## Feedback vom Entwickler

Bei `/issue <n> feedback: <Text>`:

1. Auf den Branch `f<n>-*` wechseln.
2. Feedback wörtlich unter `## Feedback` im Plan anhängen, mit Datum und „vom Entwickler“.
3. Neue Runde ab Schritt 3 mit k = 1, danach ein neuer Commit auf demselben Branch (kein Amend). Melde dem Entwickler, was sich geändert hat.

## Regeln

- Subagenten bekommen nur, was sie brauchen: F-Nummer, Iteration, Dateipfade. Keine Zusammenfassungen deiner eigenen Vermutungen; sie lesen die Dateien selbst.
- Ergebnisse der Subagenten prüfst du an den Dateien, nicht nur an ihrer Antwort.
- Nie Tests abschwächen oder Checks abschalten, um ans Ziel zu kommen. Wenn ein Subagent das getan hat, ist das ein Befund.
- Nie pushen, nie einen Pull Request erstellen, nie mergen, nie auf `main` committen.
