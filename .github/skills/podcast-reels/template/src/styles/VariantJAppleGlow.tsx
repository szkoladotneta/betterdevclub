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

const POWER_WORDS = new Set([
  'ciężkie',
  'utrzymaniu',
  'software',
  'house',
  'house’u',
  "house'u",
  'kogo',
  'cytujesz',
  'produkt',
  'produktowe',
  'biznes',
  'klient',
  'klienta',
  'godziny',
  'kod',
  'system',
  'architektura',
  'pieniądze',
  'płaci',
  'koszt',
  'proste',
  'skomplikowane',
  'marzenie',
  'faktura',
  'utrzymanie',
]);

const cleanWord = (w: string) => w.toLowerCase().replace(/[^a-ząćęłńóśźż0-9'-]/gi, '');

const APPLE_GRADIENT = 'linear-gradient(95deg, #5cc8ff 0%, #8c6eff 34%, #e856a8 68%, #ff8c42 100%)';

const getActiveSpeaker = (t: number): 'KAJETAN' | 'PIOTREK' => {
  for (let i = words.length - 1; i >= 0; i--) {
    if (words[i].start <= t + 0.08) {
      return words[i].speaker;
    }
  }
  return 'KAJETAN';
};

// Glowing rainbow text with authentic soft neon bloom (Screenshot 1)
const GradientGlowText: React.FC<{
  lines: string[];
  fontSize?: number;
  appearProgress: number;
}> = ({lines, fontSize = 96, appearProgress}) => {
  return (
    <div
      style={{
        position: 'relative',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        textAlign: 'center',
        gap: 6,
        transform: `scale(${interpolate(appearProgress, [0, 1], [0.92, 1])})`,
        opacity: interpolate(appearProgress, [0, 1], [0, 1]),
      }}
    >
      {/* Soft bloom layer behind */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 6,
          filter: 'blur(26px)',
          opacity: 0.72,
          pointerEvents: 'none',
        }}
      >
        {lines.map((line, i) => (
          <div
            key={i}
            style={{
              fontFamily: 'Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
              fontSize,
              fontWeight: 700,
              lineHeight: 1.08,
              letterSpacing: '-0.03em',
              background: APPLE_GRADIENT,
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
            }}
          >
            {line}
          </div>
        ))}
      </div>

      {/* Crisp foreground gradient text */}
      {lines.map((line, i) => (
        <div
          key={i}
          style={{
            position: 'relative',
            fontFamily: 'Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
            fontSize,
            fontWeight: 700,
            lineHeight: 1.08,
            letterSpacing: '-0.03em',
            background: APPLE_GRADIENT,
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
          }}
        >
          {line}
        </div>
      ))}
    </div>
  );
};

// Apple Intelligence animated glowing edge aura around the 9:16 screen (Screenshot 2)
const AppleEdgeGlow: React.FC<{frame: number; intensity: number}> = ({frame, intensity}) => {
  if (intensity <= 0.01) return null;
  const angle = (frame * 2.4) % 360;
  return (
    <AbsoluteFill style={{pointerEvents: 'none', opacity: intensity}}>
      {/* Top glow */}
      <div
        style={{
          position: 'absolute',
          top: -36,
          left: -20,
          right: -20,
          height: 110,
          background: `linear-gradient(${90 + Math.sin(frame / 18) * 20}deg, #5cc8ff, #8c6eff, #e856a8, #ff8c42)`,
          filter: 'blur(42px)',
          opacity: 0.85,
        }}
      />
      {/* Bottom glow */}
      <div
        style={{
          position: 'absolute',
          bottom: -36,
          left: -20,
          right: -20,
          height: 120,
          background: `linear-gradient(${270 + Math.cos(frame / 20) * 20}deg, #5cc8ff, #8c6eff, #e856a8, #ff8c42)`,
          filter: 'blur(44px)',
          opacity: 0.85,
        }}
      />
      {/* Left glow */}
      <div
        style={{
          position: 'absolute',
          top: -20,
          bottom: -20,
          left: -34,
          width: 96,
          background: `linear-gradient(${180 + Math.sin(frame / 15) * 15}deg, #e856a8, #8c6eff, #5cc8ff)`,
          filter: 'blur(38px)',
          opacity: 0.8,
        }}
      />
      {/* Right glow */}
      <div
        style={{
          position: 'absolute',
          top: -20,
          bottom: -20,
          right: -34,
          width: 96,
          background: `linear-gradient(${180 + Math.cos(frame / 15) * 15}deg, #ff8c42, #e856a8, #5cc8ff)`,
          filter: 'blur(38px)',
          opacity: 0.8,
        }}
      />
      {/* Crisp inner hairline rainbow border */}
      <div
        style={{
          position: 'absolute',
          inset: 14,
          borderRadius: 36,
          padding: 4,
          background: `conic-gradient(from ${angle}deg, #5cc8ff, #8c6eff, #e856a8, #ff8c42, #5cc8ff)`,
          WebkitMask: 'linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0)',
          WebkitMaskComposite: 'xor',
          maskComposite: 'exclude',
          filter: 'blur(4px)',
          opacity: 0.75,
        }}
      />
    </AbsoluteFill>
  );
};

// 3D Dark UI Pipeline with glowing prompt bar + scanning laser + frosted feature tiles (Screenshot 3)
const Pipeline3DScene: React.FC<{t: number; frame: number; fps: number}> = ({t, frame, fps}) => {
  const localT = t - 11.5;
  const enter = spring({frame: Math.max(0, Math.round(localT * fps)), fps, config: {damping: 16, stiffness: 120}});
  const promptFull = 'Zbuduj system dla klienta.';
  const typedLen = Math.min(promptFull.length, Math.floor(Math.max(0, localT - 0.15) * 26));
  const typedText = promptFull.slice(0, typedLen);

  // Laser scanline sweeping down the 3D strip
  const scanY = interpolate(localT, [0.8, 6.2], [580, 1520], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const stripScroll = interpolate(localT, [0, 7], [0, -240], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const cards = [
    {label: 'Analiza', side: 'left' as const, top: 690, triggerY: 720, icon: 'wave'},
    {label: 'Over-engineering', side: 'right' as const, top: 820, triggerY: 850, icon: 'code'},
    {label: 'Custom warstwy', side: 'left' as const, top: 990, triggerY: 1020, icon: 'layers'},
    {label: 'Utrzymanie', side: 'right' as const, top: 1150, triggerY: 1180, icon: 'spark'},
    {label: 'Faktura $$$', side: 'left' as const, top: 1340, triggerY: 1360, icon: 'clock'},
  ];

  const renderIcon = (icon: string, active: boolean) => {
    const stroke = active ? 'url(#appleIconGrad)' : 'rgba(255,255,255,0.28)';
    if (icon === 'wave') {
      return (
        <svg width="46" height="46" viewBox="0 0 46 46" fill="none">
          <defs>
            <linearGradient id="appleIconGrad" x1="0" y1="0" x2="46" y2="46" gradientUnits="userSpaceOnUse">
              <stop offset="0%" stopColor="#5cc8ff" />
              <stop offset="50%" stopColor="#e856a8" />
              <stop offset="100%" stopColor="#ff8c42" />
            </linearGradient>
          </defs>
          <path d="M6 23v0M13 15v16M20 9v28M27 14v18M34 18v10M40 23v0" stroke={stroke} strokeWidth="4" strokeLinecap="round" />
        </svg>
      );
    }
    if (icon === 'code') {
      return (
        <svg width="46" height="46" viewBox="0 0 46 46" fill="none">
          <path d="M16 14L7 23l9 9M30 14l9 9-9 9M26 10l-6 26" stroke={stroke} strokeWidth="3.6" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      );
    }
    if (icon === 'layers') {
      return (
        <svg width="46" height="46" viewBox="0 0 46 46" fill="none">
          <path d="M23 8L7 17l16 9 16-9-16-9zM7 24l16 9 16-9M7 31l16 9 16-9" stroke={stroke} strokeWidth="3.2" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      );
    }
    if (icon === 'spark') {
      return (
        <svg width="46" height="46" viewBox="0 0 46 46" fill="none">
          <path d="M23 6l4 13 13 4-13 4-4 13-4-13-13-4 13-4 4-13z" stroke={stroke} strokeWidth="3.2" strokeLinejoin="round" />
        </svg>
      );
    }
    return (
      <svg width="46" height="46" viewBox="0 0 46 46" fill="none">
        <circle cx="23" cy="23" r="15" stroke={stroke} strokeWidth="3.4" />
        <path d="M23 14v9l6 4" stroke={stroke} strokeWidth="3.4" strokeLinecap="round" />
      </svg>
    );
  };

  const stages = [
    {ver: 'v1.0', name: 'MVP dla klienta', badge: '2 tyg.'},
    {ver: 'v1.4', name: 'Własny framework', badge: '140 h'},
    {ver: 'v2.0', name: 'Mikroserwisy × 8', badge: '380 h'},
    {ver: 'v2.7', name: 'Tylko my to znamy', badge: '620 h'},
    {ver: 'v3.1', name: 'Ciężkie w utrzymaniu', badge: 'SLA 24/7'},
    {ver: 'v4.0', name: 'Stały abonament', badge: '∞ h'},
  ];

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#050508',
        overflow: 'hidden',
        opacity: enter,
      }}
    >
      {/* Ambient center radial purple aura */}
      <div
        style={{
          position: 'absolute',
          left: '50%',
          top: '48%',
          width: 900,
          height: 1100,
          transform: 'translate(-50%, -50%)',
          background:
            'radial-gradient(ellipse at center, rgba(112,78,220,0.22) 0%, rgba(232,86,168,0.08) 38%, rgba(5,5,8,0) 72%)',
        }}
      />

      {/* 3D Perspective vertical filmstrip / pipeline */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          perspective: 1100,
          display: 'flex',
          justifyContent: 'center',
        }}
      >
        <div
          style={{
            width: 390,
            height: 2200,
            marginTop: 120,
            transform: `rotateX(22deg) translateY(${stripScroll}px)`,
            transformOrigin: 'center top',
            background: 'linear-gradient(180deg, rgba(18,16,28,0.15) 0%, rgba(28,22,44,0.68) 45%, rgba(16,14,26,0.92) 100%)',
            borderLeft: '1px solid rgba(255,255,255,0.08)',
            borderRight: '1px solid rgba(255,255,255,0.08)',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: 28,
            paddingTop: 320,
          }}
        >
          {stages.map((st, idx) => (
            <div
              key={idx}
              style={{
                width: 310,
                height: 175,
                borderRadius: 18,
                background: 'linear-gradient(145deg, rgba(34,30,52,0.92), rgba(14,14,22,0.96))',
                border: '1px solid rgba(255,255,255,0.14)',
                boxShadow: '0 16px 40px rgba(0,0,0,0.55)',
                padding: '22px 24px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                fontFamily: 'Inter, -apple-system, sans-serif',
              }}
            >
              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
                <span
                  style={{
                    fontSize: 22,
                    fontWeight: 700,
                    background: APPLE_GRADIENT,
                    WebkitBackgroundClip: 'text',
                    WebkitTextFillColor: 'transparent',
                  }}
                >
                  {st.ver}
                </span>
                <span
                  style={{
                    fontSize: 18,
                    fontWeight: 600,
                    color: 'rgba(255,255,255,0.65)',
                    background: 'rgba(255,255,255,0.08)',
                    padding: '4px 12px',
                    borderRadius: 999,
                  }}
                >
                  {st.badge}
                </span>
              </div>
              <div style={{fontSize: 28, fontWeight: 700, color: '#ffffff', lineHeight: 1.2}}>
                {st.name}
              </div>
              <div
                style={{
                  height: 6,
                  borderRadius: 999,
                  background: 'rgba(255,255,255,0.12)',
                  overflow: 'hidden',
                }}
              >
                <div
                  style={{
                    width: `${35 + idx * 13}%`,
                    height: '100%',
                    background: APPLE_GRADIENT,
                    borderRadius: 999,
                  }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Horizontal glowing laser scan beam */}
      <div
        style={{
          position: 'absolute',
          left: 80,
          right: 80,
          top: scanY,
          height: 4,
          background:
            'linear-gradient(90deg, rgba(92,200,255,0) 0%, rgba(255,255,255,0.95) 50%, rgba(255,140,66,0) 100%)',
          boxShadow: '0 0 28px 8px rgba(140,110,255,0.55)',
          opacity: 0.9,
        }}
      />

      {/* Glowing Prompt Pill at top (exact match to Screenshot 3) */}
      <div
        style={{
          position: 'absolute',
          top: 390,
          left: 90,
          right: 90,
          height: 118,
          borderRadius: 999,
          padding: 3,
          background: APPLE_GRADIENT,
          boxShadow: '0 0 54px rgba(140,110,255,0.42), 0 0 90px rgba(232,86,168,0.22)',
          transform: `scale(${interpolate(enter, [0, 1], [0.92, 1])})`,
        }}
      >
        <div
          style={{
            width: '100%',
            height: '100%',
            borderRadius: 999,
            background: 'rgba(10, 10, 16, 0.94)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '0 22px 0 28px',
          }}
        >
          <div style={{display: 'flex', alignItems: 'center', gap: 22}}>
            {/* Siri-style rainbow orb */}
            <div
              style={{
                width: 58,
                height: 58,
                borderRadius: '50%',
                background: `conic-gradient(from ${(frame * 4) % 360}deg, #5cc8ff, #8c6eff, #e856a8, #ff8c42, #5cc8ff)`,
                boxShadow: '0 0 22px rgba(232,86,168,0.65)',
                flexShrink: 0,
              }}
            />
            <span
              style={{
                fontFamily: 'Inter, -apple-system, sans-serif',
                fontSize: 40,
                fontWeight: 600,
                color: '#ffffff',
                letterSpacing: '-0.02em',
              }}
            >
              {typedText}
              {typedLen < promptFull.length && (
                <span style={{opacity: frame % 12 < 6 ? 1 : 0, color: '#5cc8ff'}}>|</span>
              )}
            </span>
          </div>
          {/* White circular submit arrow */}
          <div
            style={{
              width: 68,
              height: 68,
              borderRadius: '50%',
              backgroundColor: '#ffffff',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              flexShrink: 0,
            }}
          >
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none">
              <path d="M12 19V5M12 5l-6 6M12 5l6 6" stroke="#09090f" strokeWidth="2.8" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </div>
        </div>
      </div>

      {/* Floating Frosted-Glass Feature Tiles lighting up as laser passes */}
      {cards.map((c, idx) => {
        const isActive = scanY >= c.triggerY;
        const glowAmt = isActive ? 1 : 0.25;
        return (
          <div
            key={idx}
            style={{
              position: 'absolute',
              top: c.top,
              left: c.side === 'left' ? 76 : undefined,
              right: c.side === 'right' ? 76 : undefined,
              width: 260,
              padding: '24px 20px',
              borderRadius: 26,
              background: isActive ? 'rgba(26, 24, 38, 0.86)' : 'rgba(16, 16, 24, 0.6)',
              border: isActive ? '1.5px solid rgba(232, 86, 168, 0.45)' : '1px solid rgba(255,255,255,0.08)',
              boxShadow: isActive
                ? '0 0 42px rgba(140, 110, 255, 0.32), 0 18px 36px rgba(0,0,0,0.6)'
                : '0 10px 24px rgba(0,0,0,0.4)',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: 12,
              opacity: glowAmt,
              transform: `scale(${isActive ? 1.03 : 0.96})`,
            }}
          >
            {renderIcon(c.icon, isActive)}
            <div
              style={{
                fontFamily: 'Inter, -apple-system, sans-serif',
                fontSize: 27,
                fontWeight: 600,
                color: isActive ? '#ffffff' : 'rgba(255,255,255,0.35)',
                textAlign: 'center',
              }}
            >
              {c.label}
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

export const VariantJAppleGlow: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  const activeSpeaker = getActiveSpeaker(t);
  const isPiotrek = activeSpeaker === 'PIOTREK';

  // Scene timeline:
  // 0.0 - 2.3s: Full-screen obsidian rainbow kinetic typography hook (Screenshot 1)
  // 2.3 - 11.5s: Speaker + Apple Intelligence glowing edge border (Screenshot 2)
  // 11.5 - 18.5s: Full-screen 3D dark UI pipeline with prompt pill & laser scan (Screenshot 3)
  // 18.5 - 34.5s: Speaker (Kajetan <-> Piotrek cuts) + two-tone gradient hero captions (Screenshot 4)
  // 34.5 - 37.8s: Full-screen obsidian rainbow typography punchline
  // 37.8 - 60.8s: Speaker + two-tone captions + subtle glowing edge returning at 50s + Apple-glow CTA pill at 53s

  const isIntroCard = t < 2.3;
  const isPipelineScene = t >= 11.5 && t < 18.5;
  const isMidCard = t >= 34.5 && t < 37.8;
  const showFullVideo = !isIntroCard && !isPipelineScene && !isMidCard;

  // Edge glow intensity: ON during 2.3-11.5s (intro talking head), pulses on Piotrek's "Kogo cytujesz?!" (25.5-29.5s), and ON for finale (50.0-60.8s)
  let edgeGlow = 0;
  if (t >= 2.3 && t < 11.5) {
    edgeGlow = interpolate(t, [2.3, 2.7, 11.0, 11.5], [0, 1, 1, 0], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
  } else if (t >= 25.0 && t < 30.0) {
    edgeGlow = interpolate(t, [25.0, 25.4, 29.4, 30.0], [0, 0.9, 0.9, 0], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
  } else if (t >= 50.0) {
    edgeGlow = interpolate(t, [50.0, 50.6], [0, 0.95], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
  }

  // Slow cinematic push-in on talking head
  const zoom = 1.02 + Math.sin(t * 0.25) * 0.03;

  // Active caption chunk
  const activeChunk = CHUNKS.find((c) => t >= c.start - 0.05 && t <= c.end + 0.12);

  // CTA pill in final 7.5s
  const showCta = t >= 53.0;
  const ctaSpring = spring({
    frame: Math.max(0, Math.round((t - 53.0) * fps)),
    fps,
    config: {damping: 14, stiffness: 120},
  });

  return (
    <AbsoluteFill style={{backgroundColor: '#050508', overflow: 'hidden'}}>
      {/* Always keep OffthreadVideo mounted for continuous audio */}
      <AbsoluteFill
        style={{
          opacity: showFullVideo ? 1 : 0,
          overflow: 'hidden',
        }}
      >
        <OffthreadVideo
          src={staticFile('clip.mp4')}
          style={{
            position: 'absolute',
            top: 0,
            left: isPiotrek ? 0 : -1920,
            width: 3840,
            height: 2160,
            objectFit: 'cover',
            transform: `scale(${zoom}) translate(${isPiotrek ? 420 : -420}px, -110px)`,
            transformOrigin: 'center center',
          }}
        />
        {/* Subtle dark cinematic bottom vignette so captions pop cleanly (Screenshots 2 & 4) */}
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            bottom: 0,
            height: 760,
            background:
              'linear-gradient(180deg, rgba(5,5,8,0) 0%, rgba(5,5,8,0.58) 52%, rgba(5,5,8,0.92) 100%)',
          }}
        />
        {/* Subtle top gradient for breathing room */}
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            top: 0,
            height: 260,
            background: 'linear-gradient(180deg, rgba(5,5,8,0.55) 0%, rgba(5,5,8,0) 100%)',
          }}
        />
      </AbsoluteFill>

      {/* Apple Intelligence Edge Glow Aura on talking-head beats (Screenshot 2) */}
      {showFullVideo && <AppleEdgeGlow frame={frame} intensity={edgeGlow} />}

      {/* SCENE 1: Intro Full-Screen Glowing Gradient Typography (Screenshot 1) */}
      {isIntroCard && (
        <AbsoluteFill
          style={{
            backgroundColor: '#050508',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '0 72px',
          }}
        >
          <div
            style={{
              position: 'absolute',
              inset: 0,
              background:
                'radial-gradient(circle at 50% 48%, rgba(140,110,255,0.16) 0%, rgba(5,5,8,0) 62%)',
            }}
          />
          <GradientGlowText
            lines={['Ciężkie w', 'utrzymaniu?', 'Czyli marzenie', "software house'u."]}
            fontSize={94}
            appearProgress={spring({frame, fps, config: {damping: 16, stiffness: 120}})}
          />
        </AbsoluteFill>
      )}

      {/* SCENE 3: Full-Screen 3D Dark UI Pipeline (Screenshot 3) */}
      {isPipelineScene && <Pipeline3DScene t={t} frame={frame} fps={fps} />}

      {/* SCENE 5: Mid-video Full-Screen Glowing Gradient Typography Punchline */}
      {isMidCard && (
        <AbsoluteFill
          style={{
            backgroundColor: '#050508',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '0 72px',
          }}
        >
          <div
            style={{
              position: 'absolute',
              inset: 0,
              background:
                'radial-gradient(circle at 50% 48%, rgba(232,86,168,0.18) 0%, rgba(5,5,8,0) 62%)',
            }}
          />
          <GradientGlowText
            lines={['Produkt =', 'prostota.', 'Software house =', 'godziny.']}
            fontSize={92}
            appearProgress={spring({
              frame: Math.max(0, Math.round((t - 34.5) * fps)),
              fps,
              config: {damping: 16, stiffness: 130},
            })}
          />
        </AbsoluteFill>
      )}

      {/* Two-tone Apple-Glow Captions on talking-head scenes (Screenshots 2 & 4) */}
      {showFullVideo && activeChunk && (
        <div
          style={{
            position: 'absolute',
            left: 64,
            right: 64,
            bottom: showCta ? 430 : 370,
            display: 'flex',
            flexWrap: 'wrap',
            justifyContent: 'center',
            alignItems: 'baseline',
            columnGap: 18,
            rowGap: 10,
            textAlign: 'center',
          }}
        >
          {activeChunk.words.map((w, idx) => {
            const isSpoken = t >= w.start - 0.04;
            const isCurrent = t >= w.start - 0.04 && t <= w.end + 0.08;
            const isPower = POWER_WORDS.has(cleanWord(w.text));

            const wordScale = isCurrent ? 1.07 : 1;
            const wordOpacity = isSpoken ? 1 : 0.35;

            if (isPower && isSpoken) {
              return (
                <span
                  key={idx}
                  style={{
                    position: 'relative',
                    display: 'inline-block',
                    fontFamily: 'Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
                    fontSize: 78,
                    fontWeight: 800,
                    letterSpacing: '-0.03em',
                    lineHeight: 1.12,
                    background: APPLE_GRADIENT,
                    WebkitBackgroundClip: 'text',
                    WebkitTextFillColor: 'transparent',
                    filter: 'drop-shadow(0 0 18px rgba(232,86,168,0.55))',
                    transform: `scale(${wordScale})`,
                  }}
                >
                  {w.text}
                </span>
              );
            }

            return (
              <span
                key={idx}
                style={{
                  display: 'inline-block',
                  fontFamily: 'Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
                  fontSize: 72,
                  fontWeight: 700,
                  letterSpacing: '-0.025em',
                  lineHeight: 1.12,
                  color: '#ffffff',
                  textShadow: '0 6px 24px rgba(0,0,0,0.85)',
                  opacity: wordOpacity,
                  transform: `scale(${wordScale})`,
                }}
              >
                {w.text}
              </span>
            );
          })}
        </div>
      )}

      {/* Subtle top-left speaker indicator pill */}
      {showFullVideo && (
        <div
          style={{
            position: 'absolute',
            top: 96,
            left: 56,
            display: 'flex',
            alignItems: 'center',
            gap: 12,
            padding: '10px 22px',
            borderRadius: 999,
            background: 'rgba(10, 10, 16, 0.62)',
            border: '1px solid rgba(255,255,255,0.14)',
            backdropFilter: 'blur(12px)',
          }}
        >
          <div
            style={{
              width: 12,
              height: 12,
              borderRadius: '50%',
              background: APPLE_GRADIENT,
              boxShadow: '0 0 12px rgba(232,86,168,0.8)',
            }}
          />
          <span
            style={{
              fontFamily: 'Inter, -apple-system, sans-serif',
              fontSize: 22,
              fontWeight: 600,
              color: 'rgba(255,255,255,0.92)',
              letterSpacing: '0.02em',
            }}
          >
            {isPiotrek ? 'Piotrek Stapp' : 'Kajetan Duszyński'} · Better Dev Club #48
          </span>
        </div>
      )}

      {/* Apple-Intelligence Glowing CTA Pill in final 7.5s */}
      {showCta && (
        <div
          style={{
            position: 'absolute',
            left: 72,
            right: 72,
            bottom: 220,
            borderRadius: 999,
            padding: 3,
            background: APPLE_GRADIENT,
            boxShadow: '0 0 48px rgba(140,110,255,0.45), 0 18px 40px rgba(0,0,0,0.65)',
            transform: `translateY(${interpolate(ctaSpring, [0, 1], [60, 0])}px)`,
            opacity: ctaSpring,
          }}
        >
          <div
            style={{
              borderRadius: 999,
              background: 'rgba(10, 10, 16, 0.94)',
              padding: '20px 28px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
            }}
          >
            <div style={{display: 'flex', alignItems: 'center', gap: 18}}>
              <div
                style={{
                  width: 44,
                  height: 44,
                  borderRadius: '50%',
                  background: `conic-gradient(from ${(frame * 5) % 360}deg, #5cc8ff, #8c6eff, #e856a8, #ff8c42, #5cc8ff)`,
                  boxShadow: '0 0 16px rgba(232,86,168,0.7)',
                }}
              />
              <div>
                <div
                  style={{
                    fontFamily: 'Inter, -apple-system, sans-serif',
                    fontSize: 26,
                    fontWeight: 700,
                    color: '#ffffff',
                  }}
                >
                  Pełny odcinek #48 — Better Dev Club
                </div>
                <div
                  style={{
                    fontFamily: 'Inter, -apple-system, sans-serif',
                    fontSize: 20,
                    color: 'rgba(255,255,255,0.68)',
                  }}
                >
                  Kliknij powiązane wideo poniżej ↓
                </div>
              </div>
            </div>
            <div
              style={{
                width: 52,
                height: 52,
                borderRadius: '50%',
                backgroundColor: '#ffffff',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                <path d="M5 12h14M13 6l6 6-6 6" stroke="#09090f" strokeWidth="2.8" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
            </div>
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
