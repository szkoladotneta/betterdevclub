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
import captionsData from './captions2_tight.json';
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

const rawWords = captionsData as CaptionWord[];
const cleanWords = rawWords.filter((w) => !(w.speaker === 'KAJETAN' && w.start >= 18.0));
const CHUNKS = buildChunks(cleanWords, 4, 26);

const SEAM_BEATS = [
  {start: 0, end: 4.55, label: 'ZASADA #1'},
  {start: 4.55, end: 9.15, label: 'ROLA REGULARA'},
  {start: 9.15, end: 14.95, label: 'EXTRA NINJA MODE'},
  {start: 14.95, end: 19.2, label: 'ZA TYLE SPRZEDAMY'},
  {start: 19.2, end: 25.0, label: 'NA WIZYTÓWCE'},
];

export const RetroV2Clip2: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  const activeSpeaker: 'KAJETAN' | 'PIOTREK' = t >= 14.95 && t < 18.35 ? 'KAJETAN' : 'PIOTREK';
  const isPiotrek = activeSpeaker === 'PIOTREK';
  const activeChunk = CHUNKS.find((c) => t >= c.start - 0.04 && t <= c.end + 0.14);
  const activeSeam = SEAM_BEATS.find((b) => t >= b.start && t < b.end)?.label ?? 'BETTER DEV CLUB';

  const cloud1X = ((frame * 0.8) % 1260) - 160;
  const cloud2X = ((frame * 0.5 + 580) % 1260) - 160;

  const octocatX = 95 + Math.sin(t * 1.15) * 65;
  const codexX = 480 + Math.cos(t * 1.0) * 80;
  const claudeX = 875 + Math.sin(t * 1.2 + 1.5) * 60;

  const scene: 'RULES' | 'COFFEE' | 'NINJA' | 'SELL' | 'CARD' =
    t < 4.55
      ? 'RULES'
      : t < 9.15
      ? 'COFFEE'
      : t < 14.95
      ? 'NINJA'
      : t < 19.0
      ? 'SELL'
      : 'CARD';

  const rate = Math.round(
    interpolate(t, [9.2, 14.2], [150, 450], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),
  );

  return (
    <AbsoluteFill style={{backgroundColor: '#0f172a', overflow: 'hidden'}}>
      {/* Subtle 8-bit chiptune SFX accents */}
      <Sequence from={Math.round(9.9 * fps)} durationInFrames={30}>
        <Audio src={staticFile('sfx_powerup.wav')} volume={0.28} />
      </Sequence>
      <Sequence from={Math.round(15.0 * fps)} durationInFrames={30}>
        <Audio src={staticFile('sfx_coin.wav')} volume={0.32} />
      </Sequence>
      <Sequence from={Math.round(21.0 * fps)} durationInFrames={40}>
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
        <PixelCloud x={cloud1X} y={68} scale={0.95} />
        <PixelCloud x={cloud2X} y={175} scale={0.8} />

        {/* Episode HUD */}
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

        {/* SCENE 1 (0 - 4.55s): Junior & Regular crossed out */}
        {scene === 'RULES' && (
          <div style={{position: 'absolute', top: 112, left: 48, right: 48, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 22}}>
            <div
              style={{
                ...PIXEL_CARD,
                padding: '26px 24px',
                backgroundColor: t >= 1.65 ? '#fee2e2' : '#fffdf5',
                textAlign: 'center',
              }}
            >
              <div style={{fontSize: 32, fontWeight: 900, color: '#0f172a'}}>JUNIOR</div>
              <div
                style={{
                  marginTop: 14,
                  display: 'inline-block',
                  backgroundColor: t >= 1.65 ? '#ef4444' : '#e2e8f0',
                  color: t >= 1.65 ? '#ffffff' : '#64748b',
                  border: '3px solid #1e293b',
                  padding: '6px 18px',
                  fontSize: 26,
                  fontWeight: 900,
                }}
              >
                {t >= 1.65 ? '✕ ZAKAZ' : 'LVL 1'}
              </div>
            </div>

            <div
              style={{
                ...PIXEL_CARD,
                padding: '26px 24px',
                backgroundColor: t >= 3.4 ? '#fee2e2' : '#fffdf5',
                opacity: t >= 2.35 ? 1 : 0.45,
                textAlign: 'center',
              }}
            >
              <div style={{fontSize: 32, fontWeight: 900, color: '#0f172a'}}>REGULAR</div>
              <div
                style={{
                  marginTop: 14,
                  display: 'inline-block',
                  backgroundColor: t >= 3.4 ? '#ef4444' : '#e2e8f0',
                  color: t >= 3.4 ? '#ffffff' : '#64748b',
                  border: '3px solid #1e293b',
                  padding: '6px 18px',
                  fontSize: 26,
                  fontWeight: 900,
                }}
              >
                {t >= 3.4 ? '✕ TEŻ NIE' : 'LVL 2'}
              </div>
            </div>
          </div>
        )}

        {/* SCENE 2 (4.55 - 9.15s): Regular = Przynieś kawę! */}
        {scene === 'COFFEE' && (
          <div style={{position: 'absolute', top: 112, left: 56, right: 56}}>
            <div style={{...PIXEL_CARD, padding: '28px 34px', display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>
              <div>
                <div style={{fontSize: 22, fontWeight: 900, color: '#ea580c'}}>QUEST DLA REGULARA:</div>
                <div style={{fontSize: 44, fontWeight: 900, color: '#0f172a', marginTop: 6}}>
                  „PRZYNIEŚ KAWĘ!”
                </div>
              </div>
              <div
                style={{
                  fontSize: 78,
                  transform: `translateY(${Math.sin(t * 7) * 6}px)`,
                }}
              >
                ☕
              </div>
            </div>
          </div>
        )}

        {/* SCENE 3 (9.15 - 14.95s): Extra Ninja / Uber / Hiper / Mega + Climbing Rate */}
        {scene === 'NINJA' && (
          <div style={{position: 'absolute', top: 102, left: 48, right: 48}}>
            <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14}}>
              <div style={{...PIXEL_CARD, padding: '8px 18px', fontSize: 24, fontWeight: 900, color: '#0f172a'}}>
                POWER-UP OFERTY:
              </div>
              <div
                style={{
                  backgroundColor: '#fde047',
                  border: '4px solid #1e293b',
                  boxShadow: '4px 4px 0 #1e293b',
                  padding: '8px 20px',
                  fontFamily: MONO_FONT,
                  fontSize: 28,
                  fontWeight: 900,
                  color: '#0f172a',
                }}
              >
                💰 {rate} PLN/h
              </div>
            </div>
            <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 14}}>
              {[
                {t: '⚡ EXTRA NINJA', bg: '#fef08a', at: 10.0},
                {t: '★ UBER EXPERT', bg: '#fed7aa', at: 11.1},
                {t: '🔥 HIPER LEAD', bg: '#fbcfe8', at: 11.7},
                {t: '💎 MEGA 10x', bg: '#bbf7d0', at: 12.4},
              ].map((b, i) => {
                const on = t >= b.at;
                return (
                  <div
                    key={i}
                    style={{
                      ...PIXEL_CARD,
                      backgroundColor: on ? b.bg : '#e2e8f0',
                      padding: '16px 20px',
                      fontSize: 26,
                      fontWeight: 900,
                      color: '#0f172a',
                      opacity: on ? 1 : 0.4,
                      transform: on ? 'scale(1)' : 'scale(0.96)',
                    }}
                  >
                    {b.t}
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* SCENE 4 (14.95 - 19.0s): Kajetan Punchline — "ZA TYLE CIĘ SPRZEDAMY!" */}
        {scene === 'SELL' && (
          <div style={{position: 'absolute', top: 110, left: 56, right: 56, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14}}>
            <div
              style={{
                backgroundColor: '#ea580c',
                border: '4px solid #1e293b',
                boxShadow: '5px 5px 0 #1e293b',
                padding: '6px 22px',
                fontFamily: MONO_FONT,
                fontSize: 22,
                fontWeight: 900,
                color: '#ffffff',
              }}
            >
              ⚡ PLAYER 2 (KAJETAN) · CRITICAL HIT!
            </div>
            <div
              style={{
                ...PIXEL_CARD,
                padding: '26px 34px',
                textAlign: 'center',
                width: '100%',
                transform: `scale(${spring({frame: Math.max(0, Math.round((t - 14.95) * fps)), fps, config: {damping: 12, stiffness: 185}})})`,
              }}
            >
              <div style={{fontSize: 52, fontWeight: 900, color: '#0f172a'}}>
                „ZA TYLE CIĘ SPRZEDAMY!”
              </div>
              <div style={{fontSize: 24, fontWeight: 800, color: '#16a34a', marginTop: 8}}>
                +999 GOLD · BODY LEASING MODE
              </div>
            </div>
          </div>
        )}

        {/* SCENE 5 (19.0 - 21.0s): Pixel Business Card before Curtain drops */}
        {scene === 'CARD' && (
          <div style={{position: 'absolute', top: 116, left: 72, right: 72}}>
            <div style={{...PIXEL_CARD, padding: '26px 32px', display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
              <div>
                <div style={{fontSize: 20, fontWeight: 900, color: '#ea580c'}}>WIZYTÓWKA U KLIENTA:</div>
                <div style={{fontSize: 36, fontWeight: 900, color: '#0f172a', marginTop: 6}}>
                  UBER PRINCIPAL NINJA
                </div>
              </div>
              <div style={{fontSize: 56}}>🪪</div>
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
          src={staticFile('clip2_tight.mp4')}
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
      {t < 21.0 && (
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

      {/* SLIDING GAME-STYLE "STAGE CLEAR" END CURTAIN (drops down at 21.0s!) */}
      <StageClearCurtain
        t={t}
        startSec={21.0}
        fps={fps}
        frame={frame}
        subtitle="Pełna 45-min rozmowa czeka na kanale"
      />
    </AbsoluteFill>
  );
};
