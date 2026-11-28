import React from 'react';
import {
  AbsoluteFill,
  Audio,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
} from 'remotion';
import captionsData from './captions.json';
import {
  CaptionWord,
  MONO_FONT,
  PIXEL_CARD,
  PixelClaudeBot,
  PixelCloud,
  PixelCodexBot,
  PixelOctocat,
  RetroKaraoke,
  StageClearCurtain,
  buildChunks,
} from './retroSprites';

const words = captionsData as CaptionWord[];
const CHUNKS = buildChunks(words, 4, 26);

const getActiveSpeaker = (t: number): 'KAJETAN' | 'PIOTREK' => {
  for (let i = words.length - 1; i >= 0; i--) {
    if (words[i].start <= t + 0.08) return words[i].speaker;
  }
  return 'KAJETAN';
};

const SEAM_BEATS = [
  {start: 0, end: 12.0, label: 'FIRMA PRODUKTOWA'},
  {start: 12.0, end: 25.0, label: 'SOFTWARE HOUSE'},
  {start: 25.0, end: 34.0, label: 'KOGO CYTUJESZ?!'},
  {start: 34.0, end: 55.0, label: 'PRODUKT VS SH'},
  {start: 55.0, end: 62.0, label: 'BETTER DEV CLUB'},
];

