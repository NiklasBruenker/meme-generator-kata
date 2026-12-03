# Ticket-Review F3, Iteration 2

Ergebnis: OK

## Matrix
| AK | Test | Prüft wirklich? | Code | Erfüllt? |
| --- | --- | --- | --- | --- |
| AK1 unabhängig eingepasst | tests/test_rendering.py::test_top_and_bottom_are_fitted_independently | Ja: Top < 40, Bottom 40, untere Hälfte pixelgleich mit einem Render nur mit Bottom text | src/meme_generator/rendering.py:36-45 (`fit_text` je Teil) | Ja |
| AK2 Start bei 1/10 H | tests/test_fitting.py::test_short_text_starts_at_a_tenth_of_the_height | Ja: 40 bzw. 100 exakt, eine Zeile | src/meme_generator/fitting.py:36-37, :207 | Ja |
| AK3 Umbruch an Wortgrenzen, 90 % | tests/test_fitting.py::test_long_text_wraps_at_word_boundaries_within_90_percent; tests/test_rendering.py::test_long_top_text_stays_inside_width_and_top_quarter; e2e/test_long_captions.py::test_150_characters_stay_inside_400x400 | Ja: Breite inkl. Kontur ≤ 360, mehrere Zeilen, nur ganze Wörter; gezeichnete Pixel in den Grenzen | fitting.py:52-53, :65-72 (`_fits`), :105-146 (`wrap`) | Ja |
| AK4 verkleinern solange Block > 1/4 | tests/test_fitting.py::test_long_text_shrinks_only_as_far_as_needed; tests/test_rendering.py::test_long_top_text_stays_inside_width_and_top_quarter, ::test_long_bottom_text_stays_inside_bottom_quarter | Ja: Block ≤ 100 und Größe+1 passt nicht | fitting.py:176-193 (`_fit_at`), :205-217 (Binärsuche) | Ja |
| AK5 Untergrenze 1/30 H, min. 14 | tests/test_fitting.py::test_min_font_size_is_a_thirtieth_but_at_least_14 (+ indirekt test_text_that_does_not_fit_at_the_minimum_is_none) | Ja | fitting.py:40-41, :207 | Ja |
| AK6 422 + Meldung auf der Seite | tests/test_app.py::test_top_text_too_long_is_422, ::test_bottom_text_too_long_names_bottom_text, ::test_both_texts_too_long_names_both; tests/test_rendering.py::test_caption_too_long_is_raised_before_drawing; e2e/test_long_captions.py::test_caption_that_cannot_fit_is_422; e2e/test_meme_page.py::test_caption_too_long_shows_the_message | Ja: Status, Schlüsselset, Code, Meldungstext; Browser zeigt Alert „Error 422 …“, kein Meme | app.py:20-33, :88-91; rendering.py:44-45 | Ja |
| AK7 nie abschneiden, auch überlange Wörter | tests/test_fitting.py::test_overlong_word_is_split_without_losing_characters, ::test_no_word_is_lost, ::test_word_is_shrunk_rather_than_split_when_possible | Ja: Join der Zeilen == Originaltext | fitting.py:75-102 (`_split_word`, None statt Kürzen), :196-202 | Ja |
| AK8 Prüffall 150 Zeichen / 400×400 | tests/test_app.py::test_150_characters_on_400x400_is_a_meme; e2e/test_long_captions.py::test_150_characters_stay_inside_400x400; e2e/test_meme_page.py::test_150_characters_on_400x400_show_meme | Ja | wie AK3/AK4 | Ja (17 px, 4 Zeilen; Beleg 01 lesbar) |
| AK9 Prüffall Wort mit 60 Zeichen | tests/test_fitting.py::test_overlong_word_is_split_without_losing_characters; e2e/test_long_captions.py::test_word_of_60_characters_stays_inside_the_fixture | Ja | fitting.py:75-102, :196-202 | Ja (400×400: 26 px, 2 Zeilen; 800×600: 26 px, 1 Zeile) |
| AK10 keine Regression | bestehende Tests in tests/ und e2e/ | Ja | rendering.py:47-68 | Ja: 33 passed |
| AK11 Fehlerformat, Lint, Typen | tests/test_app.py::test_top_text_too_long_is_422 | Ja | app.py:36-37 (`_error`) | Ja (laut Plan ruff/pyright grün; Format selbst per TestClient bestätigt) |
| AK12 schnell, begrenzter Cache | tests/test_fitting.py::test_fitting_large_images_is_fast, ::test_long_word_without_spaces_is_rejected_fast | Ja: 1600×1600 passend/nicht passend und 3000/30 000 Zeichen ohne Leerzeichen je < 3 s (vor dem Fix laut Plan 9,4 s, also rot) | fitting.py:65-72 (Zeichengrenze), :97-98 (`max_pieces`), :136-137, :205-217; fonts.py:11 (`lru_cache(maxsize=64)`) | Ja |

## Eigene Proben
- `uv run pytest tests e2e --output test-results/ticket-review`: 33 passed.
- Prüffälle: `fit_text(TEXT_150, 400, 400)` → 17 px, 4 Zeilen an Wortgrenzen; `fit_text(WORD_60, 400, 400)` → 26 px, 2 Zeilen, Join == Wort. Ergebnisse identisch zu Iteration 1, daher Belege weiterhin gültig.
- Iteration-2-Änderung (`_fits` mit Zeichengrenze `max_width // 2`): Annahme nachgemessen, schmalste Zeichen (`I . ' , : ! |` und Leerzeichen) haben bei 14 px 3,01 px Vorschub. Grenzfälle `"." * 190`, `"I" * 150`, `". " * 95` auf 400×400 passen weiterhin (24–25 px, 3 Zeilen). Die Grenze führt höchstens zu früherem Umbruch, nie zu Abschneiden.
- `fit_text("A" * n, 400, 400)` für n = 3000 / 30 000 / 300 000: jeweils None in ~0,5 s. `POST /memes` mit 30 000 × „A“ auf 400×400 → 422 `caption_too_long` in 0,57 s.
- Belege 01, 03, 07 angesehen: lesbar, innerhalb der Grenzen, Wort vollständig ohne Bindestrich getrennt, Seite zeigt „Error 422: Top text is too long …“.

## Plan gegen Ticket
Keine Widersprüche. Die Iteration-2-Entscheidungen (Zeichengrenze pro Zeile, Abbruch bei zu vielen Stücken) ändern nur die Laufzeit, nicht das Verhalten für sichtbare Zeichen.

## Befunde
Keine.
