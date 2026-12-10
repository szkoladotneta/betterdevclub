# Reguły montażu Better Dev Club

Krótkie, aktualne reguły dla każdego zadania. Każda wzięła się z konkretnego błędu (odcinek w nawiasie).
**Zasada nadrzędna:** po każdej poprawce od Kajetana albo Piotrka popraw tu regułę albo kod, w tym samym PR co odcinek.
Historia odcinków (co wyszło, jakie fragmenty, zapas) nie trafia tutaj, tylko do notatek projektu.

## Punkty akceptacji (3)
1. **Plan:** wybrane fragmenty + mapa beatów każdej rolki + styl (pytanie o styl zadaj na starcie, zanim skończy się ASR).
   Przy pełnym odcinku: lista `KEY`, przebitki (`INSERTS`) i cięcia treści (`MUTES`, `BLEEPS`).
2. **Stopklatki:** jedna plansza na rolkę: każda zmiana grafiki na prawdziwej klatce + zdanie, które wtedy pada
   (`STILLS=... render.py clipN`). Przy odcinku: klatki z przebitek i kilka ujęć z KEY.
3. **Gotowe pliki:** mp4 + okładki + opisy, lista „do odsłuchu”.

Wszystko pomiędzy (synchronizacja, ASR, cięcia, audio, render) idzie bez pytania.

## 0. Ingest: źródła, układ, kto jest kto
- Oficjalna transkrypcja: `transcriptions/0NN.json` (świeży odcinek bywa tylko na gałęzi `prep/episode-NN`, tam też
  `promo/0NN-editorial.md` z propozycjami Shorts). Gdy klon zawiedzie: WebFetch surowego pliku z raw.githubusercontent.com,
  proś o konkretne fragmenty dosłownie. To też zapis automatyczny: drugie źródło, nie wyrocznia.
