# Styl: `retro-8bit-v2` ★ (Rekomendowany / Domyślny)

**Wzorzec TSX:** `../template/src/styles/RetroV2Clip2.tsx`, `../template/src/styles/RetroV2Clip1.tsx`  
**Wspólne komponenty:** `../template/src/retroSprites.tsx`  
**Audio SFX:** `../template/public/sfx_coin.wav`, `sfx_powerup.wav`, `sfx_clear.wav`

## Charakterystyka wizualna
- **Proporcje ekranu:** Górna `1/3` (`640px`) = scena gry 8-bit (niebieskie niebo, pixelowe chmury w `zIndex: 0`, ceglana podłoga z trawą + chodzące maskotki + tematyczne karty dialogowe RPG w `zIndex: 10`). Dolne `2/3` (`1280px`) = mówca z automatycznym przełączaniem kamery Piotrek / Kajetan.
- **Maskotki (Dev Squad):** Zawsze chodzą 3 różne postacie — **GitHub Octocat**, **OpenAI/Codex Bot** i **Claude Bot** (Better Dev Club nie jest kanałem jednego narzędzia).
- **Napisy (`RetroKaraoke`):** Ciemny pikselowy box na `bottom: 135` (na wysokości bluzy/klatki, nigdy na ustach ani brodzie), nad boxem mały tag `P1 · PIOTREK` (zielony) / `P2 · KAJETAN` (pomarańczowy), a aktualnie wypowiadane słowo podświetlane na żółto-złoto w stylu arcade karaoke.
- **Efekty dźwiękowe 8-bit:** Krótkie, subtelne dźwięki (`volume: 0.14–0.22`) na zmianach kart/puent (`sfx_coin.wav`, `sfx_powerup.wav`) oraz fanfara (`sfx_clear.wav`) przy zjeździe kurtyny końcowej.
- **Kurtyna końcowa (`StageClearCurtain`):** Na ostatnie ~3–3.5s z góry na górną 1/3 ekranu zjeżdża ciemnoniebieska plansza w stylu gry z migającym przyciskiem CTA:
  - Badge: `GAME OVER? NIE!`
  - Tytuł: `BETTER DEV CLUB #<NR>`
  - Podtytuł: `Pełna <CZAS>-min rozmowa czeka na kanale`
  - Przycisk: `▶ BETTER DEV CLUB #<NR> ↓`

## Kadrowanie (obowiązkowe wartości dla Riverside 50/50)
- `width: 2660, height: 1496`
- `left: isPiotrek ? 0 : -1330`
- `transform: translate(-125px, ${isPiotrek ? -115 : -195}px)`
- Zawsze zweryfikuj 3 klatki (`preview_piotrek.png`, `preview_kajetan.png`, `preview_cta.png`) przed pełnym renderem.
