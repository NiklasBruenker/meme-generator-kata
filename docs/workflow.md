# Workflow v1: Issues agentisch umsetzen

So wird ein Issue umgesetzt, vom Prompt bis zum lokalen Commit. Die Tickets sind ausreichend refined: Die Agenten arbeiten ohne Rückfragen, ein Mensch entscheidet erst am fertigen Commit oder wenn die Agenten nicht weiterkommen. Pushen, Pull Request und Merge macht der Entwickler selbst.

```mermaid
flowchart TD
    classDef human fill:#99FFCC,stroke:#047857,color:#000
    classDef agent fill:#CCFF99,stroke:#4d7c0f,color:#000
    classDef orch fill:#dbeafe,stroke:#1d4ed8,color:#000
    classDef term fill:#000,stroke:#ff0000,color:#fff

    START((Start)):::term
    PROMPT["Entwickler promptet die Hauptsession:<br/>Issue n umsetzen, gibt das Ticket mit"]:::human
    FETCH["Orchestrator legt das Ticket<br/>vom Entwickler ab<br/>→ docs/tickets/Fn.md"]:::orch
    PLAN["Subagent Analyse<br/>liest das Ticket, schätzt Implikationen ab,<br/>leitet Testliste aus den Akzeptanzkriterien ab<br/>→ docs/plans/Fn.md"]:::agent
    IMPL["Subagent Implementierung<br/>Tests zuerst, dann Code<br/>liest AGENTS.md, Ticket, Plan, Feedback"]:::agent
    CHECK{"Orchestrator: Checks grün?<br/>pytest · pytest e2e · ruff · pyright"}:::orch
    RT["Subagent Ticket-Review<br/>Akzeptanzkriterium ↔ Test ↔ Code"]:::agent
    RC["Subagent Code-Review<br/>Qualität, Regressionen,<br/>keine Bilder nach außen"]:::agent
    DEC{"Orchestrator<br/>Befunde?"}:::orch
    HELP["Entwickler greift ein"]:::human
    PR["Orchestrator committet lokal auf dem Branch<br/>mit Belegen: Prüffälle als Beispiel-Memes"]:::orch
    HREV{"Entwickler prüft<br/>den Commit"}:::human
    MERGE(("Entwickler pusht,<br/>Pull Request, Merge")):::term

    START --> PROMPT --> FETCH --> PLAN --> IMPL --> CHECK
    CHECK -- grün --> RT & RC
    CHECK -- rot --> DEC
    RT & RC --> DEC
    DEC -- "keine" --> PR
    DEC -- "Befunde, unter 3 Iterationen:<br/>Feedback zurück" --> IMPL
    DEC -- "Ziel in 3 Iterationen<br/>nicht erreicht" --> HELP
    HELP -- "Hinweise" --> IMPL
    PR --> HREV
    HREV -- "nicht in Ordnung:<br/>Feedback zurück" --> IMPL
    HREV -- "in Ordnung" --> MERGE
```

Grün: Mensch. Hellgrün: Subagent. Blau: Orchestrator, das ist die Hauptsession, die der Entwickler promptet.

## Rollen

- **Orchestrator (Hauptsession):** Startet alle Subagenten nacheinander, denn Subagenten können keine weiteren Subagenten starten. Führt die Checks selbst aus, zählt die Iterationen, entscheidet nach dem Review und committet lokal. Pusht nicht und erstellt keinen Pull Request. Schreibt den Stand nach jedem Schritt unter `## Stand` in `docs/plans/Fn.md`.
- **Subagenten:** Jeder startet mit frischem Kontext und bekommt nur die Dateien, die er braucht. Was er herausfindet, schreibt er in eine Datei, nicht nur in seine Antwort.
- **Entwickler:** Startet das Issue und gibt dabei das Ticket mit, prüft den Commit, pusht, erstellt den Pull Request und merged, hilft, wenn die Agenten in drei Iterationen nicht ans Ziel kommen.

## Dateien als Gedächtnis

| Datei | Inhalt | Schreibt |
| --- | --- | --- |
| `AGENTS.md` | Aufbau, Befehle, Regeln des Projekts | Mensch |
| `docs/workflow.md` | Dieser Prozess | Mensch |
| `docs/tickets/Fn.md` | Das Ticket, wörtlich wie vom Entwickler gegeben | Orchestrator |
| `docs/plans/Fn.md` | Implikationen, Testliste, Entscheidungen, Feedback, Stand | Subagent Analyse, Orchestrator, Subagent Implementierung (nur Stand) |
| `docs/reviews/Fn-k-ticket.md`, `Fn-k-code.md`, `Fn-k-checks.md` | Befunde der Iteration k | Subagenten Review, Orchestrator (Checks) |
| `docs/evidence/Fn/` | Beispiel-Memes als Belege für den Entwickler | Subagent Implementierung |

## Umsetzung in Claude Code

| Rolle | Datei | Aufruf |
| --- | --- | --- |
| Orchestrator | `.claude/skills/issue/SKILL.md` | `/issue <n> <Ticket-Text>`, Feedback zum Commit: `/issue <n> feedback: <Text>` |
| Subagent Analyse | `.claude/agents/ticket-analyst.md` | vom Orchestrator |
| Subagent Implementierung | `.claude/agents/implementer.md` | vom Orchestrator |
| Subagent Ticket-Review | `.claude/agents/ticket-reviewer.md` | vom Orchestrator, parallel zum Code-Review |
| Subagent Code-Review | `.claude/agents/code-reviewer.md` | vom Orchestrator, parallel zum Ticket-Review |

## Regeln

- **Iterationen:** Eine Iteration ist ein Durchlauf von der Implementierung bis zur Entscheidung des Orchestrators. Nach drei Iterationen ohne Ziel hört der Orchestrator auf und fragt den Entwickler.
- **Ziel erreicht:** Alle Checks grün, beide Reviews ohne Befunde.
- **Bilder bleiben im System:** keine externen Bild-, Meme- oder Font-Dienste. Viele Bilder der Agentur sind nur für die eigenen Kanäle lizenziert. Zum Testen nur Bilder aus `e2e/fixtures/` oder mit Pillow erzeugte.
- **Keine Regressionen:** Die gesamte Test-Suite muss grün sein, nicht nur die neuen Tests. Die Agentur ist auf den Dienst angewiesen.
- **Fehler der API** haben das bestehende Format `{"error": "…", "message": "…"}`.
- **Belege im Commit:** Die Prüffälle aus dem Ticket als Bilder unter `docs/evidence/Fn/`, damit der Entwickler auch beurteilen kann, was Tests nicht zeigen, zum Beispiel die Lesbarkeit.
- **Ticket:** kommt immer vom Entwickler. Die Agenten holen keine Issues von GitHub.
- **Git:** Jedes Issue auf einem eigenen Branch `fn-<kurzname>`, ein lokaler Commit je Runde. Kein Push, kein Pull Request durch die Agenten.
