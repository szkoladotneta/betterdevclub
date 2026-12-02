---
name: podcast-reels
description: "Tworzy pionowe rolki promocyjne (YouTube Shorts, TikTok, Instagram Reels 1080x1920) z pełnych nagrań wideo i transkrypcji podcastu Better Dev Club przy użyciu FFmpeg i Remotion. Używaj, gdy użytkownik prosi o wycięcie rolki, wybór dopaminkowych fragmentów z odcinka, wyrenderowanie shortsa w wybranym stylu (np. retro 8-bit, Duncan, Apple Glow, ByteByteGo, Fireship) lub porównanie stylów montażu."
---

# Better Dev Club — Generator Rolek (Shorts / TikTok / Reels)

Ten skill przeprowadza powtarzalny workflow od surowego nagrania Riverside (`1920x1080` split-screen) i transkrypcji `transcriptions/XXX.json` aż do gotowego pliku MP4 (`1080x1920`, `-14 LUFS`) gotowego do publikacji.

> **Zasada higieny repozytorium:** Projekt tymczasowy Remotion (wraz z `node_modules` i wyciętymi plikami `.mp4`) buduj w katalogu roboczym sesji albo w folderze tymczasowym poza git (np. `session-state/.../reel-studio/`), a gotowe pliki `.mp4` zapisuj w `C:\Users\<user>\Downloads\` (lub w lokalizacji wskazanej przez użytkownika). Nie commituj ciężkich plików wideo ani `node_modules` do repozytorium.

---

## Krok 1: Uzgodnij styl, zbierz wejście i wybierz fragment

1. **Zapytaj o styl przed montażem lub renderem**, chyba że użytkownik już wskazał styl dla tej rolki. Pokaż 2–3 pasujące opcje z [`styles/README.md`](styles/README.md), krótko wyjaśnij różnice i wskaż rekomendację. Nie wybieraj stylu za użytkownika: `retro-8bit-v2` możesz polecić, ale nie stosuj go bez potwierdzenia. Dopóki użytkownik nie wybierze stylu, możesz analizować transkrypcję i proponować fragmenty, ale nie zaczynaj montażu ani renderu, także próbnego.
2. Ustal:
   - numer odcinka i plik transkrypcji (`transcriptions/XXX.json`),
   - ścieżkę do pełnego nagrania wideo (`*.mp4`, układ Riverside 50/50: lewa połowa = Piotrek, prawa połowa = Kajetan).
3. Jeśli użytkownik nie wskazał konkretnego momentu, przeanalizuj transkrypcję i zaproponuj **3–4 najlepsze kandydatury** ocenione przez **5 filtrów dopaminkowych**:
   - **Hook zrozumiały w pierwszych 2 sekundach** — widz ma wiedzieć, o co chodzi i co jest stawką. Samo rozpoczęcie zdania w pierwszej klatce nie wystarcza. Jeśli kluczowe słowo pada za późno, zaproponuj krótszy autentyczny cytat, późniejszą ripostę jako cold open albo krótki tekst zdradzający stawkę od pierwszej klatki. Odróżnij tekst redakcyjny od cytatu i nie zmieniaj sensu wypowiedzi.
   - **Napięcie / zwrot akcji (pattern interrupt)** — absurd z branży IT, zderzenie oczekiwań z rzeczywistością, puenta albo riposta współprowadzącego.
   - **Gęstość i rytm (20–45s idealnie, max 60s)** — można i warto robić agresywne **jump-cuty** (wycinać pauzy, dygresje i „yyy/eee”), żeby utrzymać tempo.
   - **Relatable dla devów** — problem, który każdy programista zna z własnej firmy (konsulting, AI, legacy, estymacje, rekrutacja, architektura).
   - **Potencjał na komentarze** — widz chce dopisać własną historię lub się pokłócić w komentarzach.
4. Przed przejściem do montażu upewnij się, że użytkownik wybrał styl i fragment (lub potwierdził cięcia).

### Rozpisz rytm, zanim wybierzesz efekty

- Rozpisz odcinek po cięciach jako **hook → komplikacja → zwrot → puenta**. Dla każdego momentu podaj orientacyjny timestamp, co widz usłyszy i co obraz doda do wypowiedzi. Gdy wybrany fragment nie ma własnego zwrotu lub puenty, zaproponuj inne wejście w ten sam fragment, zamiast maskować problem efektami.
- Zbuduj 2 różne otwarcia w wybranym stylu, gdy najlepszy hook nie jest oczywisty; różnicuj kolejność materiału lub sposób pokazania stawki, nie kolor. Pokaż krótkie podglądy do wyboru przed renderem całej rolki. Pierwszą próbę oceń z dźwiękiem i bez: czy po 2 s wiadomo o czym jest rolka, a po 5–8 s zaszło coś, co zmienia sytuację? Jeśli nie, zmień wejście albo cięcie.
- Szybki montaż ma podbijać znaczenie: użyj zmiany planu, reakcji rozmówcy, ruchu grafiki albo akcentu dźwiękowego na konkretnym słowie, zmianie stawki lub ripoście. Nie dokładaj dekoracji dla samej częstotliwości. Zachowaj napisy dialogowe dla widzów bez dźwięku, ale nie powtarzaj tych samych zdań dodatkowo na planszach. Na puencie zostaw miejsce na reakcję; nie podkręcaj mimiki przez losowe sklejanie.

---

## Krok 2: Wytnij wideo (FFmpeg) i przygotuj napisy słowo-po-słowie

### Wycięcie pojedynczego fragmentu
```powershell
ffmpeg -y -ss <START_SEC> -i "<SOURCE_MP4>" -t <DURATION_SEC> -c:v libx264 -crf 18 -preset fast -c:a aac -b:a 192k clip.mp4
```

### Agresywne jump-cuty (łączenie kilku zwartych odcinków w jeden dynamiczny klip)
```powershell
ffmpeg -y -i "<SOURCE_MP4>" -filter_complex "
  [0:v]trim=start=S1:end=E1,setpts=PTS-STARTPTS[v0];
  [0:a]atrim=start=S1:end=E1,asetpts=PTS-STARTPTS[a0];
  [0:v]trim=start=S2:end=E2,setpts=PTS-STARTPTS[v1];
  [0:a]atrim=start=S2:end=E2,asetpts=PTS-STARTPTS[a1];
  [v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]
