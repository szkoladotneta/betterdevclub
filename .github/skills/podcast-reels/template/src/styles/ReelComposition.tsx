import React, {useMemo} from 'react';
import {
  AbsoluteFill,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  spring,
  interpolate,
  Easing,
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

const FONT_FAMILY = "'LibreFranklinLocal', 'Segoe UI', system-ui, sans-serif";

// Group words into punchy 2-3 word chunks (respecting speaker changes & sentence ends)
function buildChunks(words: WordItem[]): CaptionChunk[] {
  const chunks: CaptionChunk[] = [];
  let cur: WordItem[] = [];

  const flush = () => {
    if (!cur.length) return;
    chunks.push({
      words: cur,
      start: cur[0].start,
      end: cur[cur.length - 1].end,
      speaker: cur[0].speaker,
    });
    cur = [];
  };

  for (const w of words) {
    const speakerChanged = cur.length > 0 && cur[0].speaker !== w.speaker;
    const bigGap = cur.length > 0 && w.start - cur[cur.length - 1].end > 0.65;
    const totalChars = cur.reduce((acc, x) => acc + x.text.length, 0) + w.text.length;

    if (speakerChanged || bigGap || cur.length >= 3 || (cur.length >= 2 && totalChars > 18)) {
      flush();
    }
    cur.push(w);
    if (/[.?!…]$/.test(w.text) && cur.length >= 2) {
      flush();
    }
  }
  flush();
  return chunks;
}

const MotionGraphicsStage: React.FC<{t: number; fps: number}> = ({t, fps}) => {
  // Stage timing:
  // 9.0 - 15.5: Product company (lata)
  // 15.5 - 34.6: Consulting / Software House (1 rok -> handoff)
  // 34.6 - 45.2: Maintenance cost chart ($$$)
  const stageEnter = spring({
    frame: Math.max(0, Math.round((t - 9.0) * fps)),
    fps,
    config: {damping: 16, stiffness: 140},
  });

  const showConsulting = t >= 15.5;
  const consultingSpring = spring({
    frame: Math.max(0, Math.round((t - 15.5) * fps)),
    fps,
    config: {damping: 14, stiffness: 150},
  });

  const showHandoffStamp = t >= 21.8;
  const stampSpring = spring({
    frame: Math.max(0, Math.round((t - 21.8) * fps)),
    fps,
    config: {damping: 12, stiffness: 180},
  });

  const showMaintenance = t >= 34.6;
  const maintSpring = spring({
    frame: Math.max(0, Math.round((t - 34.6) * fps)),
    fps,
    config: {damping: 14, stiffness: 150},
  });

  const bar1H = interpolate(t, [35.0, 36.2], [0, 75], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const bar2H = interpolate(t, [36.0, 37.5], [0, 145], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const bar3H = interpolate(t, [37.2, 39.2], [0, 230], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});

  const productBarW = interpolate(t, [10.0, 14.5], [10, 100], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const consultBarW = interpolate(t, [21.8, 25.0], [5, 100], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  return (
    <div
      style={{
        width: '100%',
        height: '100%',
        background: 'radial-gradient(circle at 50% 20%, #1e1545 0%, #0b0a1a 70%, #060611 100%)',
        position: 'relative',
        overflow: 'hidden',
        padding: '64px 48px 180px 48px',
        boxSizing: 'border-box',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'flex-start',
        gap: 24,
        opacity: stageEnter,
        transform: `translateY(${(1 - stageEnter) * 40}px)`,
      }}
    >
      {/* Subtle tech grid background */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage:
            'linear-gradient(rgba(139,92,246,0.08) 1px, transparent 1px), linear-gradient(90deg, rgba(139,92,246,0.08) 1px, transparent 1px)',
          backgroundSize: '48px 48px',
          pointerEvents: 'none',
        }}
      />

      {!showMaintenance ? (
        <>
          {/* CARD 1: FIRMA PRODUKTOWA */}
          <div
            style={{
              position: 'relative',
              background: 'rgba(15, 23, 42, 0.88)',
              border: `2.5px solid ${showConsulting ? 'rgba(52, 211, 153, 0.35)' : '#34D399'}`,
              borderRadius: 24,
              padding: '26px 30px',
              boxShadow: showConsulting ? 'none' : '0 0 36px rgba(52, 211, 153, 0.25)',
              opacity: showConsulting ? 0.55 : 1,
              transform: `scale(${showConsulting ? 0.96 : 1})`,
              transition: 'all 0.2s ease',
            }}
          >
            <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14}}>
              <div style={{fontSize: 30, fontWeight: 900, color: '#34D399', letterSpacing: 1}}>
                FIRMA PRODUKTOWA
              </div>
              <div
                style={{
                  background: 'rgba(52, 211, 153, 0.16)',
                  color: '#6EE7B7',
                  padding: '6px 16px',
                  borderRadius: 999,
                  fontSize: 22,
                  fontWeight: 800,
                }}
              >
                NA LATA
              </div>
            </div>
            <div style={{fontSize: 26, color: '#E2E8F0', fontWeight: 600, marginBottom: 16}}>
              Architekt pilnuje decyzji, z którymi zespół żyje latami
            </div>
            <div style={{height: 14, background: 'rgba(255,255,255,0.1)', borderRadius: 999, overflow: 'hidden'}}>
              <div
                style={{
                  width: `${productBarW}%`,
                  height: '100%',
                  background: 'linear-gradient(90deg, #10B981, #34D399)',
                  borderRadius: 999,
                }}
              />
            </div>
            <div style={{display: 'flex', justifyContent: 'space-between', marginTop: 8, fontSize: 20, color: '#94A3B8', fontWeight: 700}}>
              <span>Rok 1</span>
              <span>Rok 3</span>
              <span>Rok 5+</span>
            </div>
          </div>

          {/* CARD 2: KONSULTING / SOFTWARE HOUSE */}
          {showConsulting && (
            <div
              style={{
                position: 'relative',
                background: 'rgba(24, 15, 36, 0.92)',
                border: '3px solid #F59E0B',
                borderRadius: 24,
                padding: '26px 30px',
                boxShadow: '0 0 42px rgba(245, 158, 11, 0.28)',
                opacity: consultingSpring,
                transform: `translateY(${(1 - consultingSpring) * 35}px) scale(${0.92 + 0.08 * consultingSpring})`,
              }}
            >
              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14}}>
                <div style={{fontSize: 30, fontWeight: 900, color: '#FBBF24', letterSpacing: 1}}>
                  KONSULTING / SOFTWARE HOUSE
                </div>
                <div
                  style={{
                    background: '#FACC15',
                    color: '#0F172A',
                    padding: '6px 16px',
                    borderRadius: 999,
                    fontSize: 22,
                    fontWeight: 900,
                  }}
                >
                  ~1 ROK
                </div>
              </div>
              <div style={{fontSize: 26, color: '#F8FAFC', fontWeight: 600, marginBottom: 16}}>
                Dowieź projekt w 12 mies. → przekazanie klientowi
              </div>
              <div style={{height: 14, background: 'rgba(255,255,255,0.1)', borderRadius: 999, overflow: 'hidden'}}>
                <div
                  style={{
                    width: `${consultBarW}%`,
                    height: '100%',
                    background: 'linear-gradient(90deg, #F59E0B, #EF4444)',
                    borderRadius: 999,
                  }}
                />
              </div>

              {showHandoffStamp && (
                <div
                  style={{
                    marginTop: 22,
                    display: 'inline-block',
                    background: 'rgba(239, 68, 68, 0.2)',
                    border: '2.5px solid #EF4444',
                    color: '#FCA5A5',
                    padding: '10px 22px',
                    borderRadius: 14,
                    fontSize: 25,
                    fontWeight: 900,
                    letterSpacing: 0.8,
                    transform: `scale(${0.7 + 0.3 * stampSpring}) rotate(-2deg)`,
                    opacity: stampSpring,
                  }}
                >
                  PO ROKU: NIE NASZ PROBLEM
                </div>
              )}
            </div>
          )}
        </>
      ) : (
        /* STAGE 3: MAINTENANCE $$$ CHART */
        <div
          style={{
            position: 'relative',
            background: 'rgba(15, 23, 42, 0.9)',
            border: '3px solid #EF4444',
            borderRadius: 26,
            padding: '28px 34px',
            boxShadow: '0 0 48px rgba(239, 68, 68, 0.25)',
            opacity: maintSpring,
            transform: `scale(${0.92 + 0.08 * maintSpring})`,
          }}
        >
          <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 18}}>
            <div style={{fontSize: 30, fontWeight: 900, color: '#F87171', letterSpacing: 0.8}}>
              KOSZT UTRZYMANIA KODU
            </div>
            <div
              style={{
                background: '#FACC15',
                color: '#0F172A',
                padding: '6px 18px',
                borderRadius: 12,
                fontSize: 26,
                fontWeight: 900,
                transform: 'rotate(3deg)',
              }}
            >
              $$$
            </div>
          </div>

          {/* Animated Bar Chart */}
          <div
            style={{
              height: 270,
              display: 'flex',
              alignItems: 'flex-end',
              justifyContent: 'space-around',
              padding: '0 24px 10px 24px',
              borderBottom: '2px solid rgba(255,255,255,0.18)',
            }}
          >
            {[
              {label: 'Rok 1\n(Build)', h: bar1H, color: 'linear-gradient(180deg, #8B5CF6, #6D28D9)', tag: '$'},
              {label: 'Rok 2\n(Fixy)', h: bar2H, color: 'linear-gradient(180deg, #F59E0B, #D97706)', tag: '$$'},
              {label: 'Rok 3\n(Utrzymanie)', h: bar3H, color: 'linear-gradient(180deg, #EF4444, #B91C1C)', tag: '$$$'},
            ].map((b, idx) => (
              <div key={idx} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10, width: 170}}>
                <div style={{fontSize: 28, fontWeight: 900, color: '#FACC15'}}>{b.tag}</div>
                <div
                  style={{
                    width: 110,
                    height: b.h,
                    background: b.color,
                    borderRadius: '14px 14px 4px 4px',
                    boxShadow: '0 8px 24px rgba(0,0,0,0.4)',
                  }}
                />
              </div>
            ))}
          </div>
          <div style={{display: 'flex', justifyContent: 'space-around', marginTop: 12, textAlign: 'center'}}>
            <div style={{fontSize: 21, fontWeight: 700, color: '#CBD5E1', width: 170}}>Rok 1 (Build)</div>
            <div style={{fontSize: 21, fontWeight: 700, color: '#CBD5E1', width: 170}}>Rok 2 (Fixy)</div>
            <div style={{fontSize: 21, fontWeight: 800, color: '#FCA5A5', width: 170}}>Rok 3 (Maintenance)</div>
          </div>

          {t >= 44.0 && (
            <div
              style={{
                marginTop: 16,
                textAlign: 'center',
                fontSize: 24,
                fontWeight: 800,
                color: '#E2E8F0',
                background: 'rgba(124, 58, 237, 0.35)',
                padding: '8px 18px',
                borderRadius: 12,
              }}
            >
              „Nie moje słowa, żeby nie było...”
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export const ReelComposition: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const t = frame / fps;

  const words = rawWords as WordItem[];
  const chunks = useMemo(() => buildChunks(words), [words]);

  // Active caption chunk
  const activeChunk = chunks.find((c) => t >= c.start - 0.05 && t <= c.end + 0.18);
  const activeSpeaker: 'KAJETAN' | 'PIOTREK' = activeChunk ? activeChunk.speaker : 'KAJETAN';

  // Show motion graphics in bottom half between 9.0s and 45.2s
  const showGraphics = t >= 9.0 && t < 45.2;

  // Hook banner visible 0.0s -> 4.3s
  const hookIn = spring({frame, fps, config: {damping: 14, stiffness: 170}});
  const hookOut = interpolate(t, [3.8, 4.35], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const showHook = t < 4.4;

  // Mid-video CTA pill (appears at 17.5s-25.5s AND 53.0s-60.4s — solves drop-off before end!)
  const cta1 =
    interpolate(t, [17.5, 18.1], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) *
    interpolate(t, [24.8, 25.5], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cta2 =
    interpolate(t, [53.0, 53.6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) *
    interpolate(t, [60.2, 60.8], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const ctaOpacity = Math.max(cta1, cta2);

  // Subtle progress bar at very top
  const progressPct = (frame / durationInFrames) * 100;

  return (
    <AbsoluteFill style={{backgroundColor: '#050510', fontFamily: FONT_FAMILY}}>
      <style>{`
        @font-face {
          font-family: 'LibreFranklinLocal';
          src: url('${staticFile('LibreFranklin.ttf')}') format('truetype');
          font-weight: 100 900;
          font-style: normal;
        }
      `}</style>

      {/* TOP HALF (960px tall): KAJETAN (right half of 1920x1080 source) */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: 1080,
          height: 960,
          overflow: 'hidden',
        }}
      >
        <OffthreadVideo
          src={staticFile('clip.mp4')}
          style={{
            position: 'absolute',
            top: -50,
            left: -1080,
            width: 2160,
            height: 1215,
            objectFit: 'cover',
          }}
        />
        {/* Subtle top gradient for header readability */}
        <div
          style={{
            position: 'absolute',
            top: 0,
            left: 0,
            right: 0,
            height: 220,
            background: 'linear-gradient(180deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0) 100%)',
          }}
        />
        {/* Speaker badge on Kajetan when speaking */}
        {activeSpeaker === 'KAJETAN' && (
          <div
            style={{
              position: 'absolute',
              bottom: 66,
              left: 40,
              background: 'rgba(10, 10, 22, 0.82)',
              border: '1.5px solid rgba(139, 92, 246, 0.7)',
              borderRadius: 999,
              padding: '8px 20px',
              display: 'flex',
              alignItems: 'center',
              gap: 10,
              color: '#FFFFFF',
              fontSize: 24,
              fontWeight: 800,
              letterSpacing: 1.2,
            }}
          >
            <span
              style={{
                width: 12,
                height: 12,
                borderRadius: '50%',
                background: '#A855F7',
                boxShadow: '0 0 10px #A855F7',
              }}
            />
            KAJETAN
          </div>
        )}
      </div>

      {/* BOTTOM HALF (960px tall): PIOTREK OR ANIMATED GRAPHICS */}
      <div
        style={{
          position: 'absolute',
          top: 960,
          left: 0,
          width: 1080,
          height: 960,
          overflow: 'hidden',
        }}
      >
        {/* Always keep Piotrek's video ready underneath; mute so audio plays once from top video */}
        <OffthreadVideo
          src={staticFile('clip.mp4')}
          muted
          style={{
            position: 'absolute',
            top: -50,
            left: 0,
            width: 2160,
            height: 1215,
            objectFit: 'cover',
            opacity: showGraphics ? 0 : 1,
          }}
        />

        {showGraphics && <MotionGraphicsStage t={t} fps={fps} />}

        {/* Speaker badge on Piotrek when speaking */}
        {!showGraphics && activeSpeaker === 'PIOTREK' && (
          <div
            style={{
              position: 'absolute',
              top: 66,
              left: 40,
              background: 'rgba(10, 10, 22, 0.85)',
              border: '1.5px solid rgba(56, 189, 248, 0.85)',
              borderRadius: 999,
              padding: '8px 20px',
              display: 'flex',
              alignItems: 'center',
              gap: 10,
              color: '#FFFFFF',
              fontSize: 24,
              fontWeight: 800,
              letterSpacing: 1.2,
            }}
          >
            <span
              style={{
                width: 12,
                height: 12,
                borderRadius: '50%',
                background: '#38BDF8',
                boxShadow: '0 0 10px #38BDF8',
              }}
            />
            PIOTREK
          </div>
        )}
      </div>

      {/* PURPLE GLOWING DIVIDER LINE AT SEAM */}
      <div
        style={{
          position: 'absolute',
          top: 957,
          left: 0,
          width: 1080,
          height: 6,
          background: 'linear-gradient(90deg, #6D28D9 0%, #A855F7 50%, #FACC15 100%)',
          boxShadow: '0 0 18px rgba(168, 85, 247, 0.8)',
        }}
      />

      {/* TOP EPISODE PILL */}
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
            background: 'rgba(10, 10, 20, 0.78)',
            border: '1.5px solid rgba(255,255,255,0.2)',
            borderRadius: 999,
            padding: '10px 26px',
            display: 'flex',
            alignItems: 'center',
            gap: 12,
            color: '#FFFFFF',
            fontSize: 25,
            fontWeight: 800,
            letterSpacing: 1.4,
            boxShadow: '0 6px 24px rgba(0,0,0,0.45)',
          }}
        >
          <span style={{width: 11, height: 11, borderRadius: '50%', background: '#EF4444'}} />
          BETTER DEV CLUB #48
        </div>
      </div>

      {/* OPENING HOOK BANNER (0.0s - 4.3s) */}
      {showHook && (
        <div
          style={{
            position: 'absolute',
            top: 158,
            left: 50,
            right: 50,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: 6,
            opacity: hookIn * hookOut,
            transform: `scale(${0.86 + 0.14 * hookIn}) translateY(${(1 - hookOut) * -30}px)`,
          }}
        >
          <div
            style={{
              background: '#FFFFFF',
              color: '#09090B',
              fontSize: 58,
              fontWeight: 900,
              padding: '10px 30px',
              borderRadius: 18,
              letterSpacing: -0.5,
              boxShadow: '0 10px 30px rgba(0,0,0,0.45)',
            }}
          >
            SOFTWARE HOUSE
          </div>
          <div
            style={{
              background: '#FACC15',
              color: '#09090B',
              fontSize: 56,
              fontWeight: 900,
              padding: '10px 30px',
              borderRadius: 18,
              letterSpacing: -0.5,
              boxShadow: '0 10px 30px rgba(0,0,0,0.45)',
            }}
          >
            CHCE ZŁEGO KODU?!
          </div>
        </div>
      )}

      {/* CENTER KARAOKE CAPTIONS ON THE SPLIT SEAM */}
      {activeChunk && (
        <div
          style={{
            position: 'absolute',
            top: 904,
            left: 36,
            right: 36,
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            flexWrap: 'wrap',
            gap: 14,
            zIndex: 20,
          }}
        >
          {activeChunk.words.map((w, i) => {
            const nextW = activeChunk.words[i + 1];
            const isActive =
              t >= w.start - 0.02 && (nextW ? t < nextW.start - 0.02 : t <= w.end + 0.15);
            const isPiotrek = w.speaker === 'PIOTREK';
            const pillBg = isPiotrek ? '#0284C7' : '#7C3AED';
            return (
              <span
                key={`${w.start}-${i}`}
                style={{
                  fontSize: 58,
                  fontWeight: 900,
                  textTransform: 'uppercase',
                  color: '#FFFFFF',
                  padding: isActive ? '6px 20px' : '6px 8px',
                  borderRadius: 16,
                  background: isActive ? pillBg : 'transparent',
                  boxShadow: isActive ? `0 6px 24px ${pillBg}99` : 'none',
                  textShadow:
                    '-3px -3px 0 #000, 3px -3px 0 #000, -3px 3px 0 #000, 3px 3px 0 #000, 0 5px 14px rgba(0,0,0,0.9)',
                  transform: isActive ? 'scale(1.07)' : 'scale(1)',
                  lineHeight: 1.1,
                }}
              >
                {w.text}
              </span>
            );
          })}
        </div>
      )}

      {/* MID-VIDEO NON-INTRUSIVE CTA PILL (Safe zone above YT Shorts native overlay) */}
      {ctaOpacity > 0.01 && (
        <div
          style={{
            position: 'absolute',
            bottom: 235,
            left: 44,
            opacity: ctaOpacity,
            transform: `translateX(${(1 - ctaOpacity) * -40}px)`,
            zIndex: 25,
          }}
        >
          <div
            style={{
              background: 'rgba(15, 23, 42, 0.92)',
              border: '2px solid #FACC15',
              borderRadius: 18,
              padding: '14px 24px',
              display: 'flex',
              alignItems: 'center',
              gap: 14,
              boxShadow: '0 10px 30px rgba(0,0,0,0.6)',
            }}
          >
            <div
              style={{
                width: 40,
                height: 40,
                borderRadius: 10,
                background: '#EF4444',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#FFFFFF',
                fontSize: 22,
                fontWeight: 900,
              }}
            >
              ▶
            </div>
            <div>
              <div style={{fontSize: 22, fontWeight: 900, color: '#FACC15', letterSpacing: 0.4}}>
                CAŁY ODCINEK #48 ↓
              </div>
              <div style={{fontSize: 20, fontWeight: 700, color: '#F1F5F9'}}>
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
          background: 'linear-gradient(90deg, #7C3AED, #FACC15)',
          zIndex: 30,
        }}
      />
    </AbsoluteFill>
  );
};
