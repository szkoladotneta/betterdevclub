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

const HIGHLIGHT_WORDS = new Set([
  'architekci', 'produktowych,', 'lata.', 'konsultingowych,', 'rok,',
  'kompletnie', 'ciężkie', 'utrzymaniu,', 'utrzymanie.', 'charge’ować',
  'kogo', 'cytujesz?', 'aktualnej', 'poprzednich', 'lat.',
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
    const bigGap = cur.length > 0 && w.start - cur[cur.length - 1].end > 0.55;
    const totalChars = cur.reduce((acc, x) => acc + x.text.length, 0) + w.text.length;
    if (speakerChanged || bigGap || cur.length >= 3 || (cur.length >= 2 && totalChars > 16)) {
      flush();
    }
    cur.push(w);
    if (/[.?!…]$/.test(w.text) && cur.length >= 2) flush();
  }
  flush();
  return chunks;
}

// Floating punchy callout stamps synced to key beats
const CALLOUTS = [
  {start: 10.5, end: 14.8, text: 'FIRMA PRODUKTOWA = NA LATA', bg: '#10B981', fg: '#052E16'},
  {start: 21.8, end: 26.2, text: 'KONSULTING = 1 ROK', bg: '#FACC15', fg: '#09090B'},
  {start: 37.5, end: 43.8, text: 'CIĘŻKIE W UTRZYMANIU = $$$', bg: '#EF4444', fg: '#FFFFFF'},
  {start: 47.6, end: 50.2, text: '„KOGO CYTUJESZ?!”', bg: '#38BDF8', fg: '#082F49'},
];

