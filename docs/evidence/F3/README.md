# Belege F3 Lange Captions

Erzeugt mit `render_caption` aus `src/meme_generator/` (01–05), der App per TestClient (06) und Playwright gegen einen lokalen Server (07). Bilder 01–03 und 06–07 mit Pillow erzeugt (Farbverlauf), 04–05 aus `e2e/fixtures/gradient-800x600.jpg`. TEXT_150 = „WENN DER KAFFEE KALT IST … REST VOM TAG OK MAL“ (150 Zeichen), WORD_60 = „DONAUDAMPFSCHIFFFAHRTSGESELLSCHAFTSKAPITAENSMUETZENHALTERUNG“ (60 Zeichen).

| Datei | Eingabe | Was man sehen soll |
| --- | --- | --- |
| `01-150-zeichen-400x400.jpg` | 400 × 400, Top text TEXT_150 | Prüffall 1: vier Zeilen an Wortgrenzen umbrochen, Schrift 17 px, alles im oberen Viertel und innerhalb 90 % der Breite, kein Wort fehlt |
| `02-150-zeichen-top-und-kurz-bottom-400x400.jpg` | 400 × 400, Top text TEXT_150, Bottom text `hello` | Unabhängiges Einpassen: oben klein (17 px), unten groß (40 px, 1/10 der Höhe) |
| `03-wort-60-zeichen-400x400.jpg` | 400 × 400, Top text WORD_60 | Prüffall 2: Wort an Zeichengrenze auf zwei Zeilen getrennt (26 px), alle 60 Zeichen vorhanden, kein Bindestrich |
| `04-wort-60-zeichen-fixture.jpg` | Fixture 800 × 600, Bottom text WORD_60 | Prüffall 2 auf dem Standardbild: passt verkleinert (26 px) in eine Zeile, ohne Trennung |
| `05-kurz-unveraendert-fixture.jpg` | Fixture 800 × 600, Top text `hello`, Bottom text `world` | Regression: kurze Texte wie bisher, 60 px, eine Zeile, gleiche Position |
| `06-422-300x120.json` | 300 × 120, Top text TEXT_150 | Antwort 422 `{"error": "caption_too_long", "message": "Top text is too long …"}` |
| `07-422-seite.png` | Seite, 300 × 120-JPEG, Top text TEXT_150 | Die Seite zeigt „Error 422: Top text is too long for this image …“ |