export const RetroV2Clip1: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  const activeSpeaker = getActiveSpeaker(t);
  const isPiotrek = activeSpeaker === 'PIOTREK';
  const activeChunk = CHUNKS.find((c) => t >= c.start - 0.04 && t <= c.end + 0.12);
  const activeSeam = SEAM_BEATS.find((b) => t >= b.start && t < b.end)?.label ?? 'BETTER DEV CLUB';

  const cloud1X = ((frame * 0.7) % 1260) - 160;
  const cloud2X = ((frame * 0.45 + 620) % 1260) - 160;

  const octocatX = 95 + Math.sin(t * 1.0) * 65;
  const codexX = 480 + Math.cos(t * 0.9) * 80;
  const claudeX = 875 + Math.sin(t * 1.1 + 1.4) * 60;

  const scene: 'PRODUCT' | 'SH_TRAP' | 'INTERRUPT' | 'BATTLE' =
    t < 12.0 ? 'PRODUCT' : t < 25.0 ? 'SH_TRAP' : t < 34.0 ? 'INTERRUPT' : 'BATTLE';

  const hours = Math.floor(interpolate(t, [12, 25], [120, 960], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));

  return (
    <AbsoluteFill style={{backgroundColor: '#0f172a', overflow: 'hidden'}}>
      {/* Subtle 8-bit chiptune SFX accents at key beats */}
      <Sequence from={Math.round(12.2 * fps)} durationInFrames={30}>
        <Audio src={staticFile('sfx_powerup.wav')} volume={0.28} />
      </Sequence>
      <Sequence from={Math.round(25.0 * fps)} durationInFrames={30}>
        <Audio src={staticFile('sfx_coin.wav')} volume={0.32} />
      </Sequence>
      <Sequence from={Math.round(55.0 * fps)} durationInFrames={40}>
        <Audio src={staticFile('sfx_clear.wav')} volume={0.30} />
      </Sequence>

      {/* ==================== TOP 1/3 (0..640px): 8-BIT GAME STAGE ==================== */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: 640,
          backgroundColor: '#5c94fc',
          overflow: 'hidden',
        }}
      >
        <PixelCloud x={cloud1X} y={70} scale={0.95} />
        <PixelCloud x={cloud2X} y={180} scale={0.8} />

        {/* Episode HUD top-left */}
        <div
          style={{
            position: 'absolute',
            top: 46,
            left: 44,
            padding: '8px 18px',
            backgroundColor: '#1e293b',
            color: '#fffdf5',
            fontFamily: MONO_FONT,
            fontSize: 20,
            fontWeight: 900,
            boxShadow: '4px 4px 0 rgba(0,0,0,0.3)',
          }}
        >
          BDC · #048
        </div>

        {/* SCENE 1 (0-12s): Firma Produktowa — budowa solidnego zamku na lata */}
        {scene === 'PRODUCT' && (
          <div style={{position: 'absolute', top: 112, left: 48, right: 48, display: 'flex', gap: 22, alignItems: 'center'}}>
            <div style={{...PIXEL_CARD, flex: 1, padding: '24px 26px'}}>
              <div style={{fontSize: 22, fontWeight: 900, color: '#16a34a', marginBottom: 8}}>
                ★ MODEL 01 · PRODUKT
              </div>
              <div style={{fontSize: 36, fontWeight: 900, color: '#0f172a', lineHeight: 1.15}}>
                Architekt na 5+ lat
              </div>
              <div style={{marginTop: 18, display: 'flex', alignItems: 'center', gap: 12}}>
                <span style={{fontSize: 20, fontWeight: 800, color: '#334155'}}>HP KODU</span>
                <div style={{flex: 1, height: 22, border: '3px solid #1e293b', backgroundColor: '#e2e8f0'}}>
                  <div
                    style={{
                      width: `${interpolate(t, [0, 10], [35, 96], {extrapolateRight: 'clamp'})}%`,
                      height: '100%',
                      backgroundColor: '#22c55e',
                    }}
                  />
                </div>
              </div>
            </div>
            {/* Pixel Castle Icon */}
            <div style={{...PIXEL_CARD, padding: '22px 26px', backgroundColor: '#dcfce7', textAlign: 'center'}}>
              <div style={{fontSize: 56}}>🏰</div>
              <div style={{fontSize: 20, fontWeight: 900, color: '#166534', marginTop: 6}}>SOLID</div>
            </div>
          </div>
        )}

        {/* SCENE 2 (12-25s): Software House — pętla ciężkiego utrzymania + licznik godzin */}
        {scene === 'SH_TRAP' && (
          <div style={{position: 'absolute', top: 108, left: 48, right: 48}}>
            <div style={{...PIXEL_CARD, padding: 0, overflow: 'hidden'}}>
              <div
                style={{
                  backgroundColor: '#fef08a',
                  borderBottom: '4px solid #1e293b',
                  padding: '10px 20px',
                  display: 'flex',
                  justifyContent: 'space-between',
                  fontSize: 22,
                  fontWeight: 900,
                  color: '#0f172a',
                }}
              >
                <span>⚡ SOFTWARE HOUSE LOOP</span>
                <span style={{color: '#dc2626'}}>+{hours}h $$$</span>
              </div>
              <div
                style={{
                  padding: '24px 20px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  gap: 10,
                  backgroundImage: 'radial-gradient(#cbd5e1 2px, transparent 2px)',
                  backgroundSize: '20px 20px',
                }}
              >
                {[
                  {t: '1 ROK', s: 'deliver', bg: '#dbeafe'},
                  {t: 'CIĘŻKI KOD', s: 'utrzymanie', bg: '#fed7aa'},
                  {t: 'OPŁATY', s: 'charge $$$', bg: '#bbf7d0'},
                ].map((box, i) => {
                  const active = Math.floor((t - 12) / 1.4) % 3 === i;
                  return (
                    <React.Fragment key={i}>
                      <div
                        style={{
                          flex: 1,
                          backgroundColor: box.bg,
                          border: '3px solid #1e293b',
                          boxShadow: active ? '5px 5px 0 #ea580c' : '3px 3px 0 #1e293b',
                          padding: '16px 10px',
                          textAlign: 'center',
                          transform: active ? 'translateY(-6px)' : 'none',
                        }}
                      >
                        <div style={{fontSize: 24, fontWeight: 900, color: '#0f172a'}}>{box.t}</div>
                        <div style={{fontSize: 18, fontWeight: 700, color: '#475569', marginTop: 4}}>{box.s}</div>
                      </div>
                      {i < 2 && <div style={{fontSize: 30, fontWeight: 900, color: '#0f172a'}}>→</div>}
                    </React.Fragment>
                  );
                })}
              </div>
            </div>
          </div>
        )}

        {/* SCENE 3 (25-34s): BOSS INTERRUPT — "KOGO CYTUJESZ?!" */}
        {scene === 'INTERRUPT' && (
          <div style={{position: 'absolute', top: 112, left: 56, right: 56, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 16}}>
            <div
              style={{
                backgroundColor: '#ef4444',
                border: '4px solid #1e293b',
                boxShadow: '5px 5px 0 #1e293b',
                padding: '6px 22px',
                fontFamily: MONO_FONT,
                fontSize: 24,
                fontWeight: 900,
                color: '#ffffff',
              }}
            >
              ! PLAYER 2 INTERRUPT (PIOTREK) !
            </div>
            <div
              style={{
                ...PIXEL_CARD,
                padding: '28px 36px',
                textAlign: 'center',
                width: '100%',
                transform: `scale(${spring({frame: Math.max(0, Math.round((t - 25.0) * fps)), fps, config: {damping: 12, stiffness: 190}})})`,
              }}
            >
              <div style={{fontSize: 56, fontWeight: 900, color: '#0f172a'}}>
                „KOGO CYTUJESZ?!”
              </div>
              <div style={{fontSize: 24, fontWeight: 800, color: '#ea580c', marginTop: 8}}>
                (Nikogo z aktualnej firmy! 😅)
              </div>
            </div>
          </div>
        )}

        {/* SCENE 4 (34-55s): Compact 8-bit VS Battle Bars */}
        {scene === 'BATTLE' && (
          <div style={{position: 'absolute', top: 112, left: 48, right: 48, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20}}>
            <div style={{...PIXEL_CARD, padding: '20px 22px'}}>
              <div style={{fontSize: 26, fontWeight: 900, color: '#16a34a', marginBottom: 12}}>★ PRODUKT</div>
              <div style={{fontSize: 20, fontWeight: 800, color: '#0f172a', marginBottom: 6}}>PROSTOTA: 9/10</div>
              <div style={{display: 'flex', gap: 4}}>
                {Array.from({length: 10}).map((_, i) => (
                  <div key={i} style={{flex: 1, height: 18, backgroundColor: i < 9 ? '#22c55e' : '#e2e8f0', border: '2px solid #1e293b'}} />
                ))}
              </div>
              <div style={{fontSize: 19, fontWeight: 700, color: '#475569', marginTop: 12}}>Cel: rozwój na lata</div>
            </div>

            <div style={{...PIXEL_CARD, padding: '20px 22px'}}>
              <div style={{fontSize: 26, fontWeight: 900, color: '#ea580c', marginBottom: 12}}>⚡ SOFTWARE HOUSE</div>
              <div style={{fontSize: 20, fontWeight: 800, color: '#0f172a', marginBottom: 6}}>GODZINY: 10/10</div>
              <div style={{display: 'flex', gap: 4}}>
                {Array.from({length: 10}).map((_, i) => (
                  <div key={i} style={{flex: 1, height: 18, backgroundColor: '#ef4444', border: '2px solid #1e293b'}} />
                ))}
              </div>
              <div style={{fontSize: 19, fontWeight: 700, color: '#475569', marginTop: 12}}>Cel: faktura T&M</div>
            </div>
          </div>
        )}

        {/* 3-Mascot Better Dev Club Squad walking on the grass */}
        <PixelOctocat x={octocatX} bottom={42} frame={frame} />
        <PixelCodexBot x={codexX} bottom={42} frame={frame} />
        <PixelClaudeBot x={claudeX} bottom={42} frame={frame} flip />

        {/* Grass + Brick Divider at bottom of 1/3 stage */}
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            bottom: 30,
            height: 16,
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
            height: 30,
            backgroundColor: '#c96b3b',
            backgroundImage: 'repeating-linear-gradient(90deg, #9a4a24 0px, #9a4a24 4px, transparent 4px, transparent 44px)',
            borderBottom: '4px solid #1e293b',
          }}
        />
      </div>

      {/* ==================== BOTTOM 2/3 (640..1920px = 1280px): TALKING HEAD ==================== */}
      <div
        style={{
          position: 'absolute',
          top: 640,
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
            left: isPiotrek ? 0 : -1330,
            width: 2660,
            height: 1496,
            objectFit: 'cover',
            transform: `translate(${isPiotrek ? -125 : -125}px, ${isPiotrek ? -115 : -195}px)`,
          }}
        />
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            bottom: 0,
            height: 400,
            background: 'linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(0,0,0,0.78) 100%)',
          }}
        />

        {/* Retro 8-bit Karaoke Box */}
        <RetroKaraoke chunk={activeChunk} t={t} bottom={135} />
      </div>

      {/* SEAM LABEL RIGHT ON THE 1/3 LINE */}
      {t < 55.0 && (
        <div
          style={{
            position: 'absolute',
            top: 608,
            left: 0,
            right: 0,
            display: 'flex',
            justifyContent: 'center',
            pointerEvents: 'none',
          }}
        >
          <div
            style={{
              ...PIXEL_CARD,
              padding: '8px 28px',
              fontSize: 28,
              fontWeight: 900,
              color: '#0f172a',
              letterSpacing: '0.06em',
            }}
          >
            {activeSeam}
          </div>
        </div>
      )}

      {/* SLIDING GAME-STYLE "STAGE CLEAR" END CURTAIN (drops down at 55.0s!) */}
      <StageClearCurtain
        t={t}
        startSec={55.0}
        fps={fps}
        frame={frame}
        subtitle="Pełna 45-min rozmowa czeka na kanale"
      />
    </AbsoluteFill>
  );
};
