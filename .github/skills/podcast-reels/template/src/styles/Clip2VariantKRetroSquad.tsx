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
    if (w.speaker === 'KAJETAN' && w.start >= 18.0) continue;
    const prev = current[current.length - 1];
    const speakerChanged = prev && prev.speaker !== w.speaker;
    const longPause = prev && w.start - prev.end > 0.45;
    const endsSentence = prev && /[.?!,]$/.test(prev.text) && current.length >= 2;
    const tooLong =
      current.length >= 5 || current.map((x) => x.text).join(' ').length + w.text.length > 34;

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

const SEAM_BEATS: {start: number; end: number; label: string}[] = [
  {start: 0, end: 4.55, label: 'ZASADA #1'},
  {start: 4.55, end: 9.15, label: 'ROLA REGULARA'},
  {start: 9.15, end: 14.95, label: 'NINJA / UBER / MEGA'},
  {start: 14.95, end: 19.6, label: 'ZA TYLE SPRZEDAMY'},
  {start: 19.6, end: 25.0, label: 'NA WIZYTÓWCE'},
];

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

// 1) 8-bit GitHub Octocat (Ośmiorniczka z GitHuba!)
const PixelOctocat: React.FC<{x: number; bottom: number; frame: number; flip?: boolean}> = ({
  x,
  bottom,
  frame,
  flip = false,
}) => {
  const step = Math.floor(frame / 6) % 2;
  const bob = step === 0 ? 0 : -4;
  return (
    <svg
      width="116"
      height="104"
      viewBox="0 0 116 104"
      style={{
        position: 'absolute',
        left: x,
        bottom: bottom + bob,
        transform: flip ? 'scaleX(-1)' : undefined,
        imageRendering: 'pixelated',
      }}
    >
      {/* Cat ears */}
      <rect x="20" y="4" width="16" height="14" fill="#18181b" />
      <rect x="80" y="4" width="16" height="14" fill="#18181b" />
      <rect x="24" y="10" width="8" height="8" fill="#a855f7" />
      <rect x="84" y="10" width="8" height="8" fill="#a855f7" />
      {/* Round-ish pixel head */}
      <rect x="16" y="16" width="84" height="52" fill="#18181b" />
      <rect x="24" y="10" width="68" height="8" fill="#18181b" />
      {/* Face patch */}
      <rect x="28" y="32" width="60" height="28" fill="#fde6d2" />
      {/* Eyes */}
      <rect x="38" y="38" width="10" height="12" fill="#18181b" />
      <rect x="68" y="38" width="10" height="12" fill="#18181b" />
      <rect x="40" y="40" width="4" height="4" fill="#ffffff" />
      <rect x="70" y="40" width="4" height="4" fill="#ffffff" />
      {/* Cute nose */}
      <rect x="55" y="48" width="6" height="4" fill="#e11d48" />
      {/* Octopus tentacles wiggling! */}
      <rect x="14" y="68" width="12" height={step === 0 ? 24 : 16} fill="#18181b" />
      <rect x="34" y="68" width="12" height={step === 0 ? 18 : 28} fill="#18181b" />
      <rect x="52" y="68" width="12" height={step === 0 ? 28 : 18} fill="#18181b" />
      <rect x="70" y="68" width="12" height={step === 0 ? 18 : 28} fill="#18181b" />
      <rect x="90" y="68" width="12" height={step === 0 ? 24 : 16} fill="#18181b" />
      {/* Little purple suction tips */}
      <rect x="14" y={step === 0 ? 88 : 80} width="12" height="5" fill="#a855f7" />
      <rect x="52" y={step === 0 ? 92 : 82} width="12" height="5" fill="#a855f7" />
      <rect x="90" y={step === 0 ? 88 : 80} width="12" height="5" fill="#a855f7" />
    </svg>
  );
};

