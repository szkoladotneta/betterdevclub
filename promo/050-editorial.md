# Better Dev Club #50 — pakiet redakcyjny

**Status:** szkic; robocza premiera 10 grudnia 2026. Eksport Riverside ma **49:59,958** (`ffprobe`; **50:00** po zaokrągleniu). Rozdziały i propozycje Shorts są na technicznie dopasowanej osi tej rewizji. ASR eksportu niedostępny (404), więc podstawą jest ASR sesji, skorygowany o przesunięcia ścieżek osobno dla prowadzących. Nie weryfikowano odsłuchem. Surowy ASR pozostaje poza repozytorium.

## Tytuł i obietnica

**Rekomendacja:** Czy agent AI potrzebuje tylu instrukcji? Test na naszych rolkach | Better Dev Club #50

- Siedem rolek z czterech zdań. Gdzie agent AI poszedł na skróty? | Better Dev Club #50
- Jak montujemy rolki z AI i po co nam jeszcze skille? | Better Dev Club #50

W #48 kontekst i `AGENTS.md` pojawiły się przy pracy nad kodem i architekturą.[5] Tu nowością jest własny, nieprogramistyczny przypadek: gotowy skill kontra krótki opis pracy montażowej. Dla widza, który automatyzuje powtarzalne zadanie: przykład, dlaczego warto mierzyć koszt dopiero razem z jakością i czasem poprawek.

## Teksty na miniaturę

1–3: konkretne haki z nagrania. 4–5: wspólny motyw. **Rekomendacja: 1** — tytuł stawia pytanie o instrukcje, miniatura pokazuje konkretny wynik. „Cztery zdania” to określenie użyte przez Kajetana w rozmowie, nie odtworzony prompt.

```text
---
4 ZDANIA
7 ROLEK 🎬
BEZ SKILLA
---
7 ROLEK 🎬
ALE KADR
DO POPRAWKI
---
JEDNO NARZĘDZIE
BASH 💻
I CO DALEJ?
---
KRÓTSZY PROMPT
WIĘCEJ POPRAWEK? 🤔
POLICZMY TO
---
AGENT MONTUJE 🎬
KTO PILNUJE
JAKOŚCI?
---
```

## Promocja

**Post:** Kilka zdań zamiast całej instrukcji montażu. Freehand zrobił siedem rolek i dorobił wspólny podgląd HTML, ale gorzej sobie poradził z kadrowaniem. W #50 pokazujemy, co wyszło w naszej próbie i jak sprawdzilibyśmy, czy tańszy przebieg nie oznacza po prostu więcej ręcznych poprawek.

**Przypięty komentarz:** Gdybyś miał skrócić jedną instrukcję dla swojego agenta o połowę, które wymaganie zostawisz za wszelką cenę? U nas pierwszym kandydatem jest kadrowanie.

## Dwa Shorts do odsłuchu

1. **Siedem rolek i bonus, o który nikt nie prosił.** Kajetan, **23:35.90–23:49.99**: od „Wygenerował mi siedem rolek” do „na jednej stronie odpalić wszystkie rolki”. Opcjonalne rozwinięcie w oryginalnej kolejności: **24:20.34–24:33.90** — od „Faktycznie w tej rolce można by było zrobić trochę dłużej” do „to można by wyciąć”. Jeśli użyć drugiego zakresu, potrzebne jest krótkie dopowiedzenie ekranem, że to odpowiedź agenta na pytanie o długość. Wersja łączona ok. 28 s; bez materiału z drugiego zakresu puentą jest wspólny podgląd. Nie sugerować, że filmy zostały opublikowane.
2. **Krótki prompt dał rolkę. Ale zobacz kadr.** Kajetan, **22:07.27–22:15.00**: od „Trzech, czterech zdaniach opisałem mu” do „żeby dopytywał” → **22:16.90–22:27.26**: „I zrobił prawie dokładnie to samo” do końca zdania o kadrowaniu. Wybrać demonstrację z dwóch rzeczywistych wyników, jeśli są dostępne. Bez nich nie podstawiać fikcyjnego porównania jako dowodu. Ok. 18 s; sprawdzić początek „w trzech” na odsłuchu.

