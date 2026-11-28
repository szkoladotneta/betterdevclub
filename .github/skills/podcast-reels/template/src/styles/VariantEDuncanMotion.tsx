import React from 'react';
import {
  AbsoluteFill,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
} from 'remotion';
import captionsData from './captions.json';

type CaptionWord = {
  text: string;
  start: number;
  end: number;
  speaker: 'KAJETAN' | 'PIOTREK';
};

const words = captionsData as CaptionWord[];

// Group words into crisp 3-4 word phrases
const CHUNKS: {words: CaptionWord[]; start: number; end: number; speaker: 'KAJETAN' | 'PIOTREK'}[] = [];
{
  let current: CaptionWord[] = [];
  for (let i = 0; i < words.length; i++) {
    const w = words[i];
    const prev = current[current.length - 1];
    const speakerChanged = prev && prev.speaker !== w.speaker;
    const longPause = prev && w.start - prev.end > 0.55;
    const endsSentence = prev && /[.?!,]$/.test(prev.text) && current.length >= 2;
    const tooLong = current.length >= 4 || (current.map((x) => x.text).join(' ').length + w.text.length > 26);

    if (current.length > 0 && (speakerChanged || longPause || endsSentence || tooLong)) {
      CHUNKS.push({
        words: current,
        start: current[0].start,
        end: current[current.length - 1].end,
        speaker: current[0].speaker,
      });
      current = [];
    }
    current.push(w);
  }
  if (current.length > 0) {
    CHUNKS.push({
      words: current,
      start: current[0].start,
      end: current[current.length - 1].end,
      speaker: current[0].speaker,
    });
  }
}

