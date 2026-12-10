# bdc-video-tools

Narzędzia do montażu Better Dev Club: **pionowe rolki** (TikTok / Reels / Shorts, 1080×1920) i **pełny odcinek**
(16:9 z osobnych ścieżek Riverside). Kod, z którego powstały rolki #45, #49, #50 i pełny odcinek #50.
Rolka 6 z #50 wyrenderowana z tego folderu jest bit w bit identyczna z opublikowaną.

Proces jest podzielony na zadania (pomysł z „six jobs” Duncana Rogoffa): każde zadanie ma swoje skrypty,
a deterministyczne kroki to kod, nie prompt. Reguły (co się już raz zepsuło i jak tego unikać) są w [RULES.md](RULES.md).

## Zadania → pliki

| # | Zadanie | Rolki (`reels/`) | Pełny odcinek (`episode/`) |
|---|---|---|---|
| 0 | Ingest: źródła, układ, kto jest kto, offset ścieżek | `cutwin.sh` (Mac), `faces.py`, `spk.py`, `voice.py` | `prep_device.sh` (Mac), `to_f32.sh`, `sync.py`, `act.py` |
| 1 | Cięcie | `asr_full.py`, `asr_words.py`, `inject_words.py`, `engine.py` (EDL, cięcia do ciszy) | `asr.py`, `speech.py`, `plan.py` (pauzy) |
| 2 | Mapa beatów | `templates/reels/beatmap.md` → `clipN.py` (SEGS + `visuals`) | `episode.py`: `KEY`, `INSERTS`, `MUTES` |
| 3 | Wygląd | `styles.py`, `ide.py`, `gfx.py`, `fonts/` | `finalize_edl.py` (gradacja, kadry) |
| 4 | Grafika i ruch | `render.py`, `scenes.py`, `promo.py` (okładka/CTA), `endcard.py`, `cover.py`, `midscan.py`, wzorce w `episodes/` | `gfx.py` (outro), `gfx_inserts.py`, `render_v.py` (Mac) |
| 5 | Dźwięk | `sfx.py`, `engine.py` (miks, bleep, LUFS) | `audio.py` |
| 6 | Kontrola | `verify_audio.py`, `probe.py`, `dip.py`, `common/sheet.sh` | `verify2.py`, `voiced.py`, `shots.py`, `probe.py`, `words.py`, `en.py` |

Trzy punkty akceptacji (plan → stopklatki → gotowe pliki) są opisane na górze [RULES.md](RULES.md).

## Gdzie co leży

- **Repo (`bdc-video-tools/`)**: kod, fonty (OFL), szablony, przykłady z opublikowanych odcinków. Repo jest publiczne,
  więc nie commitujemy nagrań, okien, transkrypcji okien ani treści rolek, które jeszcze nie wyszły.
- **`$BDC_EPDIR`** (sesja w chmurze, domyślnie `/home/claude/bdc_ep<NN>`): pliki odcinka: `clip<NN>.py`, `clip1…N.py`,
  plansze (`board<NN>.py`), `episode.py`, `windows.json`, `src/` (słowa z ASR), `work/` (rendery, SFX, ścieżki twarzy).
  Po odcinku kopia trafia na Maca do `Movies/_bdc<NN>_work/`, a po publikacji rolek do repo, do `episodes/<NNN>/`.
- **Mac (`~/Movies`)**: nagrania Riverside, okna (`_bdc<NN>_work/win`), materiały do przebitek (`do <NN>`),
  gotowe pliki (`BDC<NN>_rolki/`, `BDC<NN>_odcinek/`).

## Start sesji (chmura)

Skrypty oznaczone „(Mac)” (`reels/cutwin.sh`, `episode/prep_device.sh`, `episode/render_v.py`) uruchamia `device_bash`
na Macu: skopiuj je tam przez `device_commit_files` do `Movies/_bdc<NN>_work/` (potrzebują tylko ffmpeg i python3).


```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/szkoladotneta/betterdevclub /home/claude/bdc-repo
source /home/claude/bdc-repo/bdc-video-tools/env.sh 51     # numer odcinka -> BDC_EPDIR, WDIR, PYTHONPATH
bash $BDC_TOOLS/setup.sh                                    # pip, Whisper small z npm (HF zablokowany), Haar, SFX, test fontów
```

Na Macu (np. w Cowork) ustaw przed `source env.sh` własne `BDC_EPDIR`, `WDIR`, `BDC_MODELS`, `BDC_OUT`.

