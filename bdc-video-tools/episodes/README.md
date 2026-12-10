# Pliki opublikowanych odcinków

Plany rolek (`clipN.py`), plansze i `episode.py` z odcinków, których rolki są już opublikowane: wzorce i materiał
do biblioteki plansz. Odcinek trafia tu dopiero po publikacji ostatniej rolki (repo jest publiczne).

- `049/boards.py` — plansze whiteboard (bytebytego-whiteboard) do 7 rolek #49. Funkcje `boardN(T)` zwracają
  `board(t, w, h)`; korzystają z `styles.wb_box`, `wb_arrow`, `wb_header` i scen z `scenes.py`.

Żeby użyć pliku w nowym odcinku: skopiuj go do `$BDC_EPDIR` (jest na `PYTHONPATH`) i importuj w `clipN.py`.