// 2) 8-bit OpenAI / Codex Bot (biało-szmaragdowy pixel-bot z wizjerem)
const PixelCodexBot: React.FC<{x: number; bottom: number; frame: number; flip?: boolean}> = ({
  x,
  bottom,
  frame,
  flip = false,
}) => {
  const step = Math.floor((frame + 3) / 6) % 2;
  const bob = step === 0 ? 0 : -4;
  return (
    <svg
      width="108"
      height="100"
      viewBox="0 0 108 100"
      style={{
        position: 'absolute',
        left: x,
        bottom: bottom + bob,
        transform: flip ? 'scaleX(-1)' : undefined,
        imageRendering: 'pixelated',
      }}
    >
      {/* Antenna */}
      <rect x="50" y="0" width="8" height="12" fill="#10a37f" />
      <rect x="46" y="0" width="16" height="6" fill="#34d399" />
      {/* White bot head/body */}
      <rect x="18" y="12" width="72" height="58" fill="#f8fafc" />
      <rect x="14" y="16" width="80" height="50" fill="#f8fafc" />
      {/* Pixel outline feel */}
      <rect x="18" y="12" width="72" height="4" fill="#0f172a" />
      <rect x="18" y="66" width="72" height="4" fill="#0f172a" />
      {/* Dark emerald visor with glowing cyan eyes */}
      <rect x="26" y="24" width="56" height="22" fill="#0f172a" />
      <rect x="34" y="30" width="12" height="10" fill="#10a37f" />
      <rect x="62" y="30" width="12" height="10" fill="#10a37f" />
      <rect x="36" y="32" width="4" height="4" fill="#a7f3d0" />
      <rect x="64" y="32" width="4" height="4" fill="#a7f3d0" />
      {/* Chest badge (>_) */}
      <rect x="36" y="52" width="36" height="10" fill="#10a37f" />
      <rect x="42" y="55" width="8" height="4" fill="#ffffff" />
      <rect x="54" y="55" width="12" height="4" fill="#ffffff" />
      {/* Arms */}
      <rect x="4" y="36" width="10" height="18" fill="#10a37f" />
      <rect x="94" y="36" width="10" height="18" fill="#10a37f" />
      {/* Walking feet */}
      <rect x="28" y="70" width="14" height={step === 0 ? 24 : 16} fill="#0f172a" />
      <rect x="66" y="70" width="14" height={step === 0 ? 16 : 24} fill="#0f172a" />
      <rect x="26" y={step === 0 ? 90 : 82} width="18" height="6" fill="#10a37f" />
      <rect x="64" y={step === 0 ? 82 : 90} width="18" height="6" fill="#10a37f" />
    </svg>
  );
};

// 3) 8-bit Claude-style terracotta pixel bot
const PixelClaudeBot: React.FC<{x: number; bottom: number; frame: number; flip?: boolean}> = ({
  x,
  bottom,
  frame,
  flip = false,
}) => {
  const step = Math.floor((frame + 5) / 6) % 2;
  const bob = step === 0 ? 0 : -4;
  return (
    <svg
      width="104"
      height="88"
      viewBox="0 0 112 92"
      style={{
        position: 'absolute',
        left: x,
        bottom: bottom + bob,
        transform: flip ? 'scaleX(-1)' : undefined,
        imageRendering: 'pixelated',
      }}
    >
      <rect x="0" y="34" width="16" height="14" fill="#d97757" />
      <rect x="96" y="34" width="16" height="14" fill="#d97757" />
      <rect x="16" y="10" width="80" height="54" fill="#d97757" />
      <rect x="32" y="24" width="10" height="14" fill="#1e1b2e" />
      <rect x="70" y="24" width="10" height="14" fill="#1e1b2e" />
      <rect x="24" y="64" width="10" height={step === 0 ? 22 : 14} fill="#d97757" />
      <rect x="40" y="64" width="10" height={step === 0 ? 14 : 22} fill="#d97757" />
      <rect x="62" y="64" width="10" height={step === 0 ? 22 : 14} fill="#d97757" />
      <rect x="78" y="64" width="10" height={step === 0 ? 14 : 22} fill="#d97757" />
    </svg>
  );
};

