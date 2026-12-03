# Ticket-Review F3, Iteration 1

Ergebnis: OK

## Matrix
| AK | Test | Prüft wirklich? | Code | Erfüllt? |
| --- | --- | --- | --- | --- |
| AK1 unabhängig eingepasst | tests/test_rendering.py::test_top_and_bottom_are_fitted_independently | Ja: Top-Größe < 40, Bottom 40, und die untere Bildhälfte ist pixelgleich mit einem Render nur mit Bottom text; eine gemeinsame Größe würde scheitern | src/meme_generator/rendering.py:35-43 (`fit_text` je Teil), :65-68 | Ja |
| AK2 Start bei 1/10 H | tests/test_fitting.py::test_short_text_starts_at_a_tenth_of_the_height | Ja: Größe 40 bzw. 100 exakt, eine Zeile | src/meme_generator/fitting.py:36-37, :181 (`high = initial_font_size`) | Ja |
| AK3 Umbruch an Wortgrenzen, 90 % Breite | tests/test_fitting.py::test_long_text_wraps_at_word_boundaries_within_90_percent; tests/test_rendering.py::test_long_top_text_stays_inside_width_and_top_quarter; e2e/test_long_captions.py::test_150_characters_stay_inside_400x400 | Ja: Zeilenbreite inkl. Kontur ≤ 360, mehr als eine Zeile, nur ganze Wörter; gezeichnete Pixel in [19, 381]; über HTTP Ränder unverändert | fitting.py:85-123 (`wrap`), :52-53, :60-62 | Ja |
| AK4 verkleinern solange Block > 1/4 | tests/test_fitting.py::test_long_text_shrinks_only_as_far_as_needed; tests/test_rendering.py::test_long_top_text_stays_inside_width_and_top_quarter, ::test_long_bottom_text_stays_inside_bottom_quarter | Ja: Block ≤ 100 und Größe+1 passt nicht; gezeichnete Pixel oben ≤ 100+margin+1, unten ≥ 400-100-margin-1 | fitting.py:146-165 (`_fit_at`), :178-191 (Binärsuche) | Ja |
| AK5 Untergrenze 1/30 H, min. 14 | tests/test_fitting.py::test_min_font_size_is_a_thirtieth_but_at_least_14 | Ja (Formelwerte); Suchuntergrenze indirekt über T5 | fitting.py:40-41, :181 | Ja |
| AK6 422 + Meldung auf der Seite | tests/test_fitting.py::test_text_that_does_not_fit_at_the_minimum_is_none; tests/test_rendering.py::test_caption_too_long_is_raised_before_drawing; tests/test_app.py::test_top_text_too_long_is_422, ::test_bottom_text_too_long_names_bottom_text, ::test_both_texts_too_long_names_both; e2e/test_long_captions.py::test_caption_that_cannot_fit_is_422; e2e/test_meme_page.py::test_caption_too_long_shows_the_message | Ja: Status, exaktes Schlüsselset, Code und Meldungstext; Browser-Test prüft Alert mit „Error 422“ und Meldung, kein Meme-Bild | app.py:20-33, :88-91; rendering.py:44-45 | Ja |
| AK7 nie abschneiden, auch überlange Wörter | tests/test_fitting.py::test_overlong_word_is_split_without_losing_characters, ::test_no_word_is_lost, ::test_word_is_shrunk_rather_than_split_when_possible | Ja: Join der Zeilen == Originaltext, Wortliste identisch | fitting.py:65-82 (`_split_word`, None statt Kürzen), :168-174 | Ja |
| AK8 Prüffall 150 Zeichen / 400×400 | tests/test_app.py::test_150_characters_on_400x400_is_a_meme; e2e/test_long_captions.py::test_150_characters_stay_inside_400x400; e2e/test_meme_page.py::test_150_characters_on_400x400_show_meme | Ja: 200, JPEG 400×400, Grenzen über HTTP, Anzeige im Browser | wie AK3/AK4 | Ja (17 px, 4 Zeilen; Beleg 01 lesbar) |
| AK9 Prüffall Wort mit 60 Zeichen | tests/test_fitting.py::test_overlong_word_is_split_without_losing_characters; e2e/test_long_captions.py::test_word_of_60_characters_stays_inside_the_fixture | Ja: kein Zeichenverlust, Breite und Höhe in Grenzen; über HTTP Ränder unverändert | fitting.py:168-174, :65-82 | Ja (400×400: 2 Zeilen à 26 px; 800×600: 1 Zeile 26 px) |
| AK10 keine Regression | bestehende Tests in tests/ und e2e/ (unverändert bis auf optionale Parameter von `jpeg_bytes`) | Ja | rendering.py:47-68 | Ja: 32 passed |
| AK11 Fehlerformat, Lint, Typen | tests/test_app.py::test_top_text_too_long_is_422 (`set(body) == {"error","message"}`); ruff check, ruff format --check, pyright | Ja | app.py:36-37 (`_error`) | Ja: alle grün, pyright 0 Fehler |
| AK12 schnell, begrenzter Cache | tests/test_fitting.py::test_fitting_large_images_is_fast | Ja: passender und nicht passender Fall auf 1600×1600 je < 1 s | fitting.py:178-191 (Binärsuche), :137-143; fonts.py:11 (`lru_cache(maxsize=64)`) | Ja |

## Eigene Proben
- `uv run pytest tests e2e --output test-results/ticket-review`: 32 passed.
- Prüffall 1: `fit_text(TEXT_150, 400, 400)` → 17 px, 4 Zeilen an Wortgrenzen. Prüffall 2: `fit_text(WORD_60, 400, 400)` → 26 px, 2 Zeilen, Join == Wort.
- Rendern von 8 Texten (u. a. Kleinbuchstaben, Umlaute, „W“×60, Wort+Satz) auf 10 Bildgrößen (57×57 bis 1600×1600, Hoch- und Querformate), jeweils oben und unten: in keinem Fall Zeichenverlust, Größe immer in [min, initial], horizontal immer in 90 %. Einzige Abweichung: Bottom-Text mit Umlauten auf 1600×1600 reicht 1 px über H/4 + margin (oberste Ink-Zeile 1158 statt ≥ 1159) – innerhalb von „etwa 1/4“, kein Befund.
- Nicht passende Fälle liefern `None` bzw. 422, nie ein gekürztes Bild. Sehr kleine Bilder (57×57, „hello“) liefern 422; im Plan als gewollte Folge von AK6 begründet, deckt sich mit dem Ticket.
- Belege `docs/evidence/F3/01–07` angesehen: Text lesbar, innerhalb der Grenzen, Wort ohne Bindestrich vollständig getrennt, kurze Texte wie bisher, Seite zeigt „Error 422: Top text is too long …“.

## Plan gegen Ticket
Keine Widersprüche. „Erst verkleinern, dann an Zeichengrenzen trennen“, Messung der Blockhöhe ab dem Anker und 422 für sehr kleine Bilder bleiben innerhalb der „etwa“-Vorgaben und der Regel „nie abschneiden“.

## Befunde
Keine.
