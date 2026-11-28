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

type DiffLine = {
  at: number;
  kind: 'ctx' | 'add' | 'del' | 'warn';
  ln: string;
  code: string;
};

const DIFF_LINES: DiffLine[] = [
  {at: 0.4, kind: 'ctx', ln: '01', code: 'export const projectConfig = {'},
  {at: 1.5, kind: 'add', ln: '02', code: '  architect: "certified",'},
  {at: 8.8, kind: 'add', ln: '03', code: '  companyType: "PRODUCT",'},
  {at: 12.2, kind: 'add', ln: '04', code: '  lifespanYears: 5+, // kod na lata'},
  {at: 15.8, kind: 'ctx', ln: '05', code: '};'},
  {at: 16.4, kind: 'ctx', ln: '06', code: ''},
  {at: 16.8, kind: 'ctx', ln: '07', code: '// --- switch to Software House ---'},
  {at: 17.5, kind: 'del', ln: '08', code: '- companyType: "PRODUCT",'},
  {at: 18.2, kind: 'add', ln: '09', code: '+ companyType: "CONSULTING",'},
  {at: 22.8, kind: 'add', ln: '10', code: '+ contractMonths: 12,'},
  {at: 25.0, kind: 'del', ln: '11', code: '- careAfterHandoff: true,'},
  {at: 25.8, kind: 'add', ln: '12', code: '+ careAfterHandoff: false,'},
  {at: 38.8, kind: 'warn', ln: '13', code: '+ maintainability: "HARD",'},
  {at: 41.2, kind: 'warn', ln: '14', code: '+ billingModel: "MAX_T&M_$$$",'},
  {at: 52.5, kind: 'ctx', ln: '15', code: '// disclaimer: previous_years_only'},
];