- **Najpierw zestaw klatek (contact sheet), potem mapowanie.** Strona kadru ≠ osoba: #45 miał K po lewej, #48–#50 K po prawej.
  Piotrek = duża broda i okulary, regał z książkami; Kajetan = bez brody, słuchawki nauszne, jasny pokój, białe drzwi (#48).
- Eksport „final” Riverside bywa dynamiczny (split ↔ pełny kadr jednej osoby, #49). Reguła luminancji z #49
  dała dla #45 „pełny kadr Piotrka” przez cały odcinek, więc progi sprawdzaj na zestawie klatek.
- Gdy są osobne ścieżki (`riverside_<osoba>_raw-video-cfr_…`), pracuj na nich (#50): kto mówi = energia ścieżek (`spk.py`),
  `trk='K'|'P'` wycina wtrącenia drugiej osoby. Okna: `reels/cutwin.sh` (syntetyczny split 50/50).
- **Kajetan w eksporcie jest opóźniony o 2 klatki** (#50: raw K = T − 2/24). Mierz `episode/sync.py` na każdym odcinku.
  Rozjazd ust z głosem to najczęściej właśnie offset ścieżek.

## 1. Cięcie
- Granice cięć tylko z energii (cisza / dołki), słowa z ASR służą do lokalizacji i weryfikacji.
  Znaczniki Whispera mylą się o ~1 s przy pauzach i rozciągniętych słowach („parę”, „70”, „musi”) (#49, #50).
- Audio Riverside jest bramkowane: cięcia do ciszy, pauzy ≥ 0,30 s skracane do ~0,16 s (ten sam mówca) / ~0,22 s (zmiana).
- Zająknięcia w pełnym odcinku zostają (to rozmowa, nie lektor). W rolkach agresywne jump-cuty są OK.
- `T.w('słowo')` łapie PIERWSZE wystąpienie po normalizacji („yellow,” = „yellow!”, „nic.” = „nic”), więc używaj `after=` (#49, #50).
- Whisper scala powtórzenia („mogę, mogę”), gubi zdania i dokleja „I/Jak/że/Bo” na krawędziach. Tekst napisów sprawdzaj
  `verify_audio.py` + `probe.py`, brakujące słowa wstrzykuj `inject_words.py` albo dopisz do `src/wX_words.json` (#48–#50).
- Diaryzacja przy śmiechu i nakładaniu się głosów jest niepewna, więc **wytnij zamiast zgadywać mówcę** (#49).
- Niepewne słowo: wytnij albo dopisz do listy „do odsłuchu”, nigdy nie zgaduj w napisach.

## 2. Mapa beatów
- Każda rolka: hook (zrozumiały w 2 s) → komplikacja → zwrot → puenta, z czasem, tym, co słychać, i tym, co dodaje obraz.
  Fragment bez własnego zwrotu albo puenty → inne wejście albo zapas, nie maskowanie efektami.
- Grafika tylko wtedy, gdy pada liczba, lista albo coś, co widz może zobaczyć. Reszta to twarz.
- **Na planszy tylko liczby i nazwy, które padły** (#49: „wolno” zamiast wymyślonego „2,4 s”). Bez zmyślonych cytatów.
  Gdy treść nie padła, użyj placeholdera (`‹zdanie 1›`) (#50).
- Tytuł redakcyjny ≠ cytat; nie zmieniaj sensu wypowiedzi.
- Hook zrozumiały w 2 s to widz wie, o co chodzi i co jest stawką; samo rozpoczęcie zdania w 1. klatce nie wystarcza.
  Gdy kluczowe słowo pada za późno: krótszy autentyczny cytat, późniejsza riposta jako cold open albo krótki tytuł
  zdradzający stawkę od 1. klatki.
- Wybór fragmentów, 5 filtrów: hook w 2 s, zwrot (absurd z IT, zderzenie oczekiwań, riposta drugiego prowadzącego),
  gęstość 20–45 s (max ~60), relatable dla devów (konsulting, AI, legacy, estymacje, rekrutacja, architektura),
  potencjał na komentarze. Oba głosy, różne tematy, 2–3 fragmenty zapasu z czasami.

## 3. Wygląd
- Paleta i fonty siedzą w kodzie stylu (`styles.py`, `ide.py`, `gfx.py`), fonty w `fonts/`.
- JetBrains Mono, Inter i Montserrat nie mają ⏪ ⏩ ⏱ 🌙 ✂ ✔ ✕. Sprawdzaj glify maską, emoji tylko przez `render_emoji` (#48, #50).
- Gradacja: krzywe zaakceptowane 2026-11-25 (Kajetan lekko w dół, Piotrek rozjaśniony + saturacja 1,06), LUT na wycinku osoby.
  Bez hqdn3d i mocnego podbicia cieni Kajetana (#48).
- Kolory napisów idą za mówcą: K niebieski / P pomarańczowy (whiteboard, IDE), K fiolet / P róż (bdc-split).

## 4. Grafika i ruch
- Efekt ma podbijać znaczenie: zmiana planu, reakcja, grafika albo SFX na konkretnym słowie. Bez dekoracji.
- Tytuły nie powtarzają napisów. Na puencie zostaw miejsce na reakcję.
- Szukaj „momentów wow” w obrazie (np. gest „0” palcami w ciszy przed puentą → `a` wcześniej + `split=False`).
- Mówca hooka (`TOP`) = P → `TITLE_Y = 150`, tytuły ≤ 74 px (bdc-split).
- B-roll w rolkach: sceny w `scenes.py` jako generyczne UI i motion graphics, bez logotypów i bez wymyślonych cytatów.
- Szablon Remotion z `.github/skills/podcast-reels/template` nie jest gotowym projektem (brak `Root.tsx`, `captions.json`,
  fontu i logo); styl z katalogu odtwarzaj w PIL, a TSX traktuj jako referencję wyglądu i animacji.
- **Pierwsze próbki stylu:** dla najmocniejszego fragmentu 2 otwarcia ~8–10 s, które różnią się kolejnością materiału
  albo sposobem pokazania stawki (cold open z riposty vs tytuł ze stawką), nie kolorem. Przy 2 stylach: jedno otwarcie
  na styl, ten sam fragment (`clipNa.py`, `clipNb.py`). Ocena: bez dźwięku zestaw klatek co 0,5 s z pierwszych 8 s
  (czy po 2 s wiadomo, o czym to jest?), z dźwiękiem: czy do 5–8 s coś zmienia sytuację, czy grafika i SFX trafiają w słowo.
- Okładka od klatki 0 (`COVER = ("L1|L2", "w,y")`, te same linie co `cover.py`): pas y 640–1300 przyciemniony ×0,82,
  tytuł 104 px na (540, 980) + pigułka „BETTER DEV CLUB #NN”; pełna do 0,5 s, znika do 0,7 s; napisy od 0,68 s; whoosh2 −24 dB.
- CTA „Obserwuj”: `MID_T = 5.2`, 3 s; karta 960×128 (logo BDC, „podcast · pełne odcinki na YouTube”, czerwony przycisk),
  kursor klika po ~1,45 s → „Obserwujesz”. `MID_Y` z `midscan.py`: góra napisów − 82, jeśli zostaje ≥ 14 px od treści planszy,
  inaczej 236. W stylach bez tablicy: miejsce wolne od twarzy i napisów. Bez faktów, które nie padły („nowy odcinek co tydzień”).
- Plansza końcowa (~3,8 s, `endcard.py`): logo, „To był tylko fragment rozmowy”, „CAŁY ODCINEK / NA YOUTUBE”, zdjęcia
  Kajetana i Piotrka (`img/`), przycisk „SUBSKRYBUJ” z ogólnym trójkątem play (bez logo YouTube), `youtube.com/@betterdevclub`,
  `betterdevclub.pl`, tytuł odcinka; wszystko w x 90–950, y 180–1510.
- **Okładka od klatki 0** w pasie y 640–1300 (siatka profilu IG/TikTok tnie do ~3:4 ze środka) (#49).
- **CTA „Obserwuj” w okolicach 5–8 s** (`MID_T = 5.2`), pozycja z `midscan.py`. **Plansza końcowa** `endcard.py EP --style`.
- Przebitki w pełnym odcinku tylko z prawdziwych materiałów (zrzuty, okładki, rolki). Bez fikcyjnych porównań (#50).
- Plansze przebitek renderuj z `inserts.json` z TEGO SAMEGO planu co EDL. W #50 dwie wstawki urosły o 5–9 klatek
  i chunk stracił 14 klatek (rozjazd obrazu z dźwiękiem); `render_v.py` liczy teraz klatki.

## 5. Dźwięk
- Rolki: EQ + kompresja + loudnorm, cel −14…−15 LUFS, peak ≤ −1 dBFS; bez muzyki (trending sound w aplikacji na 5–10%).
- Pełny odcinek: −15 LUFS / −1 dBTP (−14 wymagało za dużo limitowania), crossfade 16 ms z uchwytami na każdym cięciu.
- Przekleństwa: bleep 1 kHz (`bleep=[(t0, t1)]` w SEGS, `BLEEPS` w episode.py). Sprawdzaj odsłuchem albo ASR ścieżki,
  bo oficjalna transkrypcja #50 miała „S**t” zamiast „Dobra, cześć!”.
- Po doklejeniu planszy końcowej zmierz LUFS całego pliku jeszcze raz (#45: dwie rolki wymagały korekty).

## 6. Kontrola
- Audio: `verify_audio.py clipN` (rolki), `verify2.py` + `voiced.py` (odcinek). Whisper halucynuje pierwsze słowo pliku,
  więc na początku dajemy 0,5 s ciszy (już w kodzie).
- Obraz: zestaw klatek co 2 s + gęsty zestaw (co 0,5 s) wokół zwrotu i puenty. Dwa przejścia:
  1) ruch: grafika miga, wchodzi za szybko, dwa razy albo po słowie, które ilustruje;
  2) ludzie: grafika lub CTA zasłania twarz, powtórzone słowo, usta niezgrane z głosem.
- Na koniec lista „do sprawdzenia odsłuchem” dla człowieka (nazwy własne, liczby, niepewne słowa). Słuchawki zostają po naszej stronie.
- Typowe wycieki na krawędziach kawałków: „bo”, „że”, „no”, „jeszcze”, „i”. Naprawa: profil energii co 10 ms wokół granicy
  (cisza < −52 dB, dołki = zwarcia spółgłosek, `dip.py`) + `probe.py wX:a:b` → ręczne `a=`/`b=`.
- Flagi „<<<” w `verify_audio.py` na granicach to często tylko słowa przesunięte między sąsiednimi kawałkami; liczy się,
  czy na końcu lub początku nie ma słowa spoza napisów.
- Kontrola promo: `STILLS="0,0.55,0.65,0.75"` (okładka → pierwsze napisy) i klatki w MID_T + 0,3 / + 1,6 / + 2,7 (karta nie
  zasłania planszy ani dwuliniowych napisów); po doklejeniu planszy końcowej zestaw klatek z ostatnich 4 s.
- Liczby z rozmów opisuj jako przykład albo opinię, nie fakt.

## Środowisko (pułapki techniczne)
- `device_bash`: limit 180 s i **brak procesów w tle** (`nohup … &` nie przeżywa), więc wszystko na Macu w pierwszym planie,
  render pełnego odcinka kawałkami (`render_v.py … 118` aż do „done N/N”) (#50).
- ffmpeg z dwoma wyjściami: `-t` przy KAŻDYM wejściu i wyjściu, inaczej flac leci do końca 50-minutowego pliku (#50).
- ffmpeg 4.4 na Macu nie zna `-fps_mode`.
- Usuwanie na Macu domyślnie zablokowane: śmieci do `_to_delete/`, `tar` nadpisuje tylko z `--overwrite`.
- Staging potrafi paść z `session_stale_relogin`, wtedy trzeba poprosić o ponowne zalogowanie w aplikacji desktop (#48, #49).
- `device_commit_files` odrzuca nadpisanie pliku, którego rozmowa nie „przeczytała”: stage → commit z `expectedMtimeMs`,
  albo nowa nazwa. Sprawdzaj listę `rejected` (#50: render poszedł na starym EDL). Do FLAC dokleja manifest C2PA,
  więc porównuj hash zdekodowanego PCM. Pliki > 25 MB: `split -b 23M` → commit → `cat`.
- Hugging Face zablokowany: Whisper z npm (`setup.sh`). Dysk Movies ~96% pełny: pliki pośrednie poza `mnt/`.
- Dostarczenie: mp4 przez SendUserFile → `device_commit_files` z `fileUuid` (ścieżka staged ma limit 25 MB); opisy pisz
  od razu na Macu. Nazwy: `ReelK_<temat>.mp4`, `_cover.jpg`, `_opis.txt` w `Movies/BDCNN_rolki/`.

## Style rolek (uwagi do naszego silnika)
Katalog stylów: `.github/skills/podcast-reels/styles/` (opis + wzorce TSX). W naszym silniku (PIL, `render.py`):
- **bdc-split** (#47–#48): panele 2×(1080×960), słuchacz przyciemniony do 74%, fioletowy szew; skala panelu K 1.18, P 1.125;
  `full` dla puent; napisy Montserrat Black 74 px, x = 520, y = 960 (split) / 1330 (full) / 1480 (bfull); name tagi przy pierwszej wypowiedzi.
- **bytebytego-whiteboard** (#45, #49): górne 1000 px tablica z kropkami, dół mówca, napisy w ciemnym boxie na szwie;
  CTA jako biała karta z niebieską ramką na tablicy (y ≈ 850) albo na miejscu nagłówka (y ≈ 236).
- **fireship-ide** (#50): górne 1000 px edytor (`ide.IDEBoard`: kod pisany w czasie, diffy, terminal, zakładki, stemple,
  prawdziwe grafiki, paski), `@kajetan`/`@piotrek` przy kamerze, CTA jako niebieska karta na y = 236.
- **duncan-motion**: split 50/50 w pionie bez ramek (góra animacja, dół aktualny mówca, napisy przy linii podziału);
  na zwrocie górny panel płynnie rośnie do pełnego ekranu (nie twarde cięcie), na puencie powrót do 50/50, CTA na górnym panelu.
  `bhalf` w `render.py` pokazuje stałego BOT i ma twarde przejścia, więc ten styl wymaga dopisania trybu. Same karty tekstowe go nie zaliczają.
- **retro-8bit-v2**: maskotki jako własne pixelowe postacie (bez Octocata i znaków firm); karaoke nad ~1550 px (u nich `bottom: 135` wpada w UI TikToka).
- Wszystkie style: bez logotypów i bez podszywania się pod realne produkty w generowanych scenach; safe zones TikToka:
  góra ~170 px, dół od ~1550 px, prawa kolumna przycisków x > 950.

## Opisy na platformy
- YouTube Shorts: tytuł ≤ 70 znaków, 2–3 zdania + pytanie + „Cały odcinek Better Dev Club #NN: <link>” + 4–5 hashtagów z #shorts.
- Instagram: hook w 1. linii, kontekst, pytanie, „link w bio”, max 5 hashtagów. TikTok: 1–2 zdania + pytanie, „cały odcinek w bio”, max 5 (#techtok).
- Stałe: #programista #IT #betterdevclub + 2 tematyczne. Publikacja: 1 rolka dziennie od najmocniejszego hooka,
  `_cover.jpg` wgrać ręcznie, wyłączyć auto-napisy, przypiąć komentarz z linkiem.
