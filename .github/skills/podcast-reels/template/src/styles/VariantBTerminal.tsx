import React, {useMemo} from 'react';
import {
  AbsoluteFill,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  spring,
  interpolate,
} from 'remotion';
import rawWords from './captions.json';

interface WordItem {
  text: string;
  start: number;
  end: number;
  speaker: 'KAJETAN' | 'PIOTREK';
}

interface CaptionChunk {
  words: WordItem[];
  start: number;
  end: number;
  speaker: 'KAJETAN' | 'PIOTREK';
}

const FONT_SANS = "'LibreFranklinLocal', 'Segoe UI', system-ui, sans-serif";
const FONT_MONO = "'Cascadia Code', 'Consolas', 'Courier New', monospace";

const POWER_WORDS = new Set([
  'architekci', 'certyfikowani,', 'produktowych,', 'lata.', 'konsultingowych,',
  'rok,', 'kompletnie', 'interesuje,', 'ciężkie', 'utrzymaniu,', 'utrzymanie.',
  'charge’ować', 'kogo', 'cytujesz?', 'aktualnej', 'poprzednich', 'lat.',
]);

function buildChunks(words: WordItem[]): CaptionChunk[] {
  const chunks: CaptionChunk[] = [];
  let cur: WordItem[] = [];
  const flush = () => {
    if (!cur.length) return;
    chunks.push({words: cur, start: cur[0].start, end: cur[cur.length - 1].end, speaker: cur[0].speaker});
    cur = [];
  };
  for (const w of words) {
    const speakerChanged = cur.length > 0 && cur[0].speaker !== w.speaker;
    const bigGap = cur.length > 0 && w.start - cur[cur.length - 1].end > 0.6;
    const totalChars = cur.reduce((acc, x) => acc + x.text.length, 0) + w.text.length;
    if (speakerChanged || bigGap || cur.length >= 4 || (cur.length >= 2 && totalChars > 22)) {
      flush();
    }
    cur.push(w);
    if (/[.?!…]$/.test(w.text) && cur.length >= 2) flush();
  }
  flush();
  return chunks;
}

interface TermLine {
  time: number;
  prefix: string;
  text: string;
  color: string;
}

const TERMINAL_LINES: TermLine[] = [
  {time: 0.4, prefix: '$', text: 'bdc analyze --topic "architekt-w-it"', color: '#94A3B8'},
  {time: 8.8, prefix: '✓', text: 'PRODUCT_CO: architekt_required=true (5+ lat)', color: '#34D399'},
  {time: 15.6, prefix: '→', text: 'CONSULTING: contract_horizon=12_months', color: '#FBBF24'},
  {time: 22.0, prefix: '!', text: 'after_handoff: care_level = 0%', color: '#F87171'},
  {time: 34.8, prefix: '⚠', text: 'tech_debt.high => billing.maintenance = $$$', color: '#FACC15'},
  {time: 44.8, prefix: '#', text: '// "Nie moje słowa, żeby nie było..."', color: '#A78BFA'},
  {time: 47.7, prefix: '⚡', text: 'PIOTREK: "KOGO CYTUJESZ?!"', color: '#38BDF8'},
  {time: 50.5, prefix: '↩', text: 'DISCLAIMER: !current_company (stare lata)', color: '#34D399'},
];

