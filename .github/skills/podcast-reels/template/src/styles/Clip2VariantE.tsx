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
import captionsData from './captions2_tight.json';

type CaptionWord = {
  text: string;
  start: number;
  end: number;
  speaker: 'KAJETAN' | 'PIOTREK';
};

const words = captionsData as CaptionWord[];

const CHUNKS: {words: CaptionWord[]; start: number; end: number; speaker: 'KAJETAN' | 'PIOTREK'}[] = [];
{
  let current: CaptionWord[] = [];
  for (let i = 0; i < words.length; i++) {
    const w = words[i];
    // Skip overlapping tiny interjection "Więc lepiej, żeby..." so Piotrek's "Na wizytówce..." stays crystal clear
    if (w.speaker === 'KAJETAN' && w.start >= 18.0) continue;
    const prev = current[current.length - 1];
    const speakerChanged = prev && prev.speaker !== w.speaker;
    const longPause = prev && w.start - prev.end > 0.45;
    const endsSentence = prev && /[.?!,]$/.test(prev.text) && current.length >= 2;
    const tooLong =
      current.length >= 4 || current.map((x) => x.text).join(' ').length + w.text.length > 26;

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

export type ThemeId = 'amber' | 'lime';

const THEMES: Record<
  ThemeId,
  {
    bgGradient: string;
    orbPrimary: string;
    orbSpike: string;
    accent: string;
    accentSoft: string;
    secondary: string;
    danger: string;
    tile1Bg: string;
    tile1Glow: string;
    tile2Bg: string;
    tile2Glow: string;
    tile3Bg: string;
    tile3Glow: string;
    pillBg: string;
    pillBorder: string;
    pillText: string;
    ctaBg: string;
    ctaText: string;
    captionHighlight: string;
    barTrack: string;
    barFill: string;
  }
> = {
  amber: {
    // Carbon Slate + Electric Amber/Orange + Teal (Better Dev Club energetic tech palette)
    bgGradient: 'radial-gradient(ellipse 85% 58% at 50% 32%, #241910 0%, #12151d 54%, #080a0f 100%)',
    orbPrimary: 'radial-gradient(circle, rgba(255,107,0,0.26) 0%, rgba(255,107,0,0) 70%)',
    orbSpike: 'radial-gradient(circle, rgba(244,63,94,0.32) 0%, rgba(244,63,94,0) 70%)',
    accent: '#ff7a1a',
    accentSoft: '#fbbf24',
    secondary: '#14b8a6',
    danger: '#fb7185',
    tile1Bg: 'linear-gradient(145deg, #ff7a1a 0%, #c2410c 100%)',
    tile1Glow: 'rgba(255,122,26,0.48)',
    tile2Bg: 'linear-gradient(145deg, #14b8a6 0%, #0f766e 100%)',
    tile2Glow: 'rgba(20,184,166,0.45)',
    tile3Bg: 'linear-gradient(145deg, #f59e0b 0%, #b45309 100%)',
    tile3Glow: 'rgba(245,158,11,0.48)',
    pillBg: 'rgba(255,122,26,0.14)',
    pillBorder: 'rgba(255,122,26,0.45)',
    pillText: '#ffedd5',
    ctaBg: 'linear-gradient(135deg, #ff7a1a 0%, #f59e0b 100%)',
    ctaText: '#0b0e14',
    captionHighlight: '#ff9633',
    barTrack: 'rgba(255,255,255,0.12)',
    barFill: 'linear-gradient(90deg, #14b8a6 0%, #f59e0b 55%, #ff5722 100%)',
  },
  lime: {
    // Deep Forest Obsidian + Acid Lime + Cyber Cyan (ultra-modern dev/SaaS palette)
    bgGradient: 'radial-gradient(ellipse 85% 58% at 50% 32%, #0e2a22 0%, #091716 54%, #050a0c 100%)',
    orbPrimary: 'radial-gradient(circle, rgba(163,230,53,0.24) 0%, rgba(163,230,53,0) 70%)',
    orbSpike: 'radial-gradient(circle, rgba(34,211,238,0.32) 0%, rgba(34,211,238,0) 70%)',
    accent: '#a3e635',
    accentSoft: '#d9f99d',
    secondary: '#22d3ee',
    danger: '#fb7185',
    tile1Bg: 'linear-gradient(145deg, #84cc16 0%, #4d7c0f 100%)',
    tile1Glow: 'rgba(132,204,22,0.48)',
    tile2Bg: 'linear-gradient(145deg, #22d3ee 0%, #0284c7 100%)',
    tile2Glow: 'rgba(34,211,238,0.45)',
    tile3Bg: 'linear-gradient(145deg, #10b981 0%, #047857 100%)',
    tile3Glow: 'rgba(16,185,129,0.48)',
    pillBg: 'rgba(163,230,53,0.12)',
    pillBorder: 'rgba(163,230,53,0.45)',
    pillText: '#ecfccb',
    ctaBg: 'linear-gradient(135deg, #a3e635 0%, #22d3ee 100%)',
    ctaText: '#04120e',
    captionHighlight: '#bef264',
    barTrack: 'rgba(255,255,255,0.12)',
    barFill: 'linear-gradient(90deg, #22d3ee 0%, #a3e635 60%, #facc15 100%)',
  },
};

const POWER_WORDS = new Set([
  'konsultingu',
  'juniorem',
  'regularem',
  'regular',
  'kawę',
  'extra',
  'ninja',
  'uber',
  'hiper',
  'mega',
  'sprzedamy',
  'wizytówce',
  'przedstawiony',
]);

const cleanWord = (w: string) => w.toLowerCase().replace(/[^a-ząćęłńóśźż0-9'-]/gi, '');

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
        fontWeight: 800,
        color: '#ffffff',
        letterSpacing: '-0.02em',
        textAlign: 'center',
      }}
    >
      {label}
    </div>
    {sublabel && (
      <div
        style={{
          fontSize: 22,
          fontWeight: 600,
          color: 'rgba(235,240,255,0.72)',
          marginTop: -10,
          textAlign: 'center',
        }}
      >
        {sublabel}
      </div>
    )}
  </div>
);

export const Clip2VariantE: React.FC<{theme: ThemeId}> = ({theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const pal = THEMES[theme];

  const pop = (startSec: number, damping = 14) =>
    spring({
      frame: Math.max(0, Math.round((t - startSec) * fps)),
      fps,
      config: {damping, stiffness: 150, mass: 0.75},
    });

  // Duncan choreography adapted to 24.36s tight cut:
  // 0.0 - 4.55s: HOOK (split: top visual + Piotrek slides up from bottom)
  // 4.55 - 9.15s: FULL-SCREEN TAKEOVER #1 ("Regular = przynieś kawę")
  // 9.15 - 14.95s: FULL-SCREEN TAKEOVER #2 ("Extra Ninja, Uber, Hiper, Mega" + Billing Spike!)
  // 14.95 - 18.50s: PUNCHLINE (split: Kajetan slides up! "Za tyle cię sprzedamy!")
  // 18.50 - 24.36s: CLOSER + GIANT CTA PILL (split: Piotrek slides in! "Na wizytówce masz to mieć")

  const isFullScreenAnim = t >= 4.55 && t < 14.95;

  // Smooth speaker panel slide up/down (0 = hidden below screen, 1 = visible in bottom half)
  let speakerVisibility = 1;
  if (t < 0.45) {
    speakerVisibility = pop(0.05, 16);
  } else if (t >= 4.35 && t < 4.75) {
    speakerVisibility = interpolate(t, [4.35, 4.75], [1, 0], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
  } else if (t >= 4.75 && t < 14.75) {
    speakerVisibility = 0;
  } else if (t >= 14.75 && t < 15.15) {
    speakerVisibility = interpolate(t, [14.75, 15.15], [0, 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
  }

  const activeSpeaker: 'KAJETAN' | 'PIOTREK' = t >= 14.95 && t < 18.35 ? 'KAJETAN' : 'PIOTREK';
  const isPiotrek = activeSpeaker === 'PIOTREK';

  const scene: 'hook' | 'coffeeFull' | 'ninjaFull' | 'punchline' | 'cta' =
    t < 4.55
      ? 'hook'
      : t < 9.15
      ? 'coffeeFull'
      : t < 14.95
      ? 'ninjaFull'
      : t < 19.6
      ? 'punchline'
      : 'cta';

  const glowPulse = 1 + Math.sin(t * 2.8) * 0.08;
  const activeChunk = CHUNKS.find((c) => t >= c.start - 0.04 && t <= c.end + 0.14);

  // Spiking meter for Ninja scene (9.15 -> 14.95s)
  const billingPct = interpolate(t, [9.2, 13.8], [32, 100], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const billingRate = Math.round(interpolate(t, [9.2, 13.8], [140, 450], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  }));

  return (
    <AbsoluteFill
      style={{
        fontFamily: "'Libre Franklin', Inter, system-ui, sans-serif",
        overflow: 'hidden',
        backgroundColor: '#080a0f',
      }}
    >
      <style>{`
        @font-face {
          font-family: 'Libre Franklin';
          src: url('${staticFile('LibreFranklin.ttf')}') format('truetype');
          font-weight: 100 900;
        }
      `}</style>

      {/* REMIXED COLOR STAGE */}
      <AbsoluteFill style={{background: pal.bgGradient}} />
      <div
        style={{
          position: 'absolute',
          top: isFullScreenAnim ? 420 : 110,
          left: '50%',
          width: 760,
          height: 760,
          transform: `translate(-50%, 0) scale(${glowPulse})`,
          borderRadius: '50%',
          background: scene === 'ninjaFull' ? pal.orbSpike : pal.orbPrimary,
          pointerEvents: 'none',
        }}
      />

      {/* TOP / FULL-SCREEN MOTION GRAPHICS STAGE */}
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
        {/* SCENE 1: HOOK (0 - 4.55s) */}
        {scene === 'hook' && (
          <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 38}}>
            <div
              style={{
                padding: '10px 24px',
                borderRadius: 999,
                background: pal.pillBg,
                border: `1.5px solid ${pal.pillBorder}`,
                color: pal.pillText,
                fontSize: 22,
                fontWeight: 700,
                letterSpacing: '0.12em',
                textTransform: 'uppercase',
              }}
            >
              BETTER DEV CLUB · #048
            </div>

            <div
              style={{
                fontSize: 66,
                fontWeight: 900,
                color: '#ffffff',
                textAlign: 'center',
                lineHeight: 1.06,
                letterSpacing: '-0.025em',
                transform: `scale(${pop(0.05)})`,
              }}
            >
              Zasada #1
              <br />
              <span style={{color: pal.accent}}>w konsultingu IT</span>
            </div>

            <div style={{display: 'flex', gap: 34, marginTop: 6}}>
              {/* Junior X */}
              <div
                style={{
                  transform: `scale(${pop(0.8)})`,
                  background: 'rgba(255,255,255,0.06)',
                  border: `2px solid ${t >= 1.7 ? pal.danger : 'rgba(255,255,255,0.14)'}`,
                  borderRadius: 28,
                  padding: '22px 38px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 16,
                }}
              >
                <span style={{fontSize: 38, fontWeight: 900, color: pal.danger}}>✕</span>
                <span
                  style={{
                    fontSize: 34,
                    fontWeight: 800,
                    color: '#ffffff',
                    textDecoration: t >= 1.7 ? 'line-through' : 'none',
                    opacity: t >= 1.7 ? 0.65 : 1,
                  }}
                >
                  Junior
                </span>
              </div>

              {/* Regular X */}
              <div
                style={{
                  transform: `scale(${pop(2.5)})`,
                  opacity: pop(2.5),
                  background: 'rgba(255,255,255,0.06)',
                  border: `2px solid ${t >= 3.4 ? pal.danger : 'rgba(255,255,255,0.14)'}`,
                  borderRadius: 28,
                  padding: '22px 38px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 16,
                }}
              >
                <span style={{fontSize: 38, fontWeight: 900, color: pal.danger}}>✕</span>
                <span
                  style={{
                    fontSize: 34,
                    fontWeight: 800,
                    color: '#ffffff',
                    textDecoration: t >= 3.4 ? 'line-through' : 'none',
                    opacity: t >= 3.4 ? 0.65 : 1,
                  }}
                >
                  Regular
                </span>
              </div>
            </div>
          </div>
        )}

        {/* SCENE 2: FULL-SCREEN TAKEOVER #1 — REGULAR = KAWA (4.55 - 9.15s) */}
        {scene === 'coffeeFull' && (
          <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 54, marginTop: -80}}>
            <div
              style={{
                fontSize: 26,
                fontWeight: 800,
                letterSpacing: '0.18em',
                color: pal.secondary,
                textTransform: 'uppercase',
                opacity: pop(4.6),
              }}
            >
              ROLA REGULARA U KLIENTA
            </div>

            <div style={{transform: `translateY(${Math.sin(t * 4) * 10}px)`}}>
              <AppTile
                label="Regular Dev"
                sublabel="„Przynieś kawę”"
                bg={pal.tile2Bg}
                glow={pal.tile2Glow}
                scale={pop(4.75)}
                opacity={pop(4.75)}
                icon={
                  <svg width="92" height="92" viewBox="0 0 24 24" fill="none" stroke="#ffffff" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M17 8h1a4 4 0 1 1 0 8h-1" />
                    <path d="M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4Z" />
                    <line x1="6" y1="2" x2="6" y2="4" />
                    <line x1="10" y1="2" x2="10" y2="4" />
                    <line x1="14" y1="2" x2="14" y2="4" />
                  </svg>
                }
              />
            </div>

            {/* Clean status card */}
            <div
              style={{
                width: 780,
                borderRadius: 30,
                background: 'rgba(255,255,255,0.06)',
                border: '1.5px solid rgba(255,255,255,0.14)',
                padding: '32px 40px',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                transform: `scale(${pop(5.4)})`,
                opacity: pop(5.4),
              }}
            >
              <div>
                <div style={{fontSize: 22, fontWeight: 700, color: 'rgba(255,255,255,0.58)'}}>
                  STATUS SPRZEDAŻOWY
                </div>
                <div style={{fontSize: 38, fontWeight: 900, color: '#ffffff', marginTop: 6}}>
                  Nie do sprzedania
                </div>
              </div>
              <div
                style={{
                  padding: '14px 28px',
                  borderRadius: 18,
                  background: 'rgba(251,113,133,0.18)',
                  border: `2px solid ${pal.danger}`,
                  fontSize: 28,
                  fontWeight: 900,
                  color: pal.danger,
                }}
              >
                0% MARŻY
              </div>
            </div>
          </div>
        )}

        {/* SCENE 3: FULL-SCREEN TAKEOVER #2 — EXTRA NINJA UBER HIPER MEGA (9.15 - 14.95s) */}
        {scene === 'ninjaFull' && (
          <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 52, marginTop: -90}}>
            <div
              style={{
                fontSize: 26,
                fontWeight: 800,
                letterSpacing: '0.18em',
                color: pal.accent,
                textTransform: 'uppercase',
                opacity: pop(9.2),
              }}
            >
              WYMAGANY POZIOM W OFERCIE
            </div>

            {/* Triangle of 3 Glossy App Tiles popping on each word! */}
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 46}}>
              <AppTile
                label="EXTRA NINJA"
                sublabel="10x Rockstar"
                bg={pal.tile1Bg}
                glow={pal.tile1Glow}
                scale={pop(9.9)}
                opacity={pop(9.9)}
                icon={
                  <svg width="88" height="88" viewBox="0 0 24 24" fill="none" stroke="#ffffff" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
                    <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
                  </svg>
                }
              />

              <div style={{display: 'flex', gap: 140}}>
                <AppTile
                  label="UBER"
                  sublabel="Lead Architect"
                  bg={pal.tile2Bg}
                  glow={pal.tile2Glow}
                  scale={pop(11.1)}
                  opacity={pop(11.1)}
                  icon={
                    <svg width="84" height="84" viewBox="0 0 24 24" fill="none" stroke="#ffffff" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" />
                    </svg>
                  }
                />
                <AppTile
                  label="HIPER MEGA"
                  sublabel="Principal+"
                  bg={pal.tile3Bg}
                  glow={pal.tile3Glow}
                  scale={pop(12.0)}
                  opacity={pop(12.0)}
                  icon={
                    <svg width="84" height="84" viewBox="0 0 24 24" fill="none" stroke="#ffffff" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6" />
                      <path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18" />
                      <path d="M4 22h16" />
                      <path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22" />
                      <path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22" />
                      <path d="M18 2H6v7a6 6 0 0 0 12 0V2Z" />
                    </svg>
                  }
                />
              </div>
            </div>

            {/* Spiking Rate Progress Bar (Duncan's signature meter!) */}
            <div style={{width: 800, marginTop: 18, opacity: pop(9.5)}}>
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'baseline',
                  marginBottom: 14,
                }}
              >
                <span style={{fontSize: 26, fontWeight: 700, color: 'rgba(255,255,255,0.78)'}}>
                  Stawka na fakturze dla klienta
                </span>
                <span style={{fontSize: 40, fontWeight: 900, color: pal.accent}}>
                  {billingRate} PLN / h
                </span>
              </div>
              <div
                style={{
                  width: '100%',
                  height: 28,
                  borderRadius: 999,
                  background: pal.barTrack,
                  overflow: 'hidden',
                  padding: 4,
                }}
              >
                <div
                  style={{
                    width: `${billingPct}%`,
                    height: '100%',
                    borderRadius: 999,
                    background: pal.barFill,
                    boxShadow: `0 0 26px ${pal.tile1Glow}`,
                  }}
                />
              </div>
            </div>
          </div>
        )}

        {/* SCENE 4: PUNCHLINE — KAJETAN SLIDES UP! (14.95 - 19.6s) */}
        {scene === 'punchline' && (
          <div
            style={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: 30,
              transform: `scale(${pop(14.95, 12)})`,
            }}
          >
            <div
              style={{
                padding: '12px 28px',
                borderRadius: 999,
                background: pal.pillBg,
                border: `2px solid ${pal.pillBorder}`,
                fontSize: 24,
                fontWeight: 800,
                color: pal.accent,
                letterSpacing: '0.12em',
                textTransform: 'uppercase',
              }}
            >
              ⚡ REALIA BODY LEASINGU
            </div>

            <div
              style={{
                fontSize: 74,
                fontWeight: 900,
                color: '#ffffff',
                textAlign: 'center',
                lineHeight: 1.05,
                letterSpacing: '-0.03em',
              }}
            >
              „Za tyle cię
              <br />
              <span style={{color: pal.accent}}>sprzedamy!”</span>
            </div>

            {/* Mock Business Card */}
            <div
              style={{
                width: 680,
                borderRadius: 26,
                background: 'linear-gradient(135deg, rgba(255,255,255,0.11), rgba(255,255,255,0.04))',
                border: `1.5px solid ${pal.pillBorder}`,
                padding: '24px 34px',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                boxShadow: `0 20px 50px rgba(0,0,0,0.45)`,
              }}
            >
              <div>
                <div style={{fontSize: 20, fontWeight: 700, color: pal.accentSoft, letterSpacing: '0.1em'}}>
                  WIZYTÓWKA KLIENTA
                </div>
                <div style={{fontSize: 34, fontWeight: 900, color: '#ffffff', marginTop: 4}}>
                  Senior Principal Ninja
                </div>
              </div>
              <div
                style={{
                  fontSize: 24,
                  fontWeight: 800,
                  color: pal.ctaText,
                  background: pal.ctaBg,
                  padding: '10px 20px',
                  borderRadius: 14,
                }}
              >
                EXPERT
              </div>
            </div>
          </div>
        )}

        {/* SCENE 5: GIANT VISUAL CTA PILL (19.6 - 24.36s) */}
        {scene === 'cta' && (
          <div
            style={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: 32,
              transform: `scale(${pop(19.6, 13)})`,
            }}
          >
            <div
              style={{
                fontSize: 28,
                fontWeight: 800,
                color: pal.accentSoft,
                letterSpacing: '0.16em',
                textTransform: 'uppercase',
              }}
            >
              CAŁA ROZMOWA NA KANALE
            </div>

            {/* Giant Visual-Only Pill CTA (Duncan Rogoff pattern, no spoken CTA needed!) */}
            <div
              style={{
                width: 860,
                borderRadius: 999,
                background: pal.ctaBg,
                padding: '30px 44px',
                boxShadow: `0 24px 70px ${pal.tile1Glow}`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <div>
                <div style={{fontSize: 44, fontWeight: 900, color: pal.ctaText, letterSpacing: '-0.02em'}}>
                  Better Dev Club #48
                </div>
                <div style={{fontSize: 24, fontWeight: 700, color: pal.ctaText, opacity: 0.85, marginTop: 4}}>
                  Architektura, AI i realia IT · 45 min
                </div>
              </div>
              <div
                style={{
                  width: 84,
                  height: 84,
                  borderRadius: '50%',
                  background: pal.ctaText,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0,
                }}
              >
                <svg width="38" height="38" viewBox="0 0 24 24" fill={pal.accent}>
                  <polygon points="6 4 20 12 6 20 6 4" />
                </svg>
              </div>
            </div>

            <div
              style={{
                fontSize: 26,
                fontWeight: 700,
                color: 'rgba(255,255,255,0.82)',
              }}
            >
              Kliknij powiązane wideo poniżej ↓
            </div>
          </div>
        )}
      </div>

      {/* ================================================================= */}
      {/* SPEAKER PANEL SLIDING UP FROM BOTTOM (Duncan Rogoff signature!)   */}
      {/* ================================================================= */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: interpolate(speakerVisibility, [0, 1], [1920, 960]),
          height: 960,
          overflow: 'hidden',
          borderTopLeftRadius: 42,
          borderTopRightRadius: 42,
          boxShadow: '0 -24px 60px rgba(0,0,0,0.65)',
          borderTop: `3px solid ${pal.pillBorder}`,
          backgroundColor: '#000',
        }}
      >
        <OffthreadVideo
          src={staticFile('clip2_tight.mp4')}
          style={{
            position: 'absolute',
            top: 0,
            left: isPiotrek ? 0 : -1140,
            width: 2280,
            height: 1280,
            objectFit: 'cover',
            transform: `translate(${isPiotrek ? -30 : 30}px, -135px)`,
          }}
        />
        {/* Bottom dark gradient for crisp caption contrast */}
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            bottom: 0,
            height: 360,
            background: 'linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(0,0,0,0.82) 100%)',
          }}
        />
      </div>

      {/* ================================================================= */}
      {/* CLEAN DYNAMIC CAPTIONS (Always visible, moves neatly with layout) */}
      {/* ================================================================= */}
      {activeChunk && (
        <div
          style={{
            position: 'absolute',
            left: 60,
            right: 60,
            bottom: isFullScreenAnim ? 260 : 185,
            display: 'flex',
            flexWrap: 'wrap',
            justifyContent: 'center',
            alignItems: 'baseline',
            columnGap: 16,
            rowGap: 8,
            textAlign: 'center',
          }}
        >
          {activeChunk.words.map((w, idx) => {
            const isCurrent = t >= w.start - 0.04 && t <= w.end + 0.08;
            const isPower = POWER_WORDS.has(cleanWord(w.text));
            return (
              <span
                key={idx}
                style={{
                  display: 'inline-block',
                  fontSize: isPower ? 64 : 58,
                  fontWeight: 900,
                  letterSpacing: '-0.02em',
                  lineHeight: 1.12,
                  color: isCurrent || isPower ? pal.captionHighlight : '#ffffff',
                  textShadow: '0 6px 22px rgba(0,0,0,0.92), 0 2px 4px rgba(0,0,0,0.95)',
                  transform: `scale(${isCurrent ? 1.08 : 1})`,
                }}
              >
                {w.text}
              </span>
            );
          })}
        </div>
      )}
    </AbsoluteFill>
  );
};