" -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset fast -c:a aac -b:a 192k clip_tight.mp4
```

### Napisy (`captions.json`)
- Wyciągnij słowa z `transcriptions/XXX.json` (z dokładnymi timestampami `start`, `end`, `word`, `speaker`).
- Przy jump-cutach **przelicz (remapuj) timestampy** względem nowej osi czasu od `0.00s`.
- **Zawsze popraw błędy ASR** w napisach (polskie znaki, nazwy narzędzi: `Claude`, `Codex`, `GitHub`, `Kubernetes`, `Docker`, `TypeScript`, `.NET` itp.).
- Grupuj słowa w krótkie chunki **2–4 słowa** (`buildChunks` z `template/src/retroSprites.tsx`), żeby karaoke było czytelne i dynamiczne.

---

## Krok 3: Uzgodnij CTA przed renderem

Zanim uruchomisz pełny render, **zawsze uzgodnij tekst na planszę końcową CTA** (chyba że użytkownik już go podał lub zatwierdził standard odcinka).

Sprawdzony domyślny wariant dla stylu `retro-8bit-v2`:
- Badge: `GAME OVER? NIE!`
- Nagłówek: `BETTER DEV CLUB #<NUMER>`
- Podtytuł: `Pełna <CZAS>-min rozmowa czeka na kanale`
- Migający przycisk: `▶ BETTER DEV CLUB #<NUMER> ↓`

---

## Krok 4: Zbuduj kompozycję Remotion na bazie wybranego stylu