export const VariantBTerminal: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const t = frame / fps;

  const words = rawWords as WordItem[];
  const chunks = useMemo(() => buildChunks(words), [words]);
  const activeChunk = chunks.find((c) => t >= c.start - 0.05 && t <= c.end + 0.18);
  const activeSpeaker: 'KAJETAN' | 'PIOTREK' = activeChunk ? activeChunk.speaker : 'KAJETAN';

  // Dynamic camera switch: show Piotrek when he speaks (47.5 - 50.4s) AND brief reaction cutaway (26.5 - 28.6s)
  const showPiotrek = (t >= 47.4 && t <= 50.3) || (t >= 26.5 && t <= 28.4);

  // Dynamic beat punch-in zoom every ~4.5s (1.0 -> 1.12 -> 1.04 -> 1.14)
  const beatIndex = Math.floor(t / 4.2);
  const beatProgress = (t % 4.2) / 4.2;
  const isZoomedBeat = beatIndex % 2 === 1;
  const dynamicScale = isZoomedBeat
    ? interpolate(beatProgress, [0, 0.08, 1], [1.02, 1.11, 1.14], {extrapolateRight: 'clamp'})
    : interpolate(beatProgress, [0, 0.08, 1], [1.08, 1.0, 1.03], {extrapolateRight: 'clamp'});

  // Opening hook (0 - 4.0s)
  const hookSpring = spring({frame, fps, config: {damping: 15, stiffness: 180}});
  const hookFade = interpolate(t, [3.5, 4.0], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  // Large mobile-readable CTA banner (18s-26s AND 54s-60.5s)
  const cta1 =
    interpolate(t, [18.0, 18.5], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) *
    interpolate(t, [25.5, 26.1], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cta2 =
    interpolate(t, [54.0, 54.5], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) *
    interpolate(t, [60.3, 60.8], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const ctaOpacity = Math.max(cta1, cta2);

  const visibleTermLines = TERMINAL_LINES.filter((l) => t >= l.time).slice(-5);
  const progressPct = (frame / durationInFrames) * 100;

  return (
    <AbsoluteFill style={{backgroundColor: '#07090E', fontFamily: FONT_SANS}}>
      <style>{`
        @font-face {
          font-family: 'LibreFranklinLocal';
          src: url('${staticFile('LibreFranklin.ttf')}') format('truetype');
          font-weight: 100 900;
          font-style: normal;
        }
      `}</style>

      {/* Subtle emerald grid background */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage:
            'linear-gradient(rgba(16,185,129,0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(16,185,129,0.06) 1px, transparent 1px)',
          backgroundSize: '44px 44px',
        }}
      />

      {/* TOP BAR */}
      <div
        style={{
          position: 'absolute',
          top: 64,
          left: 44,
          right: 44,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          zIndex: 20,
        }}
      >
        <div
          style={{
            fontFamily: FONT_MONO,
            fontSize: 24,
            fontWeight: 800,
            color: '#34D399',
            background: 'rgba(16, 185, 129, 0.12)',
            border: '1.5px solid rgba(52, 211, 153, 0.45)',
            padding: '8px 18px',
            borderRadius: 10,
          }}
        >
          ● BDC_EP_048.mp4
        </div>
        <div
          style={{
            fontFamily: FONT_MONO,
            fontSize: 22,
            fontWeight: 700,
            color: showPiotrek ? '#38BDF8' : '#E2E8F0',
            background: 'rgba(15, 23, 42, 0.85)',
            border: `1.5px solid ${showPiotrek ? '#38BDF8' : 'rgba(148,163,184,0.35)'}`,
            padding: '8px 18px',
            borderRadius: 10,
          }}
        >
          {showPiotrek ? 'SPEAKER: PIOTREK' : 'SPEAKER: KAJETAN'}
        </div>
      </div>

      {/* MAIN VIDEO FRAME (Rounded dev card, dynamic zoom + speaker cut) */}
      <div
        style={{
          position: 'absolute',
          top: 146,
          left: 36,
          width: 1008,
          height: 920,
          borderRadius: 28,
          overflow: 'hidden',
          border: `3px solid ${showPiotrek ? '#38BDF8' : '#10B981'}`,
          boxShadow: showPiotrek
            ? '0 0 40px rgba(56, 189, 248, 0.25)'
            : '0 0 40px rgba(16, 185, 129, 0.2)',
          background: '#000',
        }}
      >
        <OffthreadVideo
          src={staticFile('clip.mp4')}
          style={{
            position: 'absolute',
            top: -40,
            left: showPiotrek ? 0 : -1008,
            width: 2016,
            height: 1134,
            objectFit: 'cover',
            transform: `scale(${dynamicScale})`,
            transformOrigin: showPiotrek ? '25% 42%' : '75% 42%',
          }}
        />

        {/* OPENING HOOK OVERLAY INSIDE VIDEO (0 - 4s) */}
        {t < 4.1 && (
          <div
            style={{
              position: 'absolute',
              top: 34,
              left: 32,
              right: 32,
              opacity: hookSpring * hookFade,
              transform: `translateY(${(1 - hookSpring) * -24}px)`,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: 8,
            }}
          >
            <div
              style={{
                background: '#09090B',
                border: '2.5px solid #34D399',
                color: '#34D399',
                fontFamily: FONT_MONO,
                fontSize: 30,
                fontWeight: 800,
                padding: '6px 22px',
                borderRadius: 10,
              }}
            >
              // PRODUKT vs SOFTWARE HOUSE
            </div>
            <div
              style={{
                background: '#FACC15',
                color: '#09090B',
                fontSize: 50,
                fontWeight: 900,
                padding: '10px 26px',
                borderRadius: 14,
                textAlign: 'center',
                boxShadow: '0 10px 28px rgba(0,0,0,0.55)',
              }}
            >
              CELOWO PISZĄ ZŁY KOD?!
            </div>
          </div>
        )}
      </div>

      {/* EDITORIAL CAPTIONS (High-contrast, ONLY power words colored — no heavy box on every word) */}
      <div
        style={{
          position: 'absolute',
          top: 1094,
          left: 44,
          right: 44,
          height: 150,
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '10px 26px',
          zIndex: 20,
        }}
      >
        {activeChunk?.words.map((w, i) => {
          const nextW = activeChunk.words[i + 1];
          const isCurrent = t >= w.start - 0.02 && (nextW ? t < nextW.start - 0.02 : t <= w.end + 0.15);
          const clean = w.text.toLowerCase();
          const isPower = POWER_WORDS.has(clean);
          const color = isPower
            ? w.speaker === 'PIOTREK'
              ? '#38BDF8'
              : '#FACC15'
            : isCurrent
            ? '#34D399'
            : '#F8FAFC';
          return (
            <span
              key={`${w.start}-${i}`}
              style={{
                fontSize: isPower ? 62 : 54,
                fontWeight: 900,
                textTransform: 'uppercase',
                color,
                transform: isCurrent ? 'scale(1.08)' : 'scale(1)',
                textShadow: '0 4px 18px rgba(0,0,0,0.95)',
                lineHeight: 1.08,
              }}
            >
              {w.text}
            </span>
          );
        })}
      </div>

      {/* LIVE DEV TERMINAL PANEL (Bottom third, above YT Shorts UI) */}
      <div
        style={{
          position: 'absolute',
          top: 1260,
          left: 36,
          right: 36,
          background: 'rgba(13, 17, 23, 0.96)',
          border: '2px solid rgba(52, 211, 153, 0.35)',
          borderRadius: 20,
          overflow: 'hidden',
          boxShadow: '0 14px 40px rgba(0,0,0,0.6)',
        }}
      >
        <div
          style={{
            background: '#161B22',
            padding: '10px 20px',
            display: 'flex',
            alignItems: 'center',
            gap: 10,
            borderBottom: '1px solid rgba(255,255,255,0.08)',
          }}
        >
          <span style={{width: 14, height: 14, borderRadius: '50%', background: '#EF4444'}} />
          <span style={{width: 14, height: 14, borderRadius: '50%', background: '#F59E0B'}} />
          <span style={{width: 14, height: 14, borderRadius: '50%', background: '#10B981'}} />
          <span style={{marginLeft: 10, fontFamily: FONT_MONO, fontSize: 20, color: '#94A3B8', fontWeight: 700}}>
            architecture-audit.log
          </span>
        </div>
        <div style={{padding: '18px 22px', display: 'flex', flexDirection: 'column', gap: 12, minHeight: 230}}>
          {visibleTermLines.map((line, idx) => {
            const age = t - line.time;
            const op = interpolate(age, [0, 0.25], [0, 1], {extrapolateRight: 'clamp'});
            const isLatest = idx === visibleTermLines.length - 1;
            return (
              <div
                key={line.time}
                style={{
                  fontFamily: FONT_MONO,
                  fontSize: 25,
                  fontWeight: isLatest ? 800 : 600,
                  color: line.color,
                  opacity: isLatest ? op : op * 0.72,
                  display: 'flex',
                  gap: 12,
                  lineHeight: 1.25,
                }}
              >
                <span>{line.prefix}</span>
                <span>{line.text}</span>
              </div>
            );
          })}
        </div>
      </div>

      {/* LARGE MOBILE-READABLE CTA BANNER (Safe zone above bottom UI) */}
      {ctaOpacity > 0.01 && (
        <div
          style={{
            position: 'absolute',
            bottom: 185,
            left: 36,
            right: 120,
            opacity: ctaOpacity,
            transform: `translateY(${(1 - ctaOpacity) * 30}px)`,
            zIndex: 30,
          }}
        >
          <div
            style={{
              background: '#0F172A',
              border: '3px solid #FACC15',
              borderRadius: 22,
              padding: '18px 26px',
              display: 'flex',
              alignItems: 'center',
              gap: 18,
              boxShadow: '0 14px 36px rgba(0,0,0,0.8)',
            }}
          >
            <div
              style={{
                width: 60,
                height: 60,
                borderRadius: 14,
                background: '#EF4444',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#FFFFFF',
                fontSize: 32,
                fontWeight: 900,
                flexShrink: 0,
              }}
            >
              ▶
            </div>
            <div>
              <div style={{fontSize: 33, fontWeight: 900, color: '#FACC15', lineHeight: 1.1}}>
                PEŁNY ODCINEK #48 ↓
              </div>
              <div style={{fontSize: 26, fontWeight: 700, color: '#FFFFFF', marginTop: 4}}>
                Czy AI zastąpi architekta?
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TOP PROGRESS BAR */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: `${progressPct}%`,
          height: 8,
          background: 'linear-gradient(90deg, #10B981, #FACC15)',
          zIndex: 40,
        }}
      />
    </AbsoluteFill>
  );
};