## Rolki — kolejność

```bash
# 0. Mac: okna z osobnych ścieżek (≤ ~110 s okna na wywołanie device_bash)
BDC_EP=51 BDC_KRAW="..." BDC_PRAW="..." bash reels/cutwin.sh wA1 1 82
#    chmura: stage okien -> WDIR, windows.json {"wA1": 1.0, ...} w BDC_EPDIR
# 0-1. twarze + słowa
bash $BDC_TOOLS/reels/analyze.sh "Better Dev Club, Kajetan i Piotrek. <nazwy z odcinka>" wA1 wA2 ...
python3 $BDC_TOOLS/reels/spk.py wA1               # kto mówi (osobne ścieżki); bez nich: voice.py + voice_lab.json
# 2. mapa beatów (templates/reels/beatmap.md) -> PUNKT AKCEPTACJI 1
# 3-4. clip<NN>.py + clipN.py + plansze -> stopklatki -> PUNKT AKCEPTACJI 2
STILLS="0,0.6,5.5,8,12" python3 $BDC_TOOLS/reels/render.py clip1
# 4-5. render, plansza końcowa, okładka, finalizacja
python3 $BDC_TOOLS/reels/render.py clip1
python3 $BDC_TOOLS/reels/endcard.py 51 --style ide          # tytuł z episodes.json
bash $BDC_TOOLS/reels/finalize.sh clip1 1.0                  # -> $BDC_OUT/BDC51_rolki/
# 6. kontrola
python3 $BDC_TOOLS/reels/verify_audio.py clip1
bash $BDC_TOOLS/common/sheet.sh $BDC_OUT/BDC51_rolki/Reel1_x.mp4 2.0 sheet.jpg
```

## Pełny odcinek — kolejność

```bash
# Mac: audio ścieżek i eksportu
BDC_EP=51 BDC_KRAW="..." BDC_PRAW="..." BDC_EXPORT="..." bash episode/prep_device.sh
# chmura: stage _bdc51_work/*.flac, potem
bash $BDC_TOOLS/episode/to_f32.sh /mnt/user-data/uploads/Movies/_bdc51_work
cp $BDC_TOOLS/templates/episode/episode.py $BDC_EPDIR/        # uzupełnij: źródła, KOFF, poziomy
python3 $BDC_TOOLS/episode/sync.py                            # offset ścieżek -> KOFF
nohup python3 $BDC_TOOLS/episode/asr.py k16 5 & nohup python3 $BDC_TOOLS/episode/asr.py p16 5 &
python3 $BDC_TOOLS/episode/act.py && python3 $BDC_TOOLS/episode/speech.py
# KEY / INSERTS / MUTES / BLEEPS w episode.py -> PUNKT AKCEPTACJI 1
python3 $BDC_TOOLS/episode/plan.py && python3 $BDC_TOOLS/episode/finalize_edl.py
python3 $BDC_TOOLS/episode/gfx.py && python3 $BDC_TOOLS/episode/gfx_inserts.py   # z inserts.json TEGO planu
python3 $BDC_TOOLS/episode/audio.py
python3 $BDC_TOOLS/episode/verify2.py 400 && python3 $BDC_TOOLS/episode/voiced.py
# na Maca: edl_video.json + gfx/*.mp4 -> Movies/_bdc51_work/, final_audio.flac
EDL=_bdc51_work/edl_video.json python3 render_v.py 0 N 118    # powtarzaj do "done N/N"
EDL=_bdc51_work/edl_video.json python3 render_v.py mux ~/mnt/Movies/BDC51_odcinek/BDC51.mp4 N final_audio.flac
```

## Dalej (kolejne kroki)

1. **Biblioteka plansz + styl w jednym pliku.** Elementy z `boards`/`ide.IDEBoard`/`gfx_inserts` jako parametryzowane
   komponenty czytające `design/<styl>.json`, żeby plansze nowego odcinka były listą wywołań, a nie kodem od zera.
2. **`beats.json` + automatyczna kontrola.** Mapa beatów jako dane: grafika wchodzi 0–0,3 s przed słowem, minimalny czas
   na ekranie, liczby na planszy muszą paść w słowach z ASR, ramka grafiki/CTA nie nachodzi na twarz (`faces.py`),
   napisy w bezpiecznych strefach platform.
3. **Wspólny moduł cięcia** dla rolek i odcinka (dziś dwie implementacje: `engine.py` i `speech.py` + `plan.py`).
