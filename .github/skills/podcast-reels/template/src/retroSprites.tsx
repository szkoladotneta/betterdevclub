import React from 'react';
import {interpolate, spring} from 'remotion';

export type CaptionWord = {
  text: string;
  start: number;
  end: number;
  speaker: 'KAJETAN' | 'PIOTREK';
};

export type CaptionChunk = {
  words: CaptionWord[];
  start: number;
  end: number;
  speaker: 'KAJETAN' | 'PIOTREK';
};

export const MONO_FONT = '"JetBrains Mono", "Cascadia Code", Consolas, "Courier New", monospace';

export const PIXEL_CARD: React.CSSProperties = {
  backgroundColor: '#fffdf5',
  border: '4px solid #1e293b',
  boxShadow: '6px 6px 0 #1e293b',
  fontFamily: MONO_FONT,
};

export function buildChunks(words: CaptionWord[], maxWords = 4, maxChars = 26): CaptionChunk[] {
  const chunks: CaptionChunk[] = [];
  let current: CaptionWord[] = [];
  for (let i = 0; i < words.length; i++) {
    const w = words[i];
    const prev = current[current.length - 1];
    const speakerChanged = prev && prev.speaker !== w.speaker;
    const longPause = prev && w.start - prev.end > 0.45;
    const endsSentence = prev && /[.?!,]$/.test(prev.text) && current.length >= 2;
    const tooLong =
      current.length >= maxWords ||
      current.map((x) => x.text).join(' ').length + w.text.length > maxChars;

    if (current.length > 0 && (speakerChanged || longPause || endsSentence || tooLong)) {
      chunks.push({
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
    chunks.push({
      words: current,
      start: current[0].start,
      end: current[current.length - 1].end,
      speaker: current[0].speaker,
    });
  }
  return chunks;
}

export const PixelCloud: React.FC<{x: number; y: number; scale?: number}> = ({
  x,
  y,
  scale = 1,
}) => (
  <svg
    width={130 * scale}
    height={54 * scale}
    viewBox="0 0 140 60"
    style={{position: 'absolute', left: x, top: y, imageRendering: 'pixelated'}}
  >
    <rect x="40" y="0" width="50" height="15" fill="#ffffff" />
    <rect x="20" y="15" width="95" height="15" fill="#ffffff" />
    <rect x="5" y="30" width="130" height="15" fill="#ffffff" />
    <rect x="20" y="45" width="100" height="12" fill="#dbeafe" />
  </svg>
);

// 1) GitHub Octocat (8-bit)
export const PixelOctocat: React.FC<{x: number; bottom: number; frame: number; flip?: boolean}> = ({
  x,
  bottom,
  frame,
  flip = false,
}) => {
  const step = Math.floor(frame / 6) % 2;
  const bob = step === 0 ? 0 : -3;
  return (
    <svg
      width="88"
      height="78"
      viewBox="0 0 116 104"
      style={{
        position: 'absolute',
        left: x,
        bottom: bottom + bob,
        transform: flip ? 'scaleX(-1)' : undefined,
        imageRendering: 'pixelated',
      }}
    >
      <rect x="20" y="4" width="16" height="14" fill="#18181b" />
      <rect x="80" y="4" width="16" height="14" fill="#18181b" />
      <rect x="24" y="10" width="8" height="8" fill="#a855f7" />
      <rect x="84" y="10" width="8" height="8" fill="#a855f7" />
      <rect x="16" y="16" width="84" height="52" fill="#18181b" />
      <rect x="24" y="10" width="68" height="8" fill="#18181b" />
      <rect x="28" y="32" width="60" height="28" fill="#fde6d2" />
      <rect x="38" y="38" width="10" height="12" fill="#18181b" />
      <rect x="68" y="38" width="10" height="12" fill="#18181b" />
      <rect x="40" y="40" width="4" height="4" fill="#ffffff" />
      <rect x="70" y="40" width="4" height="4" fill="#ffffff" />
      <rect x="55" y="48" width="6" height="4" fill="#e11d48" />
      <rect x="14" y="68" width="12" height={step === 0 ? 24 : 16} fill="#18181b" />
      <rect x="34" y="68" width="12" height={step === 0 ? 18 : 28} fill="#18181b" />
      <rect x="52" y="68" width="12" height={step === 0 ? 28 : 18} fill="#18181b" />
      <rect x="70" y="68" width="12" height={step === 0 ? 18 : 28} fill="#18181b" />
      <rect x="90" y="68" width="12" height={step === 0 ? 24 : 16} fill="#18181b" />
      <rect x="14" y={step === 0 ? 88 : 80} width="12" height="5" fill="#a855f7" />
      <rect x="52" y={step === 0 ? 92 : 82} width="12" height="5" fill="#a855f7" />
      <rect x="90" y={step === 0 ? 88 : 80} width="12" height="5" fill="#a855f7" />
    </svg>
  );
};

// 2) OpenAI / Codex Bot (8-bit)
export const PixelCodexBot: React.FC<{x: number; bottom: number; frame: number; flip?: boolean}> = ({
  x,
  bottom,
  frame,
  flip = false,
}) => {
  const step = Math.floor((frame + 3) / 6) % 2;
  const bob = step === 0 ? 0 : -3;
  return (
    <svg
      width="82"
      height="76"
      viewBox="0 0 108 100"
      style={{
        position: 'absolute',
        left: x,
        bottom: bottom + bob,
        transform: flip ? 'scaleX(-1)' : undefined,
        imageRendering: 'pixelated',
      }}
    >
      <rect x="50" y="0" width="8" height="12" fill="#10a37f" />
      <rect x="46" y="0" width="16" height="6" fill="#34d399" />
      <rect x="18" y="12" width="72" height="58" fill="#f8fafc" />
      <rect x="14" y="16" width="80" height="50" fill="#f8fafc" />
      <rect x="18" y="12" width="72" height="4" fill="#0f172a" />
      <rect x="18" y="66" width="72" height="4" fill="#0f172a" />
      <rect x="26" y="24" width="56" height="22" fill="#0f172a" />
      <rect x="34" y="30" width="12" height="10" fill="#10a37f" />
      <rect x="62" y="30" width="12" height="10" fill="#10a37f" />
      <rect x="36" y="32" width="4" height="4" fill="#a7f3d0" />
      <rect x="64" y="32" width="4" height="4" fill="#a7f3d0" />
      <rect x="36" y="52" width="36" height="10" fill="#10a37f" />
      <rect x="42" y="55" width="8" height="4" fill="#ffffff" />
      <rect x="54" y="55" width="12" height="4" fill="#ffffff" />
      <rect x="4" y="36" width="10" height="18" fill="#10a37f" />
      <rect x="94" y="36" width="10" height="18" fill="#10a37f" />
      <rect x="28" y="70" width="14" height={step === 0 ? 24 : 16} fill="#0f172a" />
      <rect x="66" y="70" width="14" height={step === 0 ? 16 : 24} fill="#0f172a" />
      <rect x="26" y={step === 0 ? 90 : 82} width="18" height="6" fill="#10a37f" />
      <rect x="64" y={step === 0 ? 82 : 90} width="18" height="6" fill="#10a37f" />
    </svg>
  );
};

// 3) Claude Bot (8-bit)
export const PixelClaudeBot: React.FC<{x: number; bottom: number; frame: number; flip?: boolean}> = ({
  x,
  bottom,
  frame,
  flip = false,
}) => {
  const step = Math.floor((frame + 5) / 6) % 2;
  const bob = step === 0 ? 0 : -3;
  return (
    <svg
      width="80"
      height="68"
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

// Retro 8-bit Arcade Karaoke Box (highlights the currently spoken word with pixel block + bounce!)
export const RetroKaraoke: React.FC<{
  chunk: CaptionChunk | undefined;
  t: number;
  bottom?: number;
}> = ({chunk, t, bottom = 135}) => {
  if (!chunk) return null;
  const isPiotrek = chunk.speaker === 'PIOTREK';

  return (
    <div
      style={{
        position: 'absolute',
        left: 48,
        right: 48,
        bottom,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: 10,
      }}
    >
      {/* Tiny 8-bit speaker tag */}
      <div
        style={{
          backgroundColor: isPiotrek ? '#22c55e' : '#f97316',
          border: '3px solid #0f172a',
          boxShadow: '4px 4px 0 #0f172a',
          padding: '4px 16px',
          fontFamily: MONO_FONT,
          fontSize: 20,
          fontWeight: 900,
          color: '#0f172a',
          letterSpacing: '0.08em',
        }}
      >
        {isPiotrek ? 'P1 · PIOTREK' : 'P2 · KAJETAN'}
      </div>

      {/* Arcade Dialogue Box with word-by-word karaoke highlight */}
      <div
        style={{
          backgroundColor: 'rgba(15, 23, 42, 0.90)',
          border: '4px solid #fffdf5',
          boxShadow: '8px 8px 0 #0f172a',
          padding: '20px 26px',
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'center',
          alignItems: 'center',
          columnGap: 14,
          rowGap: 10,
          maxWidth: 960,
        }}
      >
        {chunk.words.map((w, idx) => {
          const isCurrent = t >= w.start - 0.04 && t <= w.end + 0.08;
          const isPast = t > w.end + 0.08;

          return (
            <span
              key={idx}
              style={{
                display: 'inline-block',
                fontFamily: MONO_FONT,
                fontSize: isCurrent ? 50 : 44,
                fontWeight: 900,
                lineHeight: 1.15,
                padding: isCurrent ? '4px 14px' : '4px 4px',
                backgroundColor: isCurrent ? '#fde047' : 'transparent',
                color: isCurrent ? '#0f172a' : isPast ? '#ffffff' : 'rgba(255,255,255,0.58)',
                border: isCurrent ? '3px solid #0f172a' : '3px solid transparent',
                boxShadow: isCurrent ? '4px 4px 0 #ea580c' : 'none',
                transform: isCurrent ? 'translateY(-4px)' : 'none',
              }}
            >
              {w.text}
            </span>
          );
        })}
      </div>
    </div>
  );
};

// Game-style "STAGE CLEAR" Curtain sliding DOWN from top at the end!
export const StageClearCurtain: React.FC<{
  t: number;
  startSec: number;
  fps: number;
  frame: number;
  subtitle: string;
}> = ({t, startSec, fps, frame, subtitle}) => {
  if (t < startSec) return null;
  const drop = spring({
    frame: Math.max(0, Math.round((t - startSec) * fps)),
    fps,
    config: {damping: 14, stiffness: 120, mass: 0.9},
  });
  const y = interpolate(drop, [0, 1], [-820, 0]);
  const blink = Math.floor(frame / 8) % 2 === 0;

  return (
    <div
      style={{
        position: 'absolute',
        top: 0,
        left: 0,
        right: 0,
        height: 700,
        transform: `translateY(${y}px)`,
        backgroundColor: '#1e1b4b',
        backgroundImage:
          'repeating-linear-gradient(0deg, rgba(255,255,255,0.04) 0px, rgba(255,255,255,0.04) 4px, transparent 4px, transparent 12px)',
        borderBottom: '8px solid #fde047',
        boxShadow: '0 24px 60px rgba(0,0,0,0.85)',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '48px 56px',
        gap: 24,
        zIndex: 50,
      }}
    >
      {/* Pixel Stars */}
      <div style={{fontSize: 44, letterSpacing: 16, color: '#fde047'}}>★ ★ ★</div>

      <div
        style={{
          backgroundColor: '#22c55e',
          border: '4px solid #0f172a',
          boxShadow: '6px 6px 0 #0f172a',
          padding: '8px 26px',
          fontFamily: MONO_FONT,
          fontSize: 30,
          fontWeight: 900,
          color: '#0f172a',
          letterSpacing: '0.08em',
        }}
      >
        GAME OVER? NIE!
      </div>

      <div
        style={{
          fontFamily: MONO_FONT,
          fontSize: 54,
          fontWeight: 900,
          color: '#ffffff',
          textAlign: 'center',
          textShadow: '6px 6px 0 #0f172a',
          lineHeight: 1.1,
        }}
      >
        BETTER DEV CLUB #48
      </div>

      <div
        style={{
          fontFamily: MONO_FONT,
          fontSize: 28,
          fontWeight: 700,
          color: '#e2e8f0',
          textAlign: 'center',
        }}
      >
        {subtitle}
      </div>

      {/* Blinking Arcade CTA Button */}
      <div
        style={{
          marginTop: 8,
          backgroundColor: blink ? '#fde047' : '#f97316',
          border: '4px solid #0f172a',
          boxShadow: '6px 6px 0 #0f172a',
          padding: '18px 38px',
          fontFamily: MONO_FONT,
          fontSize: 32,
          fontWeight: 900,
          color: '#0f172a',
          letterSpacing: '0.05em',
        }}
      >
        ▶ BETTER DEV CLUB #48 ↓
      </div>
    </div>
  );
};
