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

const CHUNKS: {words: CaptionWord[]; start: number; end: number; speaker: 'KAJETAN' | 'PIOTREK'}[] = [];
{
  let current: CaptionWord[] = [];
  for (let i = 0; i < words.length; i++) {
    const w = words[i];
    const prev = current[current.length - 1];
    const speakerChanged = prev && prev.speaker !== w.speaker;
    const longPause = prev && w.start - prev.end > 0.5;
    const endsSentence = prev && /[.?!,]$/.test(prev.text) && current.length >= 3;
    const tooLong =
      current.length >= 6 || current.map((x) => x.text).join(' ').length + w.text.length > 38;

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

const getActiveSpeaker = (t: number): 'KAJETAN' | 'PIOTREK' => {
  for (let i = words.length - 1; i >= 0; i--) {
    if (words[i].start <= t + 0.08) {
      return words[i].speaker;
    }
  }
  return 'KAJETAN';
};

// Short punchy seam labels synced to clip beats (like Chase AI's "AND HERE'S" / "VISUAL AID")
const SEAM_BEATS: {start: number; end: number; label: string}[] = [
  {start: 0, end: 5.5, label: 'PRODUKT VS SH'},
  {start: 5.5, end: 12.0, label: 'PROSTA ZASADA'},
  {start: 12.0, end: 19.5, label: 'CIĘŻKIE W UTRZYMANIU'},
  {start: 19.5, end: 25.0, label: 'MARZENIE SH'},
  {start: 25.0, end: 31.0, label: 'KOGO CYTUJESZ?!'},
  {start: 31.0, end: 40.0, label: 'LICZĄ SIĘ GODZINY'},
  {start: 40.0, end: 52.0, label: 'KONFLIKT INTERESÓW'},
  {start: 52.0, end: 61.0, label: 'ODCINEK #48'},
];

// Pixel-art cloud SVG
const PixelCloud: React.FC<{x: number; y: number; scale?: number}> = ({x, y, scale = 1}) => (
  <svg
    width={140 * scale}
    height={60 * scale}
    viewBox="0 0 140 60"
    style={{position: 'absolute', left: x, top: y, imageRendering: 'pixelated'}}
  >
    <rect x="40" y="0" width="50" height="15" fill="#ffffff" />
    <rect x="20" y="15" width="95" height="15" fill="#ffffff" />
    <rect x="5" y="30" width="130" height="15" fill="#ffffff" />
    <rect x="20" y="45" width="100" height="12" fill="#dbeafe" />
  </svg>
);

// Cute 8-bit dev-bot mascot (Claude-inspired pixel character with walking legs)
const PixelMascot: React.FC<{
  x: number;
  bottom: number;
  frame: number;
  color?: string;
  flip?: boolean;
}> = ({x, bottom, frame, color = '#d97757', flip = false}) => {
  const step = Math.floor(frame / 6) % 2;
  const bob = step === 0 ? 0 : -4;
  return (
    <svg
      width="112"
      height="92"
      viewBox="0 0 112 92"
      style={{
        position: 'absolute',
        left: x,
        bottom: bottom + bob,
        transform: flip ? 'scaleX(-1)' : undefined,
        imageRendering: 'pixelated',
      }}
    >
      {/* Arms */}
      <rect x="0" y="34" width="16" height="14" fill={color} />
      <rect x="96" y="34" width="16" height="14" fill={color} />
      {/* Body */}
      <rect x="16" y="10" width="80" height="54" fill={color} />
      {/* Eyes */}
      <rect x="32" y="24" width="10" height="14" fill="#1e1b2e" />
      <rect x="70" y="24" width="10" height="14" fill="#1e1b2e" />
      {/* Legs alternating for walk cycle */}
      <rect x="24" y="64" width="10" height={step === 0 ? 22 : 14} fill={color} />
      <rect x="40" y="64" width="10" height={step === 0 ? 14 : 22} fill={color} />
      <rect x="62" y="64" width="10" height={step === 0 ? 22 : 14} fill={color} />
      <rect x="78" y="64" width="10" height={step === 0 ? 14 : 22} fill={color} />
    </svg>
  );
};

export const VariantKPixel8Bit: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  const activeSpeaker = getActiveSpeaker(t);
  const isPiotrek = activeSpeaker === 'PIOTREK';

  const activeChunk = CHUNKS.find((c) => t >= c.start - 0.05 && t <= c.end + 0.12);
  const activeSeam =
    SEAM_BEATS.find((b) => t >= b.start && t < b.end)?.label ?? 'BETTER DEV CLUB';

  // Cloud drift
  const cloud1X = ((frame * 0.7) % 1260) - 160;
  const cloud2X = ((frame * 0.45 + 620) % 1260) - 160;
  const cloud3X = ((frame * 0.55 + 980) % 1260) - 160;

  // Mascot walking along the top grass line
  const mascotX = 480 + Math.sin(t * 0.85) * 180;
  const showSecondMascot = t >= 24.5 && t < 35.0;

  // Board scenes in top half
  const scene: 'LIST' | 'TRAP' | 'PUNCHLINE' | 'COMPARE' | 'CTA' =
    t < 12.0
      ? 'LIST'
      : t < 25.0
      ? 'TRAP'
      : t < 34.0
      ? 'PUNCHLINE'
      : t < 52.0
      ? 'COMPARE'
      : 'CTA';

  const monoFont = '"JetBrains Mono", "Cascadia Code", Consolas, "Courier New", monospace';

  // Pixel box helper styles
  const pixelCard: React.CSSProperties = {
    backgroundColor: '#fffdf5',
    border: '4px solid #1e293b',
    boxShadow: '7px 7px 0 #1e293b',
    fontFamily: monoFont,
  };

  return (
    <AbsoluteFill style={{backgroundColor: '#111827', overflow: 'hidden'}}>
      {/* ==================== TOP HALF: 8-BIT MARIO / RETRO DEV WORLD (0..960px) ==================== */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: 960,
          backgroundColor: '#5c94fc',
          overflow: 'hidden',
        }}
      >
        {/* Drifting Pixel Clouds */}
        <PixelCloud x={cloud1X} y={115} scale={1.15} />
        <PixelCloud x={cloud2X} y={295} scale={0.9} />
        <PixelCloud x={cloud3X} y={705} scale={1.05} />

        {/* Top-left episode pixel badge */}
        <div
          style={{
            position: 'absolute',
            top: 64,
            left: 56,
            padding: '10px 20px',
            backgroundColor: '#1e293b',
            color: '#fffdf5',
            fontFamily: monoFont,
            fontSize: 22,
            fontWeight: 800,
            letterSpacing: '0.06em',
            boxShadow: '5px 5px 0 rgba(0,0,0,0.28)',
          }}
        >
          BETTER DEV CLUB · #048
        </div>

        {/* SCENE 1: 0-12s — Numbered Checklist (exact Chase AI vibe!) */}
        {scene === 'LIST' && (
          <div style={{position: 'absolute', top: 150, left: 56, right: 56}}>
            <div
              style={{
                ...pixelCard,
                display: 'inline-flex',
                alignItems: 'center',
                gap: 16,
                padding: '18px 28px',
                marginBottom: 32,
              }}
            >
              <span style={{fontSize: 46, fontWeight: 900, color: '#ea580c'}}>04</span>
              <span style={{fontSize: 42, fontWeight: 900, color: '#0f172a'}}>
                zasady IT vs biznes
              </span>
            </div>

            <div
              style={{
                display: 'grid',
                gridTemplateColumns: '1fr 1fr',
                gap: 20,
              }}
            >
              {[
                {num: '1', text: 'Kod = koszt', activeAt: 0.5},
                {num: '2', text: 'Produkt = prostota', activeAt: 2.5},
                {num: '3', text: 'SH = godziny', activeAt: 5.0},
                {num: '4', text: 'Utrzymanie = $$$', activeAt: 7.5},
                {num: '5', text: 'Over-engineering', activeAt: 9.0},
                {num: '6', text: 'Kto za to płaci?', activeAt: 10.2},
              ].map((item, idx) => {
                const isLit = t >= item.activeAt;
                return (
                  <div
                    key={idx}
                    style={{
                      ...pixelCard,
                      padding: '20px 22px',
                      display: 'flex',
                      alignItems: 'center',
                      gap: 18,
                      backgroundColor: isLit ? '#fffdf5' : '#e2e8f0',
                      transform: isLit ? 'translate(0, 0)' : 'translate(0, 6px)',
                      opacity: isLit ? 1 : 0.72,
                    }}
                  >
                    <span style={{fontSize: 34, fontWeight: 900, color: '#ea580c'}}>
                      {item.num}
                    </span>
                    <span style={{fontSize: 28, fontWeight: 800, color: '#0f172a'}}>
                      {item.text}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* SCENE 2: 12-25s — Feature Card + Retro Diagram Window (Screenshot 2 vibe!) */}
        {scene === 'TRAP' && (
          <div style={{position: 'absolute', top: 145, left: 56, right: 56}}>
            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                marginBottom: 26,
              }}
            >
              <div style={{...pixelCard, padding: '16px 26px', display: 'flex', gap: 14}}>
                <span style={{fontSize: 40, fontWeight: 900, color: '#ea580c'}}>!</span>
                <span style={{fontSize: 38, fontWeight: 900, color: '#0f172a'}}>
                  Software House
                </span>
              </div>
              <div
                style={{
                  backgroundColor: '#ea580c',
                  border: '4px solid #1e293b',
                  boxShadow: '5px 5px 0 #1e293b',
                  padding: '12px 20px',
                  fontFamily: monoFont,
                  fontSize: 24,
                  fontWeight: 900,
                  color: '#ffffff',
                }}
              >
                CIĘŻKIE W UTRZYMANIU
              </div>
            </div>

            {/* Retro Browser / Whiteboard Window */}
            <div style={{...pixelCard, padding: 0, overflow: 'hidden'}}>
              {/* Window title bar */}
              <div
                style={{
                  backgroundColor: '#e2e8f0',
                  borderBottom: '4px solid #1e293b',
                  padding: '12px 20px',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  fontSize: 22,
                  fontWeight: 800,
                  color: '#334155',
                }}
              >
                <span>● ● ●  billing-loop.exe</span>
                <span style={{color: '#ea580c'}}>
                  +{Math.floor(interpolate(t, [12, 25], [120, 960]))}h
                </span>
              </div>

              {/* Inside flow */}
              <div
                style={{
                  padding: '38px 28px',
                  backgroundImage:
                    'radial-gradient(#cbd5e1 2px, transparent 2px)',
                  backgroundSize: '24px 24px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  gap: 12,
                }}
              >
                {[
                  {title: 'KLIENT', sub: 'chce MVP', bg: '#dbeafe'},
                  {title: 'ZŁOŻONY KOD', sub: 'ciężki fix', bg: '#fef08a'},
                  {title: 'UTRZYMANIE', sub: 'kolejne h', bg: '#fed7aa'},
                  {title: 'FAKTURA', sub: '$$$ / msc', bg: '#bbf7d0'},
                ].map((box, idx) => {
                  const activeStep = Math.floor((t - 12) / 1.4) % 4 === idx;
                  return (
                    <React.Fragment key={idx}>
                      <div
                        style={{
                          flex: 1,
                          backgroundColor: box.bg,
                          border: '3px solid #1e293b',
                          boxShadow: activeStep ? '6px 6px 0 #ea580c' : '4px 4px 0 #1e293b',
                          padding: '20px 10px',
                          textAlign: 'center',
                          transform: activeStep ? 'translateY(-8px)' : 'none',
                        }}
                      >
                        <div style={{fontSize: 22, fontWeight: 900, color: '#0f172a'}}>
                          {box.title}
                        </div>
                        <div style={{fontSize: 18, fontWeight: 700, color: '#475569', marginTop: 8}}>
                          {box.sub}
                        </div>
                      </div>
                      {idx < 3 && (
                        <div style={{fontSize: 32, fontWeight: 900, color: '#1e293b'}}>→</div>
                      )}
                    </React.Fragment>
                  );
                })}
              </div>
            </div>
          </div>
        )}

        {/* SCENE 3: 25-34s — Boss-Fight / Punchline Card ("Kogo cytujesz?!") */}
        {scene === 'PUNCHLINE' && (
          <div
            style={{
              position: 'absolute',
              top: 210,
              left: 64,
              right: 64,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: 28,
            }}
          >
            <div
              style={{
                backgroundColor: '#ea580c',
                border: '4px solid #1e293b',
                boxShadow: '6px 6px 0 #1e293b',
                padding: '12px 26px',
                fontFamily: monoFont,
                fontSize: 28,
                fontWeight: 900,
                color: '#ffffff',
              }}
            >
              PLAYER 2 JOINED! (PIOTREK)
            </div>
            <div
              style={{
                ...pixelCard,
                padding: '44px 48px',
                textAlign: 'center',
                width: '100%',
                transform: `scale(${spring({
                  frame: Math.max(0, Math.round((t - 25.0) * fps)),
                  fps,
                  config: {damping: 12, stiffness: 180},
                })})`,
              }}
            >
              <div style={{fontSize: 66, fontWeight: 900, color: '#0f172a', lineHeight: 1.1}}>
                „KOGO CYTUJESZ?!”
              </div>
              <div style={{fontSize: 30, fontWeight: 700, color: '#ea580c', marginTop: 18}}>
                Ciężkie w utrzymaniu = marzenie software house’u?
              </div>
            </div>
          </div>
        )}

        {/* SCENE 4: 34-52s — 8-Bit RPG Stat Bars Comparison */}
        {scene === 'COMPARE' && (
          <div style={{position: 'absolute', top: 155, left: 56, right: 56}}>
            <div
              style={{
                ...pixelCard,
                display: 'inline-block',
                padding: '14px 26px',
                marginBottom: 28,
                fontSize: 36,
                fontWeight: 900,
                color: '#0f172a',
              }}
            >
              STATYSTYKI MODELU BIZNESOWEGO
            </div>

            <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24}}>
              {/* Produkt */}
              <div style={{...pixelCard, padding: '26px 24px'}}>
                <div style={{fontSize: 32, fontWeight: 900, color: '#16a34a', marginBottom: 20}}>
                  ★ FIRMA PRODUKTOWA
                </div>
                {[
                  {label: 'PROSTOTA', blocks: 9, color: '#22c55e'},
                  {label: 'UTRZYMANIE', blocks: 3, color: '#3b82f6'},
                  {label: 'CEL: WYNIK', blocks: 10, color: '#22c55e'},
                ].map((s, i) => (
                  <div key={i} style={{marginBottom: 16}}>
                    <div style={{fontSize: 20, fontWeight: 800, color: '#0f172a', marginBottom: 6}}>
                      {s.label}
                    </div>
                    <div style={{display: 'flex', gap: 5}}>
                      {Array.from({length: 10}).map((_, b) => (
                        <div
                          key={b}
                          style={{
                            flex: 1,
                            height: 22,
                            backgroundColor: b < s.blocks ? s.color : '#e2e8f0',
                            border: '2px solid #1e293b',
                          }}
                        />
                      ))}
                    </div>
                  </div>
                ))}
              </div>

              {/* Software House */}
              <div style={{...pixelCard, padding: '26px 24px'}}>
                <div style={{fontSize: 32, fontWeight: 900, color: '#ea580c', marginBottom: 20}}>
                  ⚡ SOFTWARE HOUSE
                </div>
                {[
                  {label: 'ZŁOŻONOŚĆ', blocks: 9, color: '#f97316'},
                  {label: 'GODZINY', blocks: 10, color: '#ef4444'},
                  {label: 'CEL: T&M', blocks: 9, color: '#f59e0b'},
                ].map((s, i) => (
                  <div key={i} style={{marginBottom: 16}}>
                    <div style={{fontSize: 20, fontWeight: 800, color: '#0f172a', marginBottom: 6}}>
                      {s.label}
                    </div>
                    <div style={{display: 'flex', gap: 5}}>
                      {Array.from({length: 10}).map((_, b) => (
                        <div
                          key={b}
                          style={{
                            flex: 1,
                            height: 22,
                            backgroundColor: b < s.blocks ? s.color : '#e2e8f0',
                            border: '2px solid #1e293b',
                          }}
                        />
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* SCENE 5: 52-60.8s — 8-Bit Level Complete CTA */}
        {scene === 'CTA' && (
          <div
            style={{
              position: 'absolute',
              top: 195,
              left: 64,
              right: 64,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: 24,
            }}
          >
            <div
              style={{
                backgroundColor: '#22c55e',
                border: '4px solid #1e293b',
                boxShadow: '6px 6px 0 #1e293b',
                padding: '10px 26px',
                fontFamily: monoFont,
                fontSize: 26,
                fontWeight: 900,
                color: '#0f172a',
              }}
            >
              ★ LEVEL COMPLETE ★
            </div>
            <div style={{...pixelCard, padding: '40px 44px', textAlign: 'center', width: '100%'}}>
              <div style={{fontSize: 48, fontWeight: 900, color: '#0f172a', lineHeight: 1.15}}>
                BETTER DEV CLUB #48
              </div>
              <div style={{fontSize: 28, fontWeight: 700, color: '#475569', marginTop: 14}}>
                Pełna rozmowa o produktach, AI i software house’ach
              </div>
              <div
                style={{
                  marginTop: 28,
                  display: 'inline-block',
                  backgroundColor: '#ea580c',
                  border: '4px solid #1e293b',
                  boxShadow: '5px 5px 0 #1e293b',
                  padding: '16px 34px',
                  fontSize: 30,
                  fontWeight: 900,
                  color: '#ffffff',
                }}
              >
                ▶ OGLĄDAJ CAŁY ODCINEK ↓
              </div>
            </div>
          </div>
        )}

        {/* Walking 8-bit Pixel Mascots standing right on the grass line */}
        <PixelMascot x={mascotX} bottom={50} frame={frame} color="#d97757" />
        {showSecondMascot && (
          <PixelMascot x={780} bottom={50} frame={frame + 4} color="#2563eb" flip />
        )}

        {/* Pixel Grass + Brick Ground Divider right at bottom of top half */}
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            bottom: 36,
            height: 18,
            backgroundColor: '#22c55e',
            borderTop: '4px solid #15803d',
            borderBottom: '4px solid #15803d',
          }}
        />
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            bottom: 0,
            height: 36,
            backgroundColor: '#c96b3b',
            backgroundImage:
              'repeating-linear-gradient(90deg, #9a4a24 0px, #9a4a24 4px, transparent 4px, transparent 48px)',
            borderBottom: '4px solid #1e293b',
          }}
        />
      </div>

      {/* ==================== BOTTOM HALF: TALKING HEAD VIDEO (960..1920px) ==================== */}
      <div
        style={{
          position: 'absolute',
          top: 960,
          left: 0,
          right: 0,
          bottom: 0,
          overflow: 'hidden',
          backgroundColor: '#0f172a',
        }}
      >
        <OffthreadVideo
          src={staticFile('clip.mp4')}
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

        {/* Subtle bottom gradient for captions */}
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            bottom: 0,
            height: 320,
            background: 'linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(0,0,0,0.72) 100%)',
          }}
        />

        {/* Clean dark-translucent bottom subtitle box (exact Chase AI style!) */}
        {activeChunk && (
          <div
            style={{
              position: 'absolute',
              left: 72,
              right: 72,
              bottom: 185,
              display: 'flex',
              justifyContent: 'center',
            }}
          >
            <div
              style={{
                backgroundColor: 'rgba(15, 23, 42, 0.78)',
                padding: '18px 28px',
                borderRadius: 12,
                textAlign: 'center',
                maxWidth: 920,
              }}
            >
              <span
                style={{
                  fontFamily: 'Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
                  fontSize: 42,
                  fontWeight: 700,
                  color: '#ffffff',
                  lineHeight: 1.3,
                }}
              >
                {activeChunk.words.map((w) => w.text).join(' ')}
              </span>
            </div>
          </div>
        )}
      </div>

      {/* ==================== CENTER SEAM PILL ("AND HERE'S" / "VISUAL AID") ==================== */}
      <div
        style={{
          position: 'absolute',
          top: 922,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
          pointerEvents: 'none',
        }}
      >
        <div
          style={{
            backgroundColor: '#fffdf5',
            border: '4px solid #1e293b',
            boxShadow: '6px 6px 0 #1e293b',
            padding: '12px 32px',
            fontFamily: monoFont,
            fontSize: 34,
            fontWeight: 900,
            color: '#0f172a',
            letterSpacing: '0.06em',
          }}
        >
          {activeSeam}
        </div>
      </div>
    </AbsoluteFill>
  );
};
