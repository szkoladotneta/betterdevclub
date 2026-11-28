import React from 'react';
import {
  AbsoluteFill,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
  Img,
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
    const tooLong = current.length >= 5 || (current.map((x) => x.text).join(' ').length + w.text.length > 30);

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

// High-impact full-screen kinetic typography flashes (Diary of a CEO signature pacing!)
type ImpactCard = {
  start: number;
  end: number;
  eyebrow: string;
  headline: string;
  accentWord: string;
  sub: string;
};

const IMPACT_CARDS: ImpactCard[] = [
  {
    start: 14.4,
    end: 16.0,
    eyebrow: 'ZASADA #1',
    headline: 'PRODUKT =',
    accentWord: 'NA LATA',
    sub: 'Architektura zwraca się codziennie',
  },
  {
    start: 26.8,
    end: 28.6,
    eyebrow: 'KONSULTING',
    headline: 'PO ROKU',
    accentWord: 'HANDOFF',
    sub: '„Kompletnie nas nie interesuje”',
  },
  {
    start: 42.8,
    end: 44.8,
    eyebrow: 'CENA UTRZYMANIA',
    headline: 'IM CIĘŻEJ,',
    accentWord: 'TYM DROŻEJ',
    sub: 'Rozliczenie Time & Materials',
  },
];

export const VariantFDiaryCEO: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const t = frame / fps;

  // Dynamic 2-camera cuts: Kajetan default, Piotrek on reactions (15.0-15.6, 27.5-28.5, 47.4-50.2)
  const isPiotrekShot =
    (t >= 18.8 && t <= 20.1) ||
    (t >= 36.2 && t <= 37.8) ||
    (t >= 47.45 && t <= 50.25);

  // Slow cinematic push-in zoom across the whole shot
  const slowPush = interpolate(t % 12, [0, 12], [1.04, 1.14]);
  const activeImpact = IMPACT_CARDS.find((c) => t >= c.start && t <= c.end);
  const activeChunk = CHUNKS.find((c) => t >= c.start - 0.08 && t <= c.end + 0.16);

  // Cold-open dramatic title (0.0s - 3.0s)
  const coldOpenOpacity = interpolate(t, [0, 0.35, 2.5, 3.1], [0, 1, 1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Related Video Thumbnail CTA (19s-26s and 53.5s-60.5s)
  const ctaOpacity = (() => {
    if (t >= 19.0 && t <= 25.5) {
      return interpolate(t, [19.0, 19.4, 25.0, 25.5], [0, 1, 1, 0], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      });
    }
    if (t >= 53.5 && t <= 60.5) {
      return interpolate(t, [53.5, 54.0, 60.1, 60.5], [0, 1, 1, 0], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      });
    }
    return 0;
  })();

  const impactSpring = activeImpact
    ? spring({
        frame: Math.max(0, frame - Math.round(activeImpact.start * fps)),
        fps,
        config: {damping: 16, stiffness: 200},
      })
    : 0;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#050507',
        fontFamily: "'Libre Franklin', system-ui, sans-serif",
        overflow: 'hidden',
      }}
    >
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;0,900;1,700&display=swap');
        @font-face {
          font-family: 'Libre Franklin';
          src: url('${staticFile('LibreFranklin.ttf')}') format('truetype');
          font-weight: 100 900;
        }
      `}</style>

      {/* FULL-SCREEN 9:16 CINEMATIC PODCAST CAMERA */}
      <AbsoluteFill style={{overflow: 'hidden'}}>
        <div
          style={{
            position: 'absolute',
            top: 0,
            left: isPiotrekShot ? 0 : -1920,
            width: 3840,
            height: 1920,
            transform: `scale(${slowPush})`,
            transformOrigin: isPiotrekShot ? '25% 42%' : '75% 42%',
            // Moody Diary-of-a-CEO contrast & slight desaturation
            filter: 'contrast(1.14) saturate(0.84) brightness(0.92)',
          }}
        >
          <OffthreadVideo
            src={staticFile('clip.mp4')}
            style={{
              width: 3840,
              height: 2160,
              marginTop: -120,
              objectFit: 'cover',
            }}
          />
        </div>
      </AbsoluteFill>

      {/* CINEMATIC VIGNETTE + TOP/BOTTOM DARK GRADIENTS */}
      <AbsoluteFill
        style={{
          background:
            'radial-gradient(ellipse 90% 75% at 50% 42%, rgba(0,0,0,0) 35%, rgba(0,0,0,0.78) 100%)',
          pointerEvents: 'none',
        }}
      />
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(180deg, rgba(0,0,0,0.62) 0%, rgba(0,0,0,0) 24%, rgba(0,0,0,0) 56%, rgba(0,0,0,0.88) 100%)',
          pointerEvents: 'none',
        }}
      />

      {/* TOP MINIMAL PODCAST BRANDING (Diary of a CEO style) */}
      <div
        style={{
          position: 'absolute',
          top: 64,
          left: 0,
          right: 0,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 6,
          zIndex: 20,
        }}
      >
        <span
          style={{
            fontSize: 20,
            fontWeight: 700,
            letterSpacing: '0.28em',
            color: 'rgba(255,255,255,0.72)',
            textTransform: 'uppercase',
          }}
        >
          BETTER DEV CLUB
        </span>
        <div style={{width: 44, height: 2, backgroundColor: '#eab308'}} />
      </div>

      {/* COLD-OPEN DRAMATIC HOOK TITLE (0.0s - 3.1s) */}
      {coldOpenOpacity > 0.01 && (
        <div
          style={{
            position: 'absolute',
            top: 230,
            left: 70,
            right: 70,
            opacity: coldOpenOpacity,
            transform: `translateY(${(1 - coldOpenOpacity) * 16}px)`,
            textAlign: 'center',
            zIndex: 25,
          }}
        >
          <div
            style={{
              fontFamily: "'Playfair Display', Georgia, serif",
              fontSize: 66,
              fontWeight: 900,
              color: '#ffffff',
              lineHeight: 1.08,
              textShadow: '0 8px 34px rgba(0,0,0,0.85)',
            }}
          >
            Brutalna prawda o{' '}
            <span style={{color: '#facc15', fontStyle: 'italic'}}>software house’ach</span>
          </div>
        </div>
      )}

      {/* FULL-SCREEN KINETIC TYPOGRAPHY IMPACT FLASHES (1.5-2s beats) */}
      {activeImpact && (
        <AbsoluteFill
          style={{
            backgroundColor: '#09090d',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '0 80px',
            zIndex: 35,
          }}
        >
          <div
            style={{
              transform: `scale(${interpolate(impactSpring, [0, 1], [0.9, 1])})`,
              opacity: impactSpring,
              textAlign: 'center',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: 20,
            }}
          >
            <span
              style={{
                fontSize: 24,
                fontWeight: 700,
                letterSpacing: '0.26em',
                color: '#facc15',
              }}
            >
              {activeImpact.eyebrow}
            </span>
            <div
              style={{
                fontFamily: "'Playfair Display', Georgia, serif",
                fontSize: 104,
                fontWeight: 900,
                color: '#ffffff',
                lineHeight: 1.02,
              }}
            >
              {activeImpact.headline}
              <br />
              <span style={{color: '#facc15', fontStyle: 'italic'}}>{activeImpact.accentWord}</span>
            </div>
            <div
              style={{
                fontSize: 32,
                fontWeight: 500,
                color: 'rgba(255,255,255,0.72)',
                marginTop: 8,
              }}
            >
              {activeImpact.sub}
            </div>
          </div>
        </AbsoluteFill>
      )}

      {/* CALM CINEMATIC CAPTIONS (Modern Wisdom / DOAC style — NO loud boxes) */}
      {activeChunk && !activeImpact && (
        <div
          style={{
            position: 'absolute',
            bottom: 430,
            left: 68,
            right: 68,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: 10,
            zIndex: 30,
          }}
        >
          {isPiotrekShot && (
            <span
              style={{
                fontSize: 20,
                fontWeight: 700,
                letterSpacing: '0.22em',
                color: '#facc15',
                textTransform: 'uppercase',
              }}
            >
              PIOTREK
            </span>
          )}
          <div
            style={{
              display: 'flex',
              flexWrap: 'wrap',
              justifyContent: 'center',
              gap: '8px 18px',
              textAlign: 'center',
            }}
          >
            {activeChunk.words.map((w, idx) => {
              const isSpoken = t >= w.start - 0.04 && t <= w.end + 0.08;
              return (
                <span
                  key={`${w.start}-${idx}`}
                  style={{
                    fontSize: 58,
                    fontWeight: 800,
                    lineHeight: 1.15,
                    color: isSpoken ? '#facc15' : '#ffffff',
                    textShadow: '0 4px 20px rgba(0,0,0,0.95), 0 2px 6px rgba(0,0,0,0.95)',
                  }}
                >
                  {w.text}
                </span>
              );
            })}
          </div>
        </div>
      )}

      {/* YOUTUBE 2026 RELATED-VIDEO THUMBNAIL OVERLAY CTA */}
      {ctaOpacity > 0.01 && !activeImpact && (
        <div
          style={{
            position: 'absolute',
            bottom: 185,
            left: 56,
            width: 820,
            opacity: ctaOpacity,
            transform: `translateY(${(1 - ctaOpacity) * 18}px)`,
            backgroundColor: 'rgba(14, 14, 20, 0.88)',
            border: '1.5px solid rgba(250, 204, 21, 0.55)',
            borderRadius: 16,
            padding: '18px 24px',
            display: 'flex',
            alignItems: 'center',
            gap: 20,
            zIndex: 40,
          }}
        >
          <Img
            src={staticFile('bdc-logo.png')}
            style={{
              width: 72,
              height: 72,
              borderRadius: 10,
              backgroundColor: '#f5f5f5',
              padding: 4,
              flexShrink: 0,
            }}
          />
          <div style={{display: 'flex', flexDirection: 'column', gap: 4}}>
            <span
              style={{
                fontSize: 20,
                fontWeight: 700,
                letterSpacing: '0.14em',
                color: '#facc15',
              }}
            >
              CAŁA ROZMOWA · ODCINEK #48
            </span>
            <span
              style={{
                fontSize: 33,
                fontWeight: 800,
                color: '#ffffff',
                lineHeight: 1.15,
              }}
            >
              Obejrzyj powiązane wideo poniżej ↓
            </span>
          </div>
        </div>
      )}

      {/* Hairline gold progress bar */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: `${(frame / durationInFrames) * 100}%`,
          height: 5,
          backgroundColor: '#facc15',
          zIndex: 50,
        }}
      />
    </AbsoluteFill>
  );
};