export const Clip2VariantKRetroSquad: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  const activeSpeaker: 'KAJETAN' | 'PIOTREK' = t >= 14.95 && t < 18.35 ? 'KAJETAN' : 'PIOTREK';
  const isPiotrek = activeSpeaker === 'PIOTREK';

  const activeChunk = CHUNKS.find((c) => t >= c.start - 0.04 && t <= c.end + 0.14);
  const activeSeam =
    SEAM_BEATS.find((b) => t >= b.start && t < b.end)?.label ?? 'BETTER DEV CLUB';

  const cloud1X = ((frame * 0.8) % 1260) - 160;
  const cloud2X = ((frame * 0.5 + 580) % 1260) - 160;
  const cloud3X = ((frame * 0.65 + 940) % 1260) - 160;

  // All 3 mascots patrolling along the grass line!
  const octocatX = 110 + Math.sin(t * 1.1) * 70;
  const codexX = 485 + Math.cos(t * 0.95) * 85;
  const claudeX = 845 + Math.sin(t * 1.2 + 1.5) * 65;

  const scene: 'RULES' | 'COFFEE' | 'NINJA' | 'SELL' | 'CTA' =
    t < 4.55
      ? 'RULES'
      : t < 9.15
      ? 'COFFEE'
      : t < 14.95
      ? 'NINJA'
      : t < 19.6
      ? 'SELL'
      : 'CTA';

  const monoFont = '"JetBrains Mono", "Cascadia Code", Consolas, "Courier New", monospace';

  const pixelCard: React.CSSProperties = {
    backgroundColor: '#fffdf5',
    border: '4px solid #1e293b',
    boxShadow: '7px 7px 0 #1e293b',
    fontFamily: monoFont,
  };

  return (
    <AbsoluteFill style={{backgroundColor: '#111827', overflow: 'hidden'}}>
      {/* TOP HALF: 8-BIT SKY + MULTI-TOOL DEV SQUAD (0..960px) */}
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
        <PixelCloud x={cloud1X} y={110} scale={1.15} />
        <PixelCloud x={cloud2X} y={285} scale={0.9} />
        <PixelCloud x={cloud3X} y={660} scale={1.0} />

        {/* Episode badge */}
        <div
          style={{
            position: 'absolute',
            top: 62,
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

        {/* SCENE 1: 0 - 4.55s — Zasada #1 w konsultingu */}
        {scene === 'RULES' && (
          <div style={{position: 'absolute', top: 155, left: 56, right: 56}}>
            <div style={{...pixelCard, display: 'inline-flex', gap: 16, padding: '18px 28px', marginBottom: 30}}>
              <span style={{fontSize: 44, fontWeight: 900, color: '#ea580c'}}>01</span>
              <span style={{fontSize: 40, fontWeight: 900, color: '#0f172a'}}>
                Zasady konsultingu IT
              </span>
            </div>

            <div style={{display: 'flex', flexDirection: 'column', gap: 22}}>
              <div
                style={{
                  ...pixelCard,
                  padding: '26px 30px',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  backgroundColor: t >= 1.7 ? '#fee2e2' : '#fffdf5',
                }}
              >
                <span style={{fontSize: 38, fontWeight: 900, color: '#0f172a'}}>
                  1. JUNIOR DEVELOPER
                </span>
                <span
                  style={{
                    backgroundColor: '#ef4444',
                    color: '#ffffff',
                    padding: '8px 18px',
                    border: '3px solid #1e293b',
                    fontSize: 28,
                    fontWeight: 900,
                  }}
                >
                  ✕ ZAKAZ
                </span>
              </div>

              <div
                style={{
                  ...pixelCard,
                  padding: '26px 30px',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  backgroundColor: t >= 3.4 ? '#fee2e2' : '#fffdf5',
                  opacity: t >= 2.4 ? 1 : 0.45,
                }}
              >
                <span style={{fontSize: 38, fontWeight: 900, color: '#0f172a'}}>
                  2. REGULAR DEVELOPER
                </span>
                <span
                  style={{
                    backgroundColor: '#ef4444',
                    color: '#ffffff',
                    padding: '8px 18px',
                    border: '3px solid #1e293b',
                    fontSize: 28,
                    fontWeight: 900,
                  }}
                >
                  ✕ TEŻ NIE
                </span>
              </div>
            </div>
          </div>
        )}

        {/* SCENE 2: 4.55 - 9.15s — Regular = przynieś kawę */}
        {scene === 'COFFEE' && (
          <div style={{position: 'absolute', top: 165, left: 56, right: 56}}>
            <div style={{...pixelCard, padding: 0, overflow: 'hidden'}}>
              <div
                style={{
                  backgroundColor: '#e2e8f0',
                  borderBottom: '4px solid #1e293b',
                  padding: '12px 22px',
                  display: 'flex',
                  justifyContent: 'space-between',
                  fontSize: 22,
                  fontWeight: 800,
                  color: '#334155',
                }}
              >
                <span>● ● ●  consulting-roles.exe</span>
                <span style={{color: '#ea580c'}}>LVL 2: REGULAR</span>
              </div>
              <div
                style={{
                  padding: '44px 36px',
                  backgroundImage: 'radial-gradient(#cbd5e1 2px, transparent 2px)',
                  backgroundSize: '24px 24px',
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  gap: 22,
                  textAlign: 'center',
                }}
              >
                <div style={{fontSize: 48, fontWeight: 900, color: '#0f172a'}}>
                  ☕ „PRZYNIEŚ KAWĘ!”
                </div>
                <div style={{fontSize: 28, fontWeight: 700, color: '#475569'}}>
                  Jedyne zadanie dla Regulara w body leasingu
                </div>
              </div>
            </div>
          </div>
        )}

        {/* SCENE 3: 9.15 - 14.95s — Extra Ninja, Uber, Hiper, Mega */}
        {scene === 'NINJA' && (
          <div style={{position: 'absolute', top: 150, left: 56, right: 56}}>
            <div style={{...pixelCard, display: 'inline-block', padding: '14px 26px', marginBottom: 26, fontSize: 34, fontWeight: 900, color: '#0f172a'}}>
              WYMAGANY TYTUŁ W OFERCIE:
            </div>
            <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 22}}>
              {[
                {tag: '★', name: 'EXTRA NINJA', bg: '#fef08a', at: 10.1},
                {tag: '⚡', name: 'UBER EXPERT', bg: '#fed7aa', at: 11.2},
                {tag: '🔥', name: 'HIPER ARCHITECT', bg: '#fbcfe8', at: 11.8},
                {tag: '💎', name: 'MEGA 10x DEV', bg: '#bbf7d0', at: 12.5},
              ].map((b, idx) => {
                const on = t >= b.at;
                return (
                  <div
                    key={idx}
                    style={{
                      ...pixelCard,
                      backgroundColor: on ? b.bg : '#e2e8f0',
                      padding: '28px 24px',
                      display: 'flex',
                      alignItems: 'center',
                      gap: 16,
                      transform: on ? 'scale(1)' : 'scale(0.95)',
                      opacity: on ? 1 : 0.45,
                    }}
                  >
                    <span style={{fontSize: 36}}>{b.tag}</span>
                    <span style={{fontSize: 30, fontWeight: 900, color: '#0f172a'}}>{b.name}</span>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* SCENE 4: 14.95 - 19.6s — Kajetan Punchline ("Za tyle cię sprzedamy!") */}
        {scene === 'SELL' && (
          <div style={{position: 'absolute', top: 185, left: 56, right: 56, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 24}}>
            <div
              style={{
                backgroundColor: '#ea580c',
                border: '4px solid #1e293b',
                boxShadow: '6px 6px 0 #1e293b',
                padding: '10px 26px',
                fontFamily: monoFont,
                fontSize: 26,
                fontWeight: 900,
                color: '#ffffff',
              }}
            >
              PLAYER 2 (KAJETAN) · CRITICAL HIT!
            </div>
            <div
              style={{
                ...pixelCard,
                padding: '42px 44px',
                textAlign: 'center',
                width: '100%',
                transform: `scale(${spring({
                  frame: Math.max(0, Math.round((t - 14.95) * fps)),
                  fps,
                  config: {damping: 12, stiffness: 180},
                })})`,
              }}
            >
              <div style={{fontSize: 58, fontWeight: 900, color: '#0f172a', lineHeight: 1.12}}>
                „ZA TYLE CIĘ SPRZEDAMY!”
              </div>
              <div style={{fontSize: 28, fontWeight: 700, color: '#ea580c', marginTop: 16}}>
                Nawet jak nie jesteś Uber Ninja 😉
              </div>
            </div>
          </div>
        )}

        {/* SCENE 5: 19.6 - 24.36s — Business card + LEVEL COMPLETE CTA */}
        {scene === 'CTA' && (
          <div style={{position: 'absolute', top: 165, left: 56, right: 56, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22}}>
            <div
              style={{
                backgroundColor: '#22c55e',
                border: '4px solid #1e293b',
                boxShadow: '6px 6px 0 #1e293b',
                padding: '10px 26px',
                fontFamily: monoFont,
                fontSize: 24,
                fontWeight: 900,
                color: '#0f172a',
              }}
            >
              ★ LEVEL COMPLETE · ODCINEK #48 ★
            </div>
            <div style={{...pixelCard, padding: '36px 40px', textAlign: 'center', width: '100%'}}>
              <div style={{fontSize: 46, fontWeight: 900, color: '#0f172a'}}>
                BETTER DEV CLUB #48
              </div>
              <div style={{fontSize: 26, fontWeight: 700, color: '#475569', marginTop: 12}}>
                Architektura, AI i realia IT · Cała rozmowa
              </div>
              <div
                style={{
                  marginTop: 24,
                  display: 'inline-block',
                  backgroundColor: '#ea580c',
                  border: '4px solid #1e293b',
                  boxShadow: '5px 5px 0 #1e293b',
                  padding: '14px 32px',
                  fontSize: 28,
                  fontWeight: 900,
                  color: '#ffffff',
                }}
              >
                ▶ OGLĄDAJ CAŁY ODCINEK ↓
              </div>
            </div>
          </div>
        )}

        {/* ALL 3 WALKING 8-BIT DEV MASCOTS (GitHub Octocat + OpenAI Codex + Claude) */}
        <PixelOctocat x={octocatX} bottom={48} frame={frame} />
        <PixelCodexBot x={codexX} bottom={48} frame={frame} />
        <PixelClaudeBot x={claudeX} bottom={48} frame={frame} flip />

        {/* Grass + Brick Divider */}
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

      {/* BOTTOM HALF: TALKING HEAD VIDEO (960..1920px) */}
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
                backgroundColor: 'rgba(15, 23, 42, 0.80)',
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

      {/* CENTER SEAM PIXEL PILL */}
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
