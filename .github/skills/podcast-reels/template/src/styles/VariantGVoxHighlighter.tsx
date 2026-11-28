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

// Live sweeping yellow highlighter mark (Vox / Johnny Harris signature!)
const HighlightText: React.FC<{
  children: React.ReactNode;
  progress: number;
  color?: string;
}> = ({children, progress, color = '#fde047'}) => {
  const pct = Math.max(0, Math.min(1, progress)) * 100;
  return (
    <span style={{position: 'relative', display: 'inline-block', padding: '0 6px'}}>
      <span
        style={{
          position: 'absolute',
          left: 0,
          bottom: 4,
          height: '82%',
          width: `${pct}%`,
          backgroundColor: color,
          zIndex: 0,
          borderRadius: 3,
        }}
      />
      <span style={{position: 'relative', zIndex: 1}}>{children}</span>
    </span>
  );
};

export const VariantGVoxHighlighter: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const t = frame / fps;

  const isPiotrekShot = t >= 47.55 && t <= 50.15;
  const activeChunk = CHUNKS.find((c) => t >= c.start - 0.08 && t <= c.end + 0.16);

  const reveal = (startSec: number) =>
    spring({
      frame: Math.max(0, frame - Math.round(startSec * fps)),
      fps,
      config: {damping: 17, stiffness: 150},
    });

  const sweep = (startSec: number, dur = 0.7) =>
    interpolate(t, [startSec, startSec + dur], [0, 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });

  // 3 stacked newspaper/article clippings that slide onto the desk as Kajetan talks!
  const card1In = reveal(0.5);
  const hl1 = sweep(9.2, 1.0); // "wytrzymać na lata"

  const card2In = reveal(15.8);
  const hl2 = sweep(23.5, 1.1); // "kompletnie nie interesuje"

  const card3In = reveal(38.0);
  const hl3 = sweep(39.4, 1.0); // "jak najwięcej klienta charge'ować"

  const redNoteIn = reveal(47.7); // "← Kogo cytujesz?!"

  const ctaOpacity = (() => {
    if (t >= 53.2 && t <= 60.6) {
      return interpolate(t, [53.2, 53.7, 60.2, 60.6], [0, 1, 1, 0], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      });
    }
    return 0;
  })();

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#f3efe6', // Warm Vox documentary paper
        fontFamily: "'Libre Franklin', system-ui, sans-serif",
        overflow: 'hidden',
      }}
    >
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,600;0,6..72,800;1,6..72,600&family=Caveat:wght@700&display=swap');
        @font-face {
          font-family: 'Libre Franklin';
          src: url('${staticFile('LibreFranklin.ttf')}') format('truetype');
          font-weight: 100 900;
        }
      `}</style>

      {/* SUBTLE DOCUMENTARY GRAPH PAPER BACKGROUND */}
      <svg style={{position: 'absolute', inset: 0, width: '100%', height: '100%', opacity: 0.45}}>
        <defs>
          <pattern id="vox-grid" width="36" height="36" patternUnits="userSpaceOnUse">
            <path d="M 36 0 L 0 0 0 36" fill="none" stroke="#d6cfc0" strokeWidth="1" />
          </pattern>
        </defs>
        <rect width="100%" height="100%" fill="url(#vox-grid)" />
      </svg>

      {/* TOP DOCUMENTARY HEADER */}
      <div
        style={{
          position: 'absolute',
          top: 48,
          left: 52,
          right: 52,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          borderBottom: '3px solid #1c1917',
          paddingBottom: 12,
          zIndex: 20,
        }}
      >
        <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
          <span
            style={{
              backgroundColor: '#fde047',
              color: '#1c1917',
              fontWeight: 900,
              fontSize: 22,
              padding: '4px 12px',
              letterSpacing: '0.06em',
            }}
          >
            NOTATKI Z IT
          </span>
          <span style={{fontSize: 20, fontWeight: 700, color: '#57534e'}}>
            BETTER DEV CLUB #048
          </span>
        </div>
        <span style={{fontSize: 18, fontWeight: 700, color: '#dc2626'}}>● REC</span>
      </div>

      {/* TOP SPEAKER POLAROID / TAPE FRAME (left-aligned with vintage tape) */}
      <div
        style={{
          position: 'absolute',
          top: 124,
          left: 52,
          width: 976,
          height: 540,
          backgroundColor: '#ffffff',
          padding: 14,
          boxSizing: 'border-box',
          border: '2px solid #1c1917',
          boxShadow: '8px 8px 0px #1c1917',
          zIndex: 15,
        }}
      >
        <div style={{position: 'relative', width: '100%', height: '100%', overflow: 'hidden', backgroundColor: '#111'}}>
          <div
            style={{
              position: 'absolute',
              top: 0,
              left: isPiotrekShot ? 0 : -948,
              width: 1896,
              height: 512,
              transform: `scale(${interpolate(Math.sin(t * 0.8), [-1, 1], [1.02, 1.06])})`,
              transformOrigin: isPiotrekShot ? '25% 40%' : '75% 40%',
            }}
          >
            <OffthreadVideo
              src={staticFile('clip.mp4')}
              style={{
                width: 1896,
                height: 1066,
                marginTop: -170,
                objectFit: 'cover',
              }}
            />
          </div>

          {/* Documentary lower-left speaker tape */}
          <div
            style={{
              position: 'absolute',
              bottom: 16,
              left: 16,
              backgroundColor: '#fde047',
              color: '#1c1917',
              fontWeight: 900,
              fontSize: 20,
              padding: '6px 14px',
              border: '2px solid #1c1917',
            }}
          >
            {isPiotrekShot ? 'PIOTREK STAPP' : 'KAJETAN DUSZYŃSKI'}
          </div>
        </div>
      </div>

      {/* LIVE HIGHLIGHTER PAPER CLIPPINGS (Bottom Half — Vox / Johnny Harris Desk!) */}
      <div
        style={{
          position: 'absolute',
          top: 720,
          left: 52,
          right: 52,
          display: 'flex',
          flexDirection: 'column',
          gap: 26,
          zIndex: 12,
        }}
      >
        {/* Clipping #1: Firma Produktowa */}
        <div
          style={{
            opacity: card1In,
            transform: `translateY(${(1 - card1In) * 40}px) rotate(-0.8deg)`,
            backgroundColor: '#fffdf9',
            border: '2px solid #1c1917',
            boxShadow: '6px 6px 0px rgba(28,25,23,0.16)',
            padding: '24px 30px',
          }}
        >
          <div style={{fontSize: 16, fontWeight: 800, letterSpacing: '0.14em', color: '#78716c', marginBottom: 8}}>
            WYCINEK 01 · FIRMA PRODUKTOWA
          </div>
          <div
            style={{
              fontFamily: "'Newsreader', Georgia, serif",
              fontSize: 36,
              fontWeight: 600,
              lineHeight: 1.25,
              color: '#1c1917',
            }}
          >
            Architekci są potrzebni tam, gdzie projekty mają{' '}
            <HighlightText progress={hl1} color="#fde047">
              wytrzymać na lata.
            </HighlightText>
          </div>
        </div>

        {/* Clipping #2: Konsulting / Software House */}
        {t >= 15.6 && (
          <div
            style={{
              opacity: card2In,
              transform: `translateY(${(1 - card2In) * 40}px) rotate(0.7deg)`,
              backgroundColor: '#fffdf9',
              border: '2px solid #1c1917',
              boxShadow: '6px 6px 0px rgba(28,25,23,0.16)',
              padding: '24px 30px',
            }}
          >
            <div style={{fontSize: 16, fontWeight: 800, letterSpacing: '0.14em', color: '#78716c', marginBottom: 8}}>
              WYCINEK 02 · KONSULTING (12 MIES.)
            </div>
            <div
              style={{
                fontFamily: "'Newsreader', Georgia, serif",
                fontSize: 36,
                fontWeight: 600,
                lineHeight: 1.25,
                color: '#1c1917',
              }}
            >
              Robimy projekt przez rok, a potem nas{' '}
              <HighlightText progress={hl2} color="#fed7aa">
                kompletnie nie interesuje
              </HighlightText>{' '}
              co się z nim dzieje.
            </div>
          </div>
        )}

        {/* Clipping #3: The Punchline (Red/Orange Highlighter!) */}
        {t >= 37.8 && (
          <div
            style={{
              opacity: card3In,
              transform: `translateY(${(1 - card3In) * 40}px) rotate(-0.5deg)`,
              backgroundColor: '#fffdf9',
              border: '2.5px solid #dc2626',
              boxShadow: '7px 7px 0px #dc2626',
              padding: '24px 30px',
            }}
          >
            <div style={{fontSize: 16, fontWeight: 800, letterSpacing: '0.14em', color: '#dc2626', marginBottom: 8}}>
              WYCINEK 03 · UKRYTY MODEL BIZNESOWY
            </div>
            <div
              style={{
                fontFamily: "'Newsreader', Georgia, serif",
                fontSize: 37,
                fontWeight: 800,
                lineHeight: 1.24,
                color: '#1c1917',
              }}
            >
              Żeby były ciężkie w utrzymaniu i móc{' '}
              <HighlightText progress={hl3} color="#fde047">
                jak najwięcej charge’ować.
              </HighlightText>
            </div>
          </div>
        )}

        {/* Handwritten Red Editorial Annotation on "Kogo cytujesz?!" */}
        {t >= 47.6 && (
          <div
            style={{
              opacity: redNoteIn,
              transform: `scale(${interpolate(redNoteIn, [0, 1], [0.85, 1])}) rotate(-2deg)`,
              alignSelf: 'flex-end',
              marginTop: -6,
              marginRight: 12,
              fontFamily: "'Caveat', cursive",
              fontSize: 54,
              fontWeight: 700,
              color: '#dc2626',
            }}
          >
            ↑ „Kogo cytujesz?!” (z poprzednich lat!)
          </div>
        )}
      </div>

      {/* CLEAN VOX-STYLE CAPTIONS BAR (Bottom safe zone above Shorts UI) */}
      {activeChunk && (
        <div
          style={{
            position: 'absolute',
            bottom: ctaOpacity > 0.1 ? 315 : 210,
            left: 52,
            right: 52,
            display: 'flex',
            justifyContent: 'center',
            zIndex: 35,
          }}
        >
          <div
            style={{
              backgroundColor: '#1c1917',
              border: '2px solid #1c1917',
              padding: '12px 26px',
              display: 'flex',
              flexWrap: 'wrap',
              justifyContent: 'center',
              gap: '6px 18px',
              maxWidth: 940,
            }}
          >
            {activeChunk.words.map((w, idx) => {
              const isSpoken = t >= w.start - 0.04 && t <= w.end + 0.08;
              return (
                <span
                  key={`${w.start}-${idx}`}
                  style={{
                    fontSize: 44,
                    fontWeight: 800,
                    lineHeight: 1.14,
                    color: isSpoken ? '#fde047' : '#fafaf9',
                  }}
                >
                  {w.text}
                </span>
              );
            })}
          </div>
        </div>
      )}

      {/* TACTILE PAPER CTA BANNER (last 7s) */}
      {ctaOpacity > 0.01 && (
        <div
          style={{
            position: 'absolute',
            bottom: 185,
            left: 52,
            width: 820,
            opacity: ctaOpacity,
            backgroundColor: '#fde047',
            border: '3px solid #1c1917',
            boxShadow: '6px 6px 0px #1c1917',
            padding: '16px 26px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            zIndex: 40,
          }}
        >
          <div>
            <div style={{fontSize: 18, fontWeight: 900, letterSpacing: '0.12em', color: '#1c1917'}}>
              CAŁY ODCINEK #48 · BETTER DEV CLUB
            </div>
            <div style={{fontSize: 32, fontWeight: 900, color: '#1c1917'}}>
              Kliknij powiązane wideo poniżej ↓
            </div>
          </div>
        </div>
      )}

      {/* Top red documentary progress bar */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: `${(frame / durationInFrames) * 100}%`,
          height: 6,
          backgroundColor: '#dc2626',
          zIndex: 50,
        }}
      />
    </AbsoluteFill>
  );
};