## Co ustalono, co trzeba sprawdzić

- **10:12 i 13:18:** Freehand to harness, nie brak harnessu. Autorzy opisują ok. 200 słów instrukcji, jedno narzędzie Bash i brak wbudowanego sandboxa. Wyniki ich własnych benchmarków są czym innym niż pokazana tu próba montażu.[1][8][9]
- **Wersja `0.1.2`:** to wydanie przywołane w rozmowie, nie deklaracja najnowszej wersji.[13]
- **17:24–20:16:** odróżnić uwagę o pochodzeniu projektu i procesie dopuszczania narzędzi w pracy od niezweryfikowanej spekulacji o telemetrii. Nie używać tej spekulacji w opisie ani w Shorts.
- **23:26–25:37:** 7 rolek + 4 późniejsze regeneracje = 11 materiałów wygenerowanych w sesji; nie 11 różnych opublikowanych klipów. W nagraniu pada „prawie dwa razy mniej” i „koło 40% mniej”; bazę porównania, model, sposób liczenia i poprawki trzeba doprecyzować. Nie używać procentu na miniaturze ani jako wyniku benchmarku.
- **04:53–05:52, 29:32–32:52:** sprawdzić nazwy modeli w audio, zwłaszcza odpowiedź Piotrka w pierwszym fragmencie, liczbę przy Flashu i nazwę modelu wybranego w Freehandzie. Transkrypcja zachowuje niepewność prowadzących; brak numerów modeli w opisie jest celowy.
- **06:21, 25:37 i 40:06:** zapis nazw narzędzi oparty na dokumentacji Hermes Agent, FFmpeg i Qwen-Image.[2][6][3] Sprawdzić nieczytelną nazwę po wzmiance o subskrypcji, ucięte wtręty i dokładną treść anegdoty o przeglądarce. Nie rozszerzać jej w opis konfiguracji firmowej.
- **Przed publikacją:** odsłuchać granice rozdziałów i klipów oraz potwierdzić, że publikowany plik jest tą samą rewizją. Jeżeli eksport się zmieni, najpierw przeliczyć oś. Potwierdzić datę i uzupełnić linki dopiero przy osobno zleconej publikacji.

### Opcjonalny test po nagraniu — nieprzeprowadzony

To samo źródło, model, harness i budżet czasu. Zmienić tylko wejście: pełny skill kontra krótki opis. Trzy pary przebiegów, bez publikowania. Dwóch oceniających dostaje wyniki bez nazw wariantów: czy klip zachowuje sens, czy kadr nie ucina twarzy i czy napisy trafiają w wypowiedź? Porównać koszt i łączny czas (generowanie + poprawki) **na rolkę przyjętą do publikacji**. Krótki opis wygrywa tylko wtedy, gdy mniej kosztuje lub oszczędza czas bez spadku odsetka zaakceptowanych rolek.

## Sources

[1] https://github.com/microsoft/FreeHand — Freehand — repozytorium i opis bezpieczeństwa
[2] https://hermes-agent.nousresearch.com/docs — Hermes Agent — dokumentacja
[3] https://github.com/QwenLM/Qwen-Image — Qwen-Image — repozytorium
[5] https://betterdevclub.pl/episodes/episode-48 — Better Dev Club #48
[6] https://www.ffmpeg.org — FFmpeg
[8] https://microsoft.github.io/FreeHand — Freehand — strona projektu
[9] https://arxiv.org/abs/2612.02442 — Freehand — preprint
[13] https://github.com/microsoft/FreeHand/releases/tag/v0.1.2 — Freehand v0.1.2