1. Skopiuj `template/` do roboczego katalogu renderowania i zainstaluj zależności (`npm install`), jeśli jeszcze nie istnieją.
2. Otwórz opis wybranego stylu w `styles/<nazwa-stylu>.md` oraz powiązany plik wzorcowy w `template/src/styles/`.
3. Dopasuj **sceny tematyczne na górnym ekranie** do tego, o czym faktycznie mówią prowadzący w wybranym fragmencie (nigdy nie zostawiaj placeholderów z poprzedniego odcinka!).
4. Zachowaj **sprawdzone kadrowanie Riverside 50/50** (dla layoutu 1/3 animacja `640px` + 2/3 mówca `1280px`):
   ```tsx
   // Źródło 1920x1080 split-screen (lewa = Piotrek, prawa = Kajetan)
   // Skala 2660x1496 gwarantuje brak szwu po lewej/prawej i brak czarnego paska na dole!
   <OffthreadVideo
     src={staticFile('clip_tight.mp4')}
     style={{
       position: 'absolute',
       top: 0,
       left: isPiotrek ? 0 : -1330,
       width: 2660,
       height: 1496,
       objectFit: 'cover',
       transform: `translate(${isPiotrek ? -125 : -125}px, ${isPiotrek ? -115 : -195}px)`,
     }}
   />
   ```
   - Pozycja napisów karaoke: `bottom: 135` (siedzą czysto na klatce/bluzie, nie zakrywają ust ani brody Piotrka ani twarzy Kajetana, a nadal są bezpiecznie nad paskiem UI YouTube Shorts / TikTok / Reels).
   - Elementy tła (np. chmurki `PixelCloud`) zawsze trzymaj w warstwie `zIndex: 0`, a karty z tekstem na `zIndex: 10`, żeby nic nie zasłaniało napisów.
   - W stylu retro pamiętaj o **wszystkich 3 maskotkach** (`PixelOctocat`, `PixelCodexBot`, `PixelClaudeBot`) — Better Dev Club nie jest „Claude-only”.

---

## Krok 5: Sprawdź rytm otwarcia i 3 klatki kontrolne przed pełnym renderem

Obejrzyj próbne otwarcie jako wideo, nie tylko klatki. Gdy styl i klip już wybrano, sprawdź też przejście do zwrotu i puenty z dźwiękiem. Kontrola klatek nie weryfikuje tempa, naturalności cięć ani tego, czy grafika pojawia się na właściwym słowie.

Zanim zmarnujesz 2–3 minuty na pełny render, wyrenderuj **3 kontrolne klatki PNG** (`remotion still`) i obejrzyj je wizualnie:
1. Klatka z **Piotrkiem** (sprawdź: napisy nie wchodzą na usta/brodę, górna scena czytelna).
2. Klatka z **Kajetanem** (sprawdź: brak pustej ściany nad głową, brak szwu z lewej, brak czarnego paska na dole, napisy pod brodą).
3. Klatka z **planszą końcową CTA** (sprawdź: tekst się mieści, brak obcięć).

```powershell
$chrome = "C:\Program Files\Google\Chrome\Application\chrome.exe"
npx remotion still <COMPOSITION_ID> preview_piotrek.png --frame=<F1> --browser-executable="$chrome" --log=error
npx remotion still <COMPOSITION_ID> preview_kajetan.png --frame=<F2> --browser-executable="$chrome" --log=error
npx remotion still <COMPOSITION_ID> preview_cta.png --frame=<F3> --browser-executable="$chrome" --log=error
```

Po sprawdzeniu usuń pliki `preview_*.png`.

---

## Krok 6: Render końcowy + OBOWIĄZKOWA normalizacja audio (`-14 LUFS`)

Remotion domyślnie nakłada `-3 dB` headroomu przy miksie audio, przez co surowy render brzmi za cicho na telefonie. **Zawsze** po renderze przepuść plik przez FFmpeg `loudnorm` do standardu Shorts/TikTok (`-14 LUFS`, true peak `-1.0 dBTP`):

```powershell
$chrome = "C:\Program Files\Google\Chrome\Application\chrome.exe"
npx remotion render <COMPOSITION_ID> raw_render.mp4 --browser-executable="$chrome" --concurrency=6 --crf=20 --log=error

ffmpeg -y -hide_banner -loglevel error -i raw_render.mp4 -c:v copy -af "loudnorm=I=-14:TP=-1.0:LRA=11" -c:a aac -b:a 192k "C:\Users\<user>\Downloads\<EP>-short-<NR>-<STYLE>.mp4"
```

---

## Dostępne style

Pełny katalog wszystkich przetestowanych stylów wraz z rekomendacjami znajdziesz w [`styles/README.md`](styles/README.md).
