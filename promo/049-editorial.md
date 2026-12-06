# Better Dev Club #49 — pakiet redakcyjny

**Status:** szkic. Robocza premiera: 3 grudnia 2026. **41:59** to długość od pierwszego do ostatniego słowa w ASR Riverside, nie długość gotowego filmu. W momencie sprawdzenia projekt #49 nie miał gotowego eksportu z plikiem w Riverside. Rozdziały i zakresy klipów odnoszą się do sesji z przesunięciem o **1,755 s** względem surowych znaczników ASR. Nie są gotowe do wklejenia po montażu.

## Opakowanie

**Tytuł rekomendowany:** Jak rozpoznać dobrego programistę, gdy każdy ma AI? | Better Dev Club #49

Alternatywy:
- Endpoint zwolnił. Jak dobre pytanie rekrutacyjne obnaża zły klucz | Better Dev Club #49
- Czy kandydat może używać AI na rozmowie technicznej? | Better Dev Club #49

Po #47 o tym, czego się uczyć,[1] i #48 o granicach roli architekta,[2] tutaj dostajemy dwa konkretne pytania, którymi prowadzący sprawdzają rozumowanie: diagnozę wolnego endpointu i zastosowanie zasady segregacji interfejsów poza kodem. Dla prowadzącego rekrutację: pomysł, za co dawać punkty zamiast odhaczać odpowiedź. Dla kandydata: przykład, jak pokazać tok myślenia zamiast zgadywać oczekiwane hasło.

## Teksty miniatur

Warianty 1–3 to konkretne sceny i pytania z odcinka; 4–5 to wspólny motyw. Rekomendacja: **1** — dopowiada scenę, której nie ma w głównym tytule.

```text
---
ENDPOINT
ZWOLNIŁ 🐌
CO ROBISZ?
---
W KLUCZU
BYŁ INDEKS 🛑
NIE ZDAŁEŚ?
---
AI 🤖
NA ROZMOWIE
WOLNO?
---
DOBRY KANDYDAT
ZŁY KLUCZ
I CO TERAZ? 🛑
---
ZNASZ DEFINICJĘ
ALE CZY
UMIESZ MYŚLEĆ? 🤔
---
```

## Tekst do opisu i promocji

Opis i 11 rozdziałów: wpis #49 w `episodes.json`.

**Krótki post:** Endpoint zwolnił. Kandydat pyta: czy tylko pod obciążeniem? Prowadzisz rozmowę — dajesz mu punkt, czy czekasz na hasło „dodać indeks”? W #49 pokazujemy, jak drążymy odpowiedzi kandydatów i kiedy pozwolenie na AI coś zmienia. Za jakie pytanie pomocnicze Ty dałbyś punkt?

**Przypięty komentarz:** Endpoint zwolnił. Zanim zaproponujesz naprawę, jakie dwa pytania zadasz? Co musiałoby się okazać, żebyś zmienił pierwszą hipotezę?

## Dwa Shorts z nagrania (do odsłuchu)

1. **„Endpoint zwolnił. Co robisz?”** Piotrek, **09:17.05–09:22.55** — „przychodzi szef i mówi ci, że wolno ci działa endpoint. Co robisz?” → **09:33.85–09:55.64**, od „Bardzo szybko ludzie dochodzą do tego” do „potrafimy wejść w indeksy” → **10:40.10–10:47.27**, od „Bo wszyscy mówią, że dodać indeks” do „dlaczego nie dokładamy indeksu wszędzie?”. Puenta zmienia pytanie z „czy znasz hasło?” na „czy rozumiesz koszt rozwiązania?”. Zakresy roboczo ok. 35 s łącznie, bez CTA. Jeśli łączenie powtarza słowo „indeksy” bez naturalnej pauzy, przytnij końcówkę drugiego zakresu na odsłuchu.
2. **„Pytanie o SOLID, ale nie o definicję”** Kajetan, **14:33.35–14:37.14** — „Moim ulubionym pytaniem jest pytanie o solid.” → **17:34.43–17:51.78** — „Dobrze, puenta jest taka” do „wcale nie musi odnosić się do kodu.” → **18:25.13–18:49.50**, przykład mikroserwisu jako interfejsu i puenta o tym, żeby „te trybiki zaczęły działać”. Ok. 46 s. Piotrek wchodzi pod zdanie Kajetana w okolicy **17:44.88** i **17:49.91**, a pierwsze słowo zakresu z puentą nakłada się na koniec jego poprzedniej wypowiedzi. Sprawdź osobne ścieżki; nie zastępuj rzeczywistej reakcji inną. Jeśli nie da się czytelnie ułożyć dźwięku bez zmiany sensu, wybierz klip 1.

## Do odsłuchu przed premierą

- **00:18** — ASR zniekształca zdanie o HR i kluczu. Zapis roboczy odtwarza sens żartu, nie jest zatwierdzonym cytatem.
- **06:29–08:41** — osobista relacja o nagrywaniu rozmów i zasadach firmy, nie porada prawna ani standard branży. Potwierdzić dokładne brzmienie i decyzję, czy fragment zostaje w montażu.
- **16:41–17:15** — nieczytelny wtręt Piotrka o C#; sprawdzić w audio. Wspomnienie o kolejności powstania SOLID i Javy zostaje w transkrypcji jako niepewna wypowiedź, bez powtarzania jej w opisie. Materiał Microsoft omawia treść zasady, nie rozstrzyga tej chronologii.[3]
- **22:18–23:23 i 23:52–25:08** — ASR zniekształca część nazw i zdań wokół HttpClienta i zadań domowych. Nazwę klasy i książki znormalizowano na podstawie dokumentacji i katalogu.[5][6] Odsłuchać niejasne nazwy firm i zdanie poprzedzające porównanie do zadania z polskiego.
- **25:40–27:45** — sprawdzić nieczytelną nazwę firmy przy historii o Allegro oraz sformułowanie wymagań zadania. Nie dopisywać nazwy z domysłu.
- **32:18 i 37:24** — liczby o napływie CV i deklarowanym udziale odrzuceń to relacje prowadzących z własnych procesów, nie statystyki rynku. Sprawdzić fragment o przejrzeniu pierwszych CV, gdzie ASR może gubić negację.
- Po eksporcie sprawdzić długość i początek, przesunąć rozdziały i odsłuchać w wybranych klipach pierwsze oraz ostatnie słowa i reakcje. Uzupełnić identyfikatory platform dopiero przy osobno zleconej publikacji.

## Sources

[1] https://betterdevclub.pl/episodes/episode-47 — Better Dev Club #47
[2] https://betterdevclub.pl/episodes/episode-48 — Better Dev Club #48
[3] https://learn.microsoft.com/en-us/archive/msdn-magazine/2014/may/csharp-best-practices-dangers-of-violating-solid-principles-in-csharp — Microsoft — SOLID w C#
[5] https://learn.microsoft.com/en-us/dotnet/fundamentals/networking/http/httpclient-guidelines — Microsoft — HttpClient w .NET
[6] https://openlibrary.org/works/OL2589587W.json — Open Library — rekord książki Niklausa Wirtha (JSON)