export const VariantCFullFace: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const t = frame / fps;

  const words = rawWords as WordItem[];
  const chunks = useMemo(() => buildChunks(words), [words]);
  const activeChunk = chunks.find((c) => t >= c.start - 0.05 && t <= c.end + 0.18);

  // Dynamic camera cuts:
  // Kajetan speaks most of the time, cut to Piotrek for reactions & his interruption!
  // Reaction cutaways: 13.5-15.4s (nodding), 26.8-29.0s (listening), 42.5-44.8s (reacting to "charge'ować"), 47.4-50.2s ("Kogo cytujesz?!")
  const showPiotrek =
    (t >= 13.5 && t <= 15.3) ||
    (t >= 26.8 && t <= 28.8) ||
    (t >= 42.5 && t <= 44.5) ||
    (t >= 47.3 && t <= 50.2);

  // Dynamic zoom punch-in every 3.5s (1.0 -> 1.10 -> 1.02 -> 1.12)
  const beatIdx = Math.floor(t / 3.5);
  const beatLocal = (t % 3.5) / 3.5;
  const scale =
    beatIdx % 2 === 1
      ? interpolate(beatLocal, [0, 0.06, 1], [1.04, 1.11, 1.15], {extrapolateRight: 'clamp'})
      : interpolate(beatLocal, [0, 0.06, 1], [1.08, 1.0, 1.04], {extrapolateRight: 'clamp'});

  // Chunk pop animation
  const chunkAgeFrames = activeChunk ? Math.max(0, Math.round((t - activeChunk.start) * fps)) : 0;
  const chunkPop = spring({frame: chunkAgeFrames, fps, config: {damping: 12, stiffness: 260}});

  // Hook banner (0 - 3.8s)
  const hookSpring = spring({frame, fps, config: {damping: 14, stiffness: 180}});
  const hookOut = interpolate(t, [3.3, 3.8], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  // Big mobile-friendly CTA banner (18s-26s AND 53.5s-60.5s)
  const cta1 =
    interpolate(t, [18.0, 18.45], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) *
    interpolate(t, [25.5, 26.1], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cta2 =
    interpolate(t, [53.5, 54.0], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) *
    interpolate(t, [60.3, 60.8], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const ctaOpacity = Math.max(cta1, cta2);

  const activeCallout = CALLOUTS.find((c) => t >= c.start && t <= c.end);
  const calloutSpring = activeCallout
    ? spring({frame: Math.max(0, Math.round((t - activeCallout.start) * fps)), fps, config: {damping: 13, stiffness: 200}})
    : 0;

  const progressPct = (frame / durationInFrames) * 100;

  // Source is 1920x1080 (left half 960x1080 = Piotrek, right half 960x1080 = Kajetan).
  // Scale to height=1920 => width=3413px (each half is 1706px wide). Centering each half in 1080px:
  // Piotrek center at x=853 -> left = -(853 - 540) = -313
  // Kajetan center at x=2560 -> left = -(2560 - 540) = -2020
  const videoLeft = showPiotrek ? -313 : -2020;

  return (
    <AbsoluteFill style={{backgroundColor: '#000', fontFamily: FONT_SANS}}>
      <style>{`
        @font-face {
          font-family: 'LibreFranklinLocal';
          src: url('${staticFile('LibreFranklin.ttf')}') format('truetype');
          font-weight: 100 900;
          font-style: normal;
        }
      `}</style>

      {/* FULL-SCREEN 9:16 SPEAKER VIDEO WITH DYNAMIC CUTS & ZOOM */}
      <div style={{position: 'absolute', inset: 0, overflow: 'hidden'}}>
        <OffthreadVideo
          src={staticFile('clip.mp4')}
          style={{
            position: 'absolute',
            top: 0,
            left: videoLeft,
            width: 3413,
            height: 1920,
            objectFit: 'cover',
            transform: `scale(${scale})`,
            transformOrigin: showPiotrek ? '25% 42%' : '75% 42%',
            filter: 'contrast(1.06) saturate(1.08)',
          }}
        />
      </div>

      {/* CINEMATIC TOP & BOTTOM VIGNETTE FOR READABILITY */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: 320,
          background: 'linear-gradient(180deg, rgba(0,0,0,0.72) 0%, rgba(0,0,0,0) 100%)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          bottom: 0,
          left: 0,
          right: 0,
          height: 820,
          background: 'linear-gradient(0deg, rgba(0,0,0,0.88) 0%, rgba(0,0,0,0.45) 55%, rgba(0,0,0,0) 100%)',
        }}
      />

      {/* TOP PILL */}
      <div
        style={{
          position: 'absolute',
          top: 72,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
        }}
      >
        <div
          style={{
            background: 'rgba(9, 9, 11, 0.72)',
            border: '1.5px solid rgba(255,255,255,0.22)',
            borderRadius: 999,
            padding: '10px 26px',
            color: '#FFFFFF',
            fontSize: 25,
            fontWeight: 800,
            letterSpacing: 1.4,
          }}
        >
          BETTER DEV CLUB #48
        </div>
      </div>

      {/* OPENING HOOK (0 - 3.8s) */}
      {t < 3.9 && (
        <div
          style={{
            position: 'absolute',
            top: 185,
            left: 44,
            right: 44,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: 10,
            opacity: hookSpring * hookOut,
            transform: `scale(${0.86 + 0.14 * hookSpring})`,
          }}
        >
          <div
            style={{
              background: '#FFFFFF',
              color: '#09090B',
              fontSize: 58,
              fontWeight: 900,
              padding: '10px 30px',
              borderRadius: 16,
              boxShadow: '0 10px 30px rgba(0,0,0,0.55)',
            }}
          >
            SOFTWARE HOUSE
          </div>
          <div
            style={{
              background: '#EF4444',
              color: '#FFFFFF',
              fontSize: 56,
              fontWeight: 900,
              padding: '10px 30px',
              borderRadius: 16,
              boxShadow: '0 10px 30px rgba(0,0,0,0.55)',
            }}
          >
            CHCE ZŁEGO KODU?!
          </div>
        </div>
      )}

      {/* FLOATING KEYWORD CALLOUT BADGE (upper-mid safe area) */}
      {activeCallout && (
        <div
          style={{
            position: 'absolute',
            top: 190,
            left: 44,
            right: 44,
            display: 'flex',
            justifyContent: 'center',
            opacity: calloutSpring,
            transform: `scale(${0.8 + 0.2 * calloutSpring}) rotate(-1.5deg)`,
          }}
        >
          <div
            style={{
              background: activeCallout.bg,
              color: activeCallout.fg,
              fontSize: 40,
              fontWeight: 900,
              padding: '12px 28px',
              borderRadius: 16,
              boxShadow: '0 12px 32px rgba(0,0,0,0.55)',
              letterSpacing: 0.5,
            }}
          >
            {activeCallout.text}
          </div>
        </div>
      )}

      {/* BIG HORMOZI-STYLE CAPTIONS (Lower-mid safe zone) */}
      {activeChunk && (
        <div
          style={{
            position: 'absolute',
            bottom: 430,
            left: 44,
            right: 120,
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            flexWrap: 'wrap',
            gap: '10px 26px',
            transform: `scale(${0.92 + 0.08 * chunkPop})`,
            zIndex: 20,
          }}
        >
          {activeChunk.words.map((w, i) => {
            const nextW = activeChunk.words[i + 1];
            const isCurrent = t >= w.start - 0.02 && (nextW ? t < nextW.start - 0.02 : t <= w.end + 0.15);
            const isHighlight = HIGHLIGHT_WORDS.has(w.text.toLowerCase());
            const color = isHighlight
              ? w.speaker === 'PIOTREK'
                ? '#38BDF8'
                : '#FACC15'
              : isCurrent
              ? '#FACC15'
              : '#FFFFFF';
            return (
              <span
                key={`${w.start}-${i}`}
                style={{
                  fontSize: isHighlight ? 76 : 68,
                  fontWeight: 900,
                  textTransform: 'uppercase',
                  color,
                  transform: isCurrent ? 'scale(1.09)' : 'scale(1)',
                  textShadow:
                    '-4px -4px 0 #000, 4px -4px 0 #000, -4px 4px 0 #000, 4px 4px 0 #000, 0 8px 20px rgba(0,0,0,0.95)',
                  lineHeight: 1.08,
                }}
              >
                {w.text}
              </span>
            );
          })}
        </div>
      )}

      {/* LARGE MOBILE-READABLE CTA BANNER (Bottom safe zone, pointing to Related Video) */}
      {ctaOpacity > 0.01 && (
        <div
          style={{
            position: 'absolute',
            bottom: 205,
            left: 36,
            right: 125,
            opacity: ctaOpacity,
            transform: `translateX(${(1 - ctaOpacity) * -45}px)`,
            zIndex: 30,
          }}
        >
          <div
            style={{
              background: 'rgba(15, 23, 42, 0.94)',
              border: '3px solid #FACC15',
              borderRadius: 22,
              padding: '18px 26px',
              display: 'flex',
              alignItems: 'center',
              gap: 18,
              boxShadow: '0 14px 36px rgba(0,0,0,0.85)',
            }}
          >
            <div
              style={{
                width: 62,
                height: 62,
                borderRadius: 14,
                background: '#EF4444',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#FFFFFF',
                fontSize: 34,
                fontWeight: 900,
                flexShrink: 0,
              }}
            >
              ▶
            </div>
            <div>
              <div style={{fontSize: 34, fontWeight: 900, color: '#FACC15', lineHeight: 1.1}}>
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
          background: 'linear-gradient(90deg, #EF4444, #FACC15)',
          zIndex: 40,
        }}
      />
    </AbsoluteFill>
  );
};