export const VariantHFireshipIDE: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const t = frame / fps;

  const isPiotrekShot = t >= 47.55 && t <= 50.15;
  const activeChunk = CHUNKS.find((c) => t >= c.start - 0.08 && t <= c.end + 0.16);

  // PR Review comment popup when Piotrek asks "Kogo cytujesz?!"
  const prCommentSpring = spring({
    frame: Math.max(0, frame - Math.round(47.6 * fps)),
    fps,
    config: {damping: 15, stiffness: 200},
  });
  const replySpring = spring({
    frame: Math.max(0, frame - Math.round(52.2 * fps)),
    fps,
    config: {damping: 15, stiffness: 180},
  });

  const ctaOpacity = (() => {
    if (t >= 18.5 && t <= 25.0) {
      return interpolate(t, [18.5, 18.9, 24.5, 25.0], [0, 1, 1, 0], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      });
    }
    if (t >= 54.0 && t <= 60.6) {
      return interpolate(t, [54.0, 54.5, 60.2, 60.6], [0, 1, 1, 0], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      });
    }
    return 0;
  })();

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#0d1117', // GitHub Dark / VS Code
        fontFamily: "'Libre Franklin', system-ui, sans-serif",
        overflow: 'hidden',
      }}
    >
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&display=swap');
        @font-face {
          font-family: 'Libre Franklin';
          src: url('${staticFile('LibreFranklin.ttf')}') format('truetype');
          font-weight: 100 900;
        }
      `}</style>

      {/* IDE WINDOW HEADER (VS Code / GitHub PR Diff) */}
      <div
        style={{
          position: 'absolute',
          top: 52,
          left: 38,
          right: 38,
          height: 68,
          backgroundColor: '#161b22',
          border: '1.5px solid #30363d',
          borderTopLeftRadius: 14,
          borderTopRightRadius: 14,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '0 22px',
          zIndex: 20,
        }}
      >
        <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
          <div style={{display: 'flex', gap: 8}}>
            <div style={{width: 14, height: 14, borderRadius: '50%', backgroundColor: '#ff5f56'}} />
            <div style={{width: 14, height: 14, borderRadius: '50%', backgroundColor: '#ffbd2e'}} />
            <div style={{width: 14, height: 14, borderRadius: '50%', backgroundColor: '#27c93f'}} />
          </div>
          <span
            style={{
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: 22,
              fontWeight: 700,
              color: '#e6edf3',
              marginLeft: 8,
            }}
          >
            architecture.diff
          </span>
        </div>
        <span
          style={{
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 18,
            fontWeight: 700,
            color: t >= 38.8 ? '#f85149' : '#3fb950',
            backgroundColor: t >= 38.8 ? 'rgba(248,81,73,0.15)' : 'rgba(63,185,80,0.15)',
            padding: '6px 14px',
            borderRadius: 6,
          }}
        >
          {t >= 38.8 ? 'PR #048 · CHANGES REQUESTED' : 'PR #048 · DIFF'}
        </span>
      </div>

      {/* MAIN LIVE CODE DIFF CANVAS */}
      <div
        style={{
          position: 'absolute',
          top: 120,
          left: 38,
          right: 38,
          height: 1120,
          backgroundColor: '#0d1117',
          border: '1.5px solid #30363d',
          borderTop: 'none',
          borderBottomLeftRadius: 14,
          borderBottomRightRadius: 14,
          padding: '26px 0',
          boxSizing: 'border-box',
          overflow: 'hidden',
        }}
      >
        {DIFF_LINES.map((line, i) => {
          if (t < line.at) return null;
          const age = t - line.at;
          const charsToShow = Math.min(line.code.length, Math.floor(age * 48) + 2);
          const visibleCode = line.code.slice(0, charsToShow);
          const isTyping = charsToShow < line.code.length;

          const rowBg =
            line.kind === 'add'
              ? 'rgba(46, 160, 67, 0.16)'
              : line.kind === 'del'
                ? 'rgba(248, 81, 73, 0.18)'
                : line.kind === 'warn'
                  ? 'rgba(248, 81, 73, 0.28)'
                  : 'transparent';

          const textColor =
            line.kind === 'add'
              ? '#7ee787'
              : line.kind === 'del'
                ? '#ffa198'
                : line.kind === 'warn'
                  ? '#ff7b72'
                  : '#8b949e';

          return (
            <div
              key={i}
              style={{
                display: 'flex',
                alignItems: 'center',
                backgroundColor: rowBg,
                borderLeft:
                  line.kind === 'warn'
                    ? '5px solid #f85149'
                    : line.kind === 'add'
                      ? '5px solid #2ea043'
                      : line.kind === 'del'
                        ? '5px solid #f85149'
                        : '5px solid transparent',
                padding: '9px 22px',
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: 27,
                fontWeight: line.kind === 'warn' ? 700 : 500,
                lineHeight: 1.38,
                color: textColor,
              }}
            >
              <span style={{width: 52, color: '#484f58', userSelect: 'none', flexShrink: 0}}>
                {line.ln}
              </span>
              <span style={{whiteSpace: 'pre'}}>
                {visibleCode}
                {isTyping ? '▋' : ''}
              </span>
            </div>
          );
        })}

        {/* INLINE GITHUB PR REVIEW THREAD ("@piotrek: Kogo cytujesz?!") */}
        {t >= 47.6 && (
          <div
            style={{
              margin: '24px 28px 0 28px',
              transform: `scale(${interpolate(prCommentSpring, [0, 1], [0.92, 1])})`,
              opacity: prCommentSpring,
              backgroundColor: '#161b22',
              border: '2px solid #f0883e',
              borderRadius: 12,
              padding: '20px 24px',
            }}
          >
            <div style={{display: 'flex', alignItems: 'center', gap: 12, marginBottom: 8}}>
              <span
                style={{
                  fontFamily: "'JetBrains Mono', monospace",
                  fontSize: 22,
                  fontWeight: 700,
                  color: '#f0883e',
                }}
              >
                @piotrek
              </span>
              <span style={{fontSize: 18, color: '#8b949e'}}>commented on line 14</span>
            </div>
            <div style={{fontSize: 34, fontWeight: 800, color: '#ffffff'}}>
              „Kogo cytujesz?!” 👀
            </div>

            {t >= 52.2 && (
              <div
                style={{
                  marginTop: 16,
                  paddingTop: 14,
                  borderTop: '1px solid #30363d',
                  opacity: replySpring,
                }}
              >
                <span
                  style={{
                    fontFamily: "'JetBrains Mono', monospace",
                    fontSize: 20,
                    fontWeight: 700,
                    color: '#58a6ff',
                  }}
                >
                  @kajetan:{' '}
                </span>
                <span style={{fontSize: 28, fontWeight: 600, color: '#e6edf3'}}>
                  Nikogo z aktualnej firmy — poprzednie lata! 😅
                </span>
              </div>
            )}
          </div>
        )}
      </div>

      {/* FLOATING SPEAKER PiP CAM (Bottom-Right Corner — Fireship / Dev Streamer style!) */}
      <div
        style={{
          position: 'absolute',
          top: 940,
          right: 52,
          width: 390,
          height: 460,
          borderRadius: 24,
          overflow: 'hidden',
          border: isPiotrekShot ? '4px solid #f0883e' : '4px solid #58a6ff',
          boxShadow: '0 22px 55px rgba(0,0,0,0.75)',
          backgroundColor: '#000',
          zIndex: 25,
        }}
      >
        <div
          style={{
            position: 'absolute',
            top: 0,
            left: isPiotrekShot ? -80 : -620,
            width: 1120,
            height: 460,
          }}
        >
          <OffthreadVideo
            src={staticFile('clip.mp4')}
            style={{
              width: 1120,
              height: 630,
              marginTop: -60,
              objectFit: 'cover',
            }}
          />
        </div>
        <div
          style={{
            position: 'absolute',
            bottom: 12,
            left: 12,
            backgroundColor: 'rgba(13,17,23,0.88)',
            border: '1px solid #30363d',
            borderRadius: 8,
            padding: '5px 12px',
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 16,
            fontWeight: 700,
            color: isPiotrekShot ? '#f0883e' : '#58a6ff',
          }}
        >
          {isPiotrekShot ? '@piotrek' : '@kajetan'}
        </div>
      </div>

      {/* PUNCHY DEV CAPTIONS (Left-aligned next to/below IDE, super crisp!) */}
      {activeChunk && (
        <div
          style={{
            position: 'absolute',
            top: 1435,
            left: 44,
            right: 44,
            display: 'flex',
            justifyContent: 'center',
            zIndex: 35,
          }}
        >
          <div
            style={{
              backgroundColor: '#161b22',
              border: '2px solid #30363d',
              borderRadius: 14,
              padding: '14px 28px',
              display: 'flex',
              flexWrap: 'wrap',
              justifyContent: 'center',
              gap: '8px 20px',
              maxWidth: 960,
            }}
          >
            {activeChunk.words.map((w, idx) => {
              const isSpoken = t >= w.start - 0.04 && t <= w.end + 0.08;
              return (
                <span
                  key={`${w.start}-${idx}`}
                  style={{
                    fontSize: 48,
                    fontWeight: 800,
                    lineHeight: 1.14,
                    color: isSpoken ? '#58a6ff' : '#e6edf3',
                  }}
                >
                  {w.text}
                </span>
              );
            })}
          </div>
        </div>
      )}

      {/* VS CODE STATUS BAR CTA (Safe Zone above Shorts UI) */}
      {ctaOpacity > 0.01 && (
        <div
          style={{
            position: 'absolute',
            bottom: 185,
            left: 44,
            width: 820,
            opacity: ctaOpacity,
            backgroundColor: '#1f6feb',
            borderRadius: 12,
            padding: '18px 26px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            zIndex: 40,
          }}
        >
          <div style={{display: 'flex', flexDirection: 'column', gap: 2}}>
            <span
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: 18,
                fontWeight: 700,
                color: 'rgba(255,255,255,0.86)',
              }}
            >
              ▶ BETTER DEV CLUB · EP #48
            </span>
            <span style={{fontSize: 32, fontWeight: 900, color: '#ffffff'}}>
              Cały odcinek — kliknij poniżej ↓
            </span>
          </div>
        </div>
      )}

      {/* Top GitHub blue progress bar */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: `${(frame / durationInFrames) * 100}%`,
          height: 5,
          backgroundColor: '#58a6ff',
          zIndex: 50,
        }}
      />
    </AbsoluteFill>
  );
};