// Glossy app-style icon tile (Duncan Rogoff / Apple-like motion graphics aesthetic)
const AppTile: React.FC<{
  label: string;
  sublabel?: string;
  bg: string;
  glow: string;
  scale?: number;
  opacity?: number;
  icon: React.ReactNode;
}> = ({label, sublabel, bg, glow, scale = 1, opacity = 1, icon}) => (
  <div
    style={{
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      gap: 16,
      transform: `scale(${scale})`,
      opacity,
    }}
  >
    <div
      style={{
        width: 176,
        height: 176,
        borderRadius: 42,
        background: bg,
        boxShadow: `0 22px 54px ${glow}, inset 0 2px 2px rgba(255,255,255,0.35)`,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      {icon}
    </div>
    <div
      style={{
        fontSize: 34,
        fontWeight: 700,
        color: '#ffffff',
        letterSpacing: '-0.01em',
        textAlign: 'center',
      }}
    >
      {label}
    </div>
    {sublabel && (
      <div
        style={{
          fontSize: 22,
          fontWeight: 500,
          color: 'rgba(220,225,255,0.68)',
          marginTop: -10,
          textAlign: 'center',
        }}
      >
        {sublabel}
      </div>
    )}
  </div>
);

export const VariantEDuncanMotion: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const t = frame / fps;

  // Smooth speaker slide choreography:
  // 0.0–8.2s:   SPLIT (speaker slides UP at 0.0–0.45s)
  // 8.2–15.4s:  FULL-SCREEN MOTION #1 (Product Company) -> speaker slides DOWN
  // 15.4–24.5s: SPLIT (Consulting intro) -> speaker slides UP
  // 24.5–44.5s: FULL-SCREEN MOTION #2 (Software House + Spiking Meter) -> speaker slides DOWN
  // 44.5–60.8s: SPLIT (Piotrek reaction + Kajetan disclaimer + Big Top Promo Pill) -> speaker slides UP
  const speakerVisibility = (() => {
    const enter0 = spring({frame, fps, config: {damping: 18, stiffness: 160}});
    const exit1 = spring({frame: Math.max(0, frame - Math.round(8.2 * fps)), fps, config: {damping: 18, stiffness: 160}});
    const enter2 = spring({frame: Math.max(0, frame - Math.round(15.4 * fps)), fps, config: {damping: 18, stiffness: 160}});
    const exit2 = spring({frame: Math.max(0, frame - Math.round(24.5 * fps)), fps, config: {damping: 18, stiffness: 160}});
    const enter3 = spring({frame: Math.max(0, frame - Math.round(44.5 * fps)), fps, config: {damping: 18, stiffness: 160}});

    if (t < 8.2) return enter0;
    if (t < 15.4) return 1 - exit1;
    if (t < 24.5) return enter2;
    if (t < 44.5) return 1 - exit2;
    return enter3;
  })();

  // Speaker panel slides from bottom (y = 960 when visible, y = 1960 when hidden)
  const speakerTranslateY = interpolate(speakerVisibility, [0, 1], [1000, 0]);
  const isFullScreenAnim = speakerVisibility < 0.35;

  // Dynamic speaker crop: Piotrek on "Kogo cytujesz?!" (47.55s - 50.15s)
  const isPiotrekShot = t >= 47.55 && t <= 50.15;
  const subtleZoom = interpolate(Math.sin(t * 0.9), [-1, 1], [1.02, 1.07]);

  const activeChunk = CHUNKS.find((c) => t >= c.start - 0.08 && t <= c.end + 0.16);

  // Caption Y position follows the seam when split (top: 908px), or sits cleanly lower-center when full-screen (top: 1410px)
  const captionTop = interpolate(speakerVisibility, [0, 1], [1420, 896]);

  // Ambient glow pulse
  const glowPulse = interpolate(Math.sin(t * 2.2), [-1, 1], [0.85, 1.15]);

  // Scene selectors
  const scene: 'hook' | 'productFull' | 'consultingSplit' | 'consultingFull' | 'quote' | 'piotrek' | 'promo' =
    t < 8.2
      ? 'hook'
      : t < 15.4
        ? 'productFull'
        : t < 24.5
          ? 'consultingSplit'
          : t < 44.5
            ? 'consultingFull'
            : t < 47.55
              ? 'quote'
              : t < 50.15
                ? 'piotrek'
                : t < 54.0
                  ? 'quote'
                  : 'promo';

  const pop = (startSec: number) =>
    spring({
      frame: Math.max(0, frame - Math.round(startSec * fps)),
      fps,
      config: {damping: 14, stiffness: 180},
    });

  // Animated meter for Full-Screen #1 (Product lifespan)
  const productMeterPct = interpolate(t, [9.2, 14.2], [12, 92], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Animated meter for Full-Screen #2 (Maintenance cost / T&M billing spike!)
  const consultMeterPct = interpolate(t, [25.5, 34.0, 39.2, 43.2], [14, 38, 86, 100], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const isDangerSpike = t >= 38.8;
  const dangerShake = isDangerSpike ? Math.sin(frame * 1.9) * interpolate(t, [38.8, 44.0], [5, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 0;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#0c0a21',
        fontFamily: "'Libre Franklin', system-ui, sans-serif",
        overflow: 'hidden',
      }}
    >
      <style>{`
        @font-face {
          font-family: 'Libre Franklin';
          src: url('${staticFile('LibreFranklin.ttf')}') format('truetype');
          font-weight: 100 900;
        }
      `}</style>

      {/* DEEP INDIGO / VIOLET RADIAL GLOW STAGE (Duncan Rogoff signature canvas) */}
      <AbsoluteFill
        style={{
          background:
            'radial-gradient(ellipse 85% 55% at 50% 34%, #261b66 0%, #140f38 52%, #0a081c 100%)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          top: isFullScreenAnim ? 420 : 120,
          left: '50%',
          width: 720,
          height: 720,
          transform: `translate(-50%, 0) scale(${glowPulse})`,
          borderRadius: '50%',
          background: isDangerSpike && scene === 'consultingFull'
            ? 'radial-gradient(circle, rgba(239,68,68,0.28) 0%, rgba(239,68,68,0) 70%)'
            : 'radial-gradient(circle, rgba(124,92,255,0.24) 0%, rgba(124,92,255,0) 70%)',
          pointerEvents: 'none',
        }}
      />

      {/* ================================================================= */}
      {/* MOTION GRAPHICS STAGE (Top half in split, Full 9:16 in takeover!) */}
      {/* ================================================================= */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: 1080,
          height: interpolate(speakerVisibility, [0, 1], [1920, 960]),
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          padding: '70px 64px',
          boxSizing: 'border-box',
        }}
      >
        {/* SCENE 1: HOOK (0–8.2s) — Top half while Kajetan enters from bottom */}
        {scene === 'hook' && (
          <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 44}}>
            <div
              style={{
                fontSize: 64,
                fontWeight: 900,
                color: '#ffffff',
                textAlign: 'center',
                lineHeight: 1.08,
                letterSpacing: '-0.02em',
                transform: `scale(${pop(0.1)})`,
              }}
            >
              Gdzie architekt
              <br />
              <span style={{color: '#a78bfa'}}>ma sens?</span>
            </div>

            {/* Glossy stylized icon tile floating */}
            <div style={{transform: `translateY(${Math.sin(t * 3.2) * 8}px) scale(${pop(0.35)})`}}>
              <AppTile
                label="Architektura IT"
                bg="linear-gradient(145deg, #f3f4f6 0%, #d1d5db 100%)"
                glow="rgba(167,139,250,0.45)"
                icon={
                  <svg width="92" height="92" viewBox="0 0 24 24" fill="none" stroke="#111827" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
                    <polygon points="12 2 2 7 12 12 22 7 12 2" />
                    <polyline points="2 17 12 22 22 17" />
                    <polyline points="2 12 12 17 22 12" />
                  </svg>
                }
              />
            </div>
          </div>
        )}

        {/* SCENE 2: FULL-SCREEN TAKEOVER #1 — FIRMA PRODUKTOWA (8.2–15.4s) */}
        {scene === 'productFull' && (
          <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 64, marginTop: -120}}>
            <div
              style={{
                fontSize: 28,
                fontWeight: 700,
                letterSpacing: '0.18em',
                color: '#34d399',
                textTransform: 'uppercase',
                opacity: pop(8.3),
              }}
            >
              MODEL 01 · FIRMA PRODUKTOWA
            </div>

            {/* Triangle of 3 App Tiles (exact Duncan Rogoff layout!) */}
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 56}}>
              <AppTile
                label="Architekt"
                sublabel="Standardy & wizja"
                bg="linear-gradient(145deg, #10b981 0%, #059669 100%)"
                glow="rgba(16,185,129,0.45)"
                scale={pop(8.5)}
                opacity={pop(8.5)}
                icon={
                  <svg width="88" height="88" viewBox="0 0 24 24" fill="none" stroke="#ffffff" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
                    <circle cx="12" cy="12" r="9" />
                    <polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76" />
                  </svg>
                }
              />

              <div style={{display: 'flex', gap: 150}}>
                <AppTile
                  label="Produkt"
                  sublabel="Własny kod"
                  bg="linear-gradient(145deg, #6366f1 0%, #4f46e5 100%)"
                  glow="rgba(99,102,241,0.45)"
                  scale={pop(9.3)}
                  opacity={pop(9.3)}
                  icon={
                    <svg width="86" height="86" viewBox="0 0 24 24" fill="none" stroke="#ffffff" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
                      <rect x="3" y="3" width="18" height="18" rx="3" />
                      <path d="M9 9h6v6H9z" />
                    </svg>
                  }
                />
                <AppTile
                  label="5+ lat"
                  sublabel="Rozwój w czasie"
                  bg="linear-gradient(145deg, #38bdf8 0%, #0284c7 100%)"
                  glow="rgba(56,189,248,0.45)"
                  scale={pop(10.6)}
                  opacity={pop(10.6)}
                  icon={
                    <svg width="86" height="86" viewBox="0 0 24 24" fill="none" stroke="#ffffff" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
                      <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
                    </svg>
                  }
                />
              </div>
            </div>

            {/* Animated Progress Bar (like Duncan's "Context used") */}
            <div style={{width: 780, marginTop: 28, opacity: pop(9.0)}}>
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  marginBottom: 16,
                  fontSize: 30,
                  fontWeight: 700,
                  color: 'rgba(255,255,255,0.82)',
                }}
              >
                <span>Zwrot z dobrej architektury</span>
                <span style={{color: '#34d399'}}>{Math.round(productMeterPct)}%</span>
              </div>
              <div
                style={{
                  width: '100%',
                  height: 34,
                  borderRadius: 999,
                  backgroundColor: 'rgba(255,255,255,0.1)',
                  padding: 4,
                  boxSizing: 'border-box',
                }}
              >
                <div
                  style={{
                    width: `${productMeterPct}%`,
                    height: '100%',
                    borderRadius: 999,
                    background: 'linear-gradient(90deg, #10b981 0%, #34d399 100%)',
                    boxShadow: '0 0 24px rgba(52,211,153,0.65)',
                  }}
                />
              </div>
            </div>
          </div>
        )}

        {/* SCENE 3: SPLIT — KONSULTING INTRO (15.4–24.5s) */}
        {scene === 'consultingSplit' && (
          <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 38}}>
            <div
              style={{
                fontSize: 58,
                fontWeight: 900,
                color: '#ffffff',
                textAlign: 'center',
                lineHeight: 1.08,
                transform: `scale(${pop(15.6)})`,
              }}
            >
              A w konsultingu?
              <br />
              <span style={{color: '#fb923c'}}>Projekt na 1 rok.</span>
            </div>
            <div style={{display: 'flex', alignItems: 'center', gap: 46, transform: `scale(${pop(16.4)})`}}>
              <AppTile
                label="12 mies."
                bg="linear-gradient(145deg, #f59e0b 0%, #d97706 100%)"
                glow="rgba(245,158,11,0.45)"
                icon={
                  <svg width="86" height="86" viewBox="0 0 24 24" fill="none" stroke="#ffffff" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
                    <circle cx="12" cy="12" r="9" />
                    <polyline points="12 7 12 12 15.5 14" />
                  </svg>
                }
              />
              <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="#fb923c" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                <line x1="5" y1="12" x2="19" y2="12" />
                <polyline points="13 6 19 12 13 18" />
              </svg>
              <AppTile
                label="Handoff"
                bg="linear-gradient(145deg, #475569 0%, #334155 100%)"
                glow="rgba(148,163,184,0.3)"
                icon={
                  <svg width="86" height="86" viewBox="0 0 24 24" fill="none" stroke="#ffffff" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
                    <polyline points="16 17 21 12 16 7" />
                    <line x1="21" y1="12" x2="9" y2="12" />
                  </svg>
                }
              />
            </div>
          </div>
        )}

        {/* SCENE 4: FULL-SCREEN TAKEOVER #2 — SOFTWARE HOUSE + SPIKING METER (24.5–44.5s) */}
        {scene === 'consultingFull' && (
          <div
            style={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: 60,
              marginTop: -120,
              transform: `translateX(${dangerShake}px)`,
            }}
          >
            <div
              style={{
                fontSize: 28,
                fontWeight: 700,
                letterSpacing: '0.18em',
                color: isDangerSpike ? '#f87171' : '#fb923c',
                textTransform: 'uppercase',
              }}
            >
              {isDangerSpike ? '⚠️ UKRYTY BODZIEC · T&M BILLING' : 'MODEL 02 · SOFTWARE HOUSE'}
            </div>

            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 56}}>
              <AppTile
                label={isDangerSpike ? 'Trudne utrzymanie' : 'Po wdrożeniu'}
                sublabel={isDangerSpike ? 'Im gorzej, tym drożej' : '„Nas to nie interesuje”'}
                bg={
                  isDangerSpike
                    ? 'linear-gradient(145deg, #ef4444 0%, #b91c1c 100%)'
                    : 'linear-gradient(145deg, #f97316 0%, #ea580c 100%)'
                }
                glow={isDangerSpike ? 'rgba(239,68,68,0.65)' : 'rgba(249,115,22,0.45)'}
                scale={isDangerSpike ? 1.08 : pop(24.7)}
                icon={
                  <svg width="88" height="88" viewBox="0 0 24 24" fill="none" stroke="#ffffff" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z" />
                    <line x1="12" y1="9" x2="12" y2="13" />
                    <line x1="12" y1="17" x2="12.01" y2="17" />
                  </svg>
                }
              />

              <div style={{display: 'flex', gap: 140}}>
                <AppTile
                  label="Legacy"
                  sublabel="Dług technologiczny"
                  bg="linear-gradient(145deg, #7c3aed 0%, #5b21b6 100%)"
                  glow="rgba(124,58,237,0.45)"
                  scale={pop(25.6)}
                  opacity={pop(25.6)}
                  icon={
                    <svg width="86" height="86" viewBox="0 0 24 24" fill="none" stroke="#ffffff" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z" />
                    </svg>
                  }
                />
                <AppTile
                  label="Faktura T&M"
                  sublabel={isDangerSpike ? 'MAX CHARGE $$$' : 'Rozliczenie godzin'}
                  bg={
                    isDangerSpike
                      ? 'linear-gradient(145deg, #dc2626 0%, #991b1b 100%)'
                      : 'linear-gradient(145deg, #0ea5e9 0%, #0369a1 100%)'
                  }
                  glow={isDangerSpike ? 'rgba(220,38,38,0.6)' : 'rgba(14,165,233,0.4)'}
                  scale={pop(26.4)}
                  opacity={pop(26.4)}
                  icon={
                    <svg width="86" height="86" viewBox="0 0 24 24" fill="none" stroke="#ffffff" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
                      <line x1="12" y1="1" x2="12" y2="23" />
                      <path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" />
                    </svg>
                  }
                />
              </div>
            </div>

            {/* Spiking Meter: "Koszt utrzymania" */}
            <div style={{width: 780, marginTop: 28}}>
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  marginBottom: 16,
                  fontSize: 30,
                  fontWeight: 700,
                  color: 'rgba(255,255,255,0.85)',
                }}
              >
                <span>Koszt utrzymania dla klienta</span>
                <span style={{color: isDangerSpike ? '#f87171' : '#fbbf24'}}>
                  {isDangerSpike ? 'MAX 🔥' : `${Math.round(consultMeterPct)}%`}
                </span>
              </div>
              <div
                style={{
                  width: '100%',
                  height: 36,
                  borderRadius: 999,
                  backgroundColor: 'rgba(255,255,255,0.1)',
                  padding: 4,
                  boxSizing: 'border-box',
                }}
              >
                <div
                  style={{
                    width: `${consultMeterPct}%`,
                    height: '100%',
                    borderRadius: 999,
                    background: isDangerSpike
                      ? 'linear-gradient(90deg, #f59e0b 0%, #ef4444 55%, #dc2626 100%)'
                      : 'linear-gradient(90deg, #22c55e 0%, #eab308 65%, #f97316 100%)',
                    boxShadow: isDangerSpike
                      ? '0 0 32px rgba(239,68,68,0.8)'
                      : '0 0 20px rgba(249,115,22,0.5)',
                  }}
                />
              </div>
            </div>
          </div>
        )}

        {/* SCENE 5: QUOTE / DISCLAIMER SPLIT (44.5–47.55s & 50.15–54.0s) */}
        {scene === 'quote' && (
          <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 28}}>
            <div
              style={{
                fontSize: 28,
                fontWeight: 700,
                letterSpacing: '0.18em',
                color: '#fbbf24',
                textTransform: 'uppercase',
              }}
            >
              ⚠️ DISCLAIMER
            </div>
            <div
              style={{
                fontSize: 64,
                fontWeight: 900,
                color: '#ffffff',
                textAlign: 'center',
                lineHeight: 1.12,
                transform: `scale(${pop(t < 48 ? 44.6 : 50.2)})`,
              }}
            >
              {t < 48 ? '„Nie moje słowa,\nale wiemy...”' : '„Nikogo z aktualnej\nfirmy!”'}
            </div>
          </div>
        )}

        {/* SCENE 6: PIOTREK REACTION SPLIT (47.55–50.15s) */}
        {scene === 'piotrek' && (
          <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 28}}>
            <div
              style={{
                fontSize: 92,
                transform: `scale(${pop(47.6)})`,
              }}
            >
              👀
            </div>
            <div
              style={{
                fontSize: 76,
                fontWeight: 900,
                color: '#fde047',
                textAlign: 'center',
                lineHeight: 1.05,
                letterSpacing: '-0.02em',
                transform: `scale(${pop(47.65)})`,
              }}
            >
              KOGO
              <br />
              CYTUJESZ?!
            </div>
          </div>
        )}

        {/* SCENE 7: BIG VISUAL-ONLY PROMO PILL (54.0–60.8s — Duncan Rogoff screenshot #3!) */}
        {scene === 'promo' && (
          <div
            style={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: 34,
              transform: `scale(${pop(54.1)})`,
            }}
          >
            <div
              style={{
                fontSize: 62,
                fontWeight: 900,
                color: '#ffffff',
                letterSpacing: '-0.02em',
                textAlign: 'center',
              }}
            >
              Cały odcinek #48
            </div>

            {/* Giant Crisp White Pill CTA with Green Action Circle (visual-only!) */}
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: 36,
                backgroundColor: '#ffffff',
                borderRadius: 999,
                padding: '22px 26px 22px 54px',
                boxShadow: '0 0 55px rgba(255,255,255,0.35), 0 20px 50px rgba(0,0,0,0.45)',
              }}
            >
              <span
                style={{
                  fontFamily: "Georgia, 'Times New Roman', serif",
                  fontSize: 56,
                  fontWeight: 700,
                  color: '#111827',
                  letterSpacing: '0.04em',
                }}
              >
                ODCINEK #48
              </span>
              <div
                style={{
                  width: 96,
                  height: 96,
                  borderRadius: '50%',
                  background: 'linear-gradient(145deg, #22c55e 0%, #16a34a 100%)',
                  boxShadow: '0 8px 24px rgba(34,197,94,0.55)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#ffffff" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
                  <line x1="12" y1="5" x2="12" y2="19" />
                  <polyline points="19 12 12 19 5 12" />
                </svg>
              </div>
            </div>

            <div
              style={{
                fontSize: 32,
                fontWeight: 600,
                color: 'rgba(226,232,255,0.82)',
                textAlign: 'center',
              }}
            >
              Kliknij powiązane wideo poniżej ↓
            </div>
          </div>
        )}
      </div>

      {/* ================================================================= */}
      {/* SPEAKER VIDEO PANEL (Slides smoothly UP from bottom / DOWN away!) */}
      {/* ================================================================= */}
      <div
        style={{
          position: 'absolute',
          top: 960,
          left: 0,
          width: 1080,
          height: 960,
          transform: `translateY(${speakerTranslateY}px)`,
          overflow: 'hidden',
          backgroundColor: '#000',
          borderTop: '2px solid rgba(255,255,255,0.14)',
        }}
      >
        <div
          style={{
            position: 'absolute',
            top: 0,
            left: isPiotrekShot ? 0 : -1080,
            width: 2160,
            height: 960,
            transform: `scale(${subtleZoom})`,
            transformOrigin: isPiotrekShot ? '25% 42%' : '75% 42%',
          }}
        >
          <OffthreadVideo
            src={staticFile('clip.mp4')}
            style={{
              width: 2160,
              height: 1215,
              marginTop: -70,
              objectFit: 'cover',
            }}
          />
        </div>
      </div>

      {/* ================================================================= */}
      {/* CLEAN FROSTED PILL CAPTIONS (Follows seam <-> full-screen!)       */}
      {/* ================================================================= */}
      {activeChunk && (
        <div
          style={{
            position: 'absolute',
            top: captionTop,
            left: 54,
            right: 54,
            display: 'flex',
            justifyContent: 'center',
            zIndex: 30,
          }}
        >
          <div
            style={{
              backgroundColor: 'rgba(15, 16, 26, 0.84)',
              border: '1px solid rgba(255,255,255,0.12)',
              borderRadius: 18,
              padding: '14px 30px',
              display: 'flex',
              flexWrap: 'wrap',
              justifyContent: 'center',
              gap: '8px 20px',
              maxWidth: 940,
            }}
          >
            {activeChunk.words.map((w, idx) => {
              const isSpoken = t >= w.start - 0.04 && t <= w.end + 0.08;
              return (
                <span
                  key={`${w.start}-${idx}`}
                  style={{
                    fontSize: 48,
                    fontWeight: 800,
                    lineHeight: 1.14,
                    color: isSpoken ? '#ffffff' : 'rgba(255,255,255,0.62)',
                    textShadow: isSpoken ? '0 0 18px rgba(167,139,250,0.65)' : 'none',
                  }}
                >
                  {w.text}
                </span>
              );
            })}
          </div>
        </div>
      )}

      {/* Subtle top progress line */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: `${(frame / durationInFrames) * 100}%`,
          height: 5,
          background: 'linear-gradient(90deg, #8b5cf6, #38bdf8)',
          zIndex: 50,
        }}
      />
    </AbsoluteFill>
  );
};
