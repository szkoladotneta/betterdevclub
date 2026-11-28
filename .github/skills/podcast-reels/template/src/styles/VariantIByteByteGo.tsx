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

export const VariantIByteByteGo: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const t = frame / fps;

  const isPiotrek = t >= 47.55 && t <= 50.15;
  const activeChunk = CHUNKS.find((c) => t >= c.start - 0.08 && t <= c.end + 0.16);

  const pop = (startSec: number) =>
    spring({
      frame: Math.max(0, frame - Math.round(startSec * fps)),
      fps,
      config: {damping: 15, stiffness: 170},
    });

  const draw = (startSec: number, dur = 0.7) =>
    interpolate(t, [startSec, startSec + dur], [0, 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });

  // Animated packet dot cycling along paths (ByteByteGo signature!)
  const packet1 = (t * 0.65) % 1;
  const packet2 = ((t + 0.5) * 0.75) % 1;
  const billDot = (t * 1.1) % 1;

  // Reveal milestones
  const topTitle = pop(0.1);
  const archBox = pop(0.5);
  const prodBranch = draw(7.5, 0.7);
  const prodBox = pop(8.4);
  const prodResult = pop(11.8);

  const consBranch = draw(15.5, 0.7);
  const consBox = pop(16.4);
  const handoffArrow = draw(22.6, 0.65);
  const handoffBox = pop(23.5);

  const trapArrow = draw(38.0, 0.7);
  const trapBox = pop(39.0);
  const clientArrow = draw(40.8, 0.65);
  const billingBox = pop(41.5);

  const quoteBubble = pop(47.7);

  const ctaOpacity = (() => {
    if (t >= 53.5 && t <= 60.6) {
      return interpolate(t, [53.5, 54.0, 60.2, 60.6], [0, 1, 1, 0], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      });
    }
    return 0;
  })();

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#ffffff', // Pure ByteByteGo Whiteboard!
        fontFamily: "'Libre Franklin', system-ui, sans-serif",
        overflow: 'hidden',
      }}
    >
      <style>{`
        @font-face {
          font-family: 'Libre Franklin';
          src: url('${staticFile('LibreFranklin.ttf')}') format('truetype');
          font-weight: 100 900;
        }
      `}</style>

      {/* HIDDEN AUDIO SOURCE + TINY SPEAKER AVATAR CIRCLE IN TOP-RIGHT (ByteByteGo = 100% whiteboard focus!) */}
      <div
        style={{
          position: 'absolute',
          top: 58,
          right: 48,
          width: 126,
          height: 126,
          borderRadius: '50%',
          overflow: 'hidden',
          border: isPiotrek ? '5px solid #f97316' : '5px solid #2563eb',
          boxShadow: '0 8px 24px rgba(15,23,42,0.16)',
          backgroundColor: '#0f172a',
          zIndex: 30,
        }}
      >
        <div
          style={{
            position: 'absolute',
            top: 0,
            left: isPiotrek ? -46 : -260,
            width: 440,
            height: 126,
          }}
        >
          <OffthreadVideo
            src={staticFile('clip.mp4')}
            style={{
              width: 440,
              height: 248,
              marginTop: -38,
              objectFit: 'cover',
            }}
          />
        </div>
      </div>

      {/* TOP WHITEBOARD HEADER */}
      <div
        style={{
          position: 'absolute',
          top: 64,
          left: 52,
          right: 200,
          opacity: topTitle,
          zIndex: 20,
        }}
      >
        <div
          style={{
            display: 'inline-block',
            backgroundColor: '#eff6ff',
            color: '#2563eb',
            border: '2px solid #93c5fd',
            borderRadius: 8,
            padding: '5px 14px',
            fontSize: 20,
            fontWeight: 800,
            letterSpacing: '0.08em',
            marginBottom: 10,
          }}
        >
          SYSTEM DESIGN · BETTER DEV CLUB #48
        </div>
        <div
          style={{
            fontSize: 54,
            fontWeight: 900,
            color: '#0f172a',
            lineHeight: 1.08,
            letterSpacing: '-0.02em',
          }}
        >
          Produkt vs Software House
        </div>
      </div>

      {/* ================================================================== */}
      {/* FULL-SCREEN BYTEBYTEGO COLORFUL ANIMATED WHITEBOARD SVG            */}
      {/* ================================================================== */}
      <svg
        viewBox="0 0 1080 1280"
        width="1080"
        height="1280"
        style={{position: 'absolute', top: 225, left: 0}}
      >
        <defs>
          <marker id="bbg-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto">
            <path d="M 1 1 L 8.5 5 L 1 9 Z" fill="#2563eb" />
          </marker>
          <marker id="bbg-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto">
            <path d="M 1 1 L 8.5 5 L 1 9 Z" fill="#16a34a" />
          </marker>
          <marker id="bbg-orange" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto">
            <path d="M 1 1 L 8.5 5 L 1 9 Z" fill="#ea580c" />
          </marker>
          <marker id="bbg-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto">
            <path d="M 1 1 L 8.5 5 L 1 9 Z" fill="#dc2626" />
          </marker>
        </defs>

        {/* Subtle whiteboard dot matrix */}
        <pattern id="bbg-dots" width="32" height="32" patternUnits="userSpaceOnUse">
          <circle cx="2" cy="2" r="1.4" fill="#cbd5e1" />
        </pattern>
        <rect x="0" y="0" width="1080" height="1280" fill="url(#bbg-dots)" opacity="0.55" />

        {/* TOP ROOT NODE: ARCHITEKT IT (Blue ByteByteGo block) */}
        <g opacity={archBox} transform={`translate(540, 100) scale(${interpolate(archBox, [0, 1], [0.85, 1])}) translate(-540, -100)`}>
          <rect x="290" y="34" width="500" height="132" rx="20" fill="#dbeafe" stroke="#2563eb" strokeWidth="4" />
          <rect x="316" y="60" width="80" height="80" rx="16" fill="#2563eb" />
          {/* Architect compass/layers icon */}
          <g transform="translate(332, 76)" stroke="#ffffff" strokeWidth="2.4" fill="none" strokeLinecap="round" strokeLinejoin="round">
            <polygon points="24 4 4 14 24 24 44 14 24 4" />
            <polyline points="4 34 24 44 44 34" />
            <polyline points="4 24 24 34 44 24" />
          </g>
          <text x="418" y="96" fontSize="34" fontWeight="900" fill="#1e3a8a">Architekt IT</text>
          <text x="418" y="132" fontSize="22" fontWeight="600" fill="#3b82f6">Certyfikaty · Wzorce · Standardy</text>
        </g>

        {/* LEFT BRANCH ARROW -> FIRMA PRODUKTOWA (Green) */}
        {prodBranch > 0.01 && (
          <g>
            <path
              d="M 420 166 L 420 225 Q 420 240 405 240 L 285 240 Q 270 240 270 255 L 270 306"
              fill="none"
              stroke="#16a34a"
              strokeWidth="5"
              strokeDasharray="340"
              strokeDashoffset={340 * (1 - prodBranch)}
              markerEnd={prodBranch > 0.85 ? 'url(#bbg-green)' : undefined}
            />
            {/* Animated flowing green packet */}
            {prodBranch >= 1 && (
              <circle
                cx={packet1 < 0.3 ? 420 : packet1 < 0.7 ? interpolate(packet1, [0.3, 0.7], [420, 270]) : 270}
                cy={packet1 < 0.3 ? interpolate(packet1, [0, 0.3], [166, 240]) : packet1 < 0.7 ? 240 : interpolate(packet1, [0.7, 1], [240, 300])}
                r="10"
                fill="#16a34a"
              />
            )}
          </g>
        )}

        {/* LEFT COLUMN: FIRMA PRODUKTOWA (Green blocks) */}
        <g opacity={prodBox} transform={`translate(270, 390) scale(${interpolate(prodBox, [0, 1], [0.88, 1])}) translate(-270, -390)`}>
          <rect x="52" y="316" width="436" height="156" rx="20" fill="#dcfce7" stroke="#16a34a" strokeWidth="4" />
          <text x="84" y="366" fontSize="22" fontWeight="800" fill="#15803d">MODEL 1</text>
          <text x="84" y="408" fontSize="34" fontWeight="900" fill="#14532d">Firma Produktowa</text>
          <text x="84" y="446" fontSize="22" fontWeight="600" fill="#166534">Własny system · długi horyzont</text>
        </g>

        {t >= 11.4 && (
          <g>
            <line x1="270" y1="472" x2="270" y2="548" stroke="#16a34a" strokeWidth="5" markerEnd="url(#bbg-green)" />
            <g opacity={prodResult} transform={`translate(270, 635) scale(${interpolate(prodResult, [0, 1], [0.88, 1])}) translate(-270, -635)`}>
              <rect x="52" y="558" width="436" height="154" rx="20" fill="#f0fdf4" stroke="#22c55e" strokeWidth="4" />
              <text x="84" y="612" fontSize="34" fontWeight="900" fill="#15803d">✓ Kod na 5+ lat</text>
              <text x="84" y="652" fontSize="23" fontWeight="600" fill="#166534">Niski koszt zmian</text>
              <text x="84" y="684" fontSize="23" fontWeight="600" fill="#166534">Architekt = oszczędność</text>
            </g>
          </g>
        )}

        {/* RIGHT BRANCH ARROW -> SOFTWARE HOUSE (Orange) */}
        {consBranch > 0.01 && (
          <g>
            <path
              d="M 660 166 L 660 225 Q 660 240 675 240 L 795 240 Q 810 240 810 255 L 810 306"
              fill="none"
              stroke="#ea580c"
              strokeWidth="5"
              strokeDasharray="340"
              strokeDashoffset={340 * (1 - consBranch)}
              markerEnd={consBranch > 0.85 ? 'url(#bbg-orange)' : undefined}
            />
            {consBranch >= 1 && (
              <circle
                cx={packet2 < 0.3 ? 660 : packet2 < 0.7 ? interpolate(packet2, [0.3, 0.7], [660, 810]) : 810}
                cy={packet2 < 0.3 ? interpolate(packet2, [0, 0.3], [166, 240]) : packet2 < 0.7 ? 240 : interpolate(packet2, [0.7, 1], [240, 300])}
                r="10"
                fill="#ea580c"
              />
            )}
          </g>
        )}

        {/* RIGHT COLUMN: SOFTWARE HOUSE (Orange blocks) */}
        <g opacity={consBox} transform={`translate(810, 390) scale(${interpolate(consBox, [0, 1], [0.88, 1])}) translate(-810, -390)`}>
          <rect x="592" y="316" width="436" height="156" rx="20" fill="#ffedd5" stroke="#ea580c" strokeWidth="4" />
          <text x="624" y="366" fontSize="22" fontWeight="800" fill="#c2410c">MODEL 2</text>
          <text x="624" y="408" fontSize="34" fontWeight="900" fill="#7c2d12">Software House</text>
          <text x="624" y="446" fontSize="22" fontWeight="600" fill="#9a3412">Kontrakt ~12 mies. → Handoff</text>
        </g>

        {handoffArrow > 0.01 && (
          <g>
            <line
              x1="810"
              y1="472"
              x2="810"
              y2="548"
              stroke="#ea580c"
              strokeWidth="5"
              strokeDasharray="80"
              strokeDashoffset={80 * (1 - handoffArrow)}
              markerEnd={handoffArrow > 0.85 ? 'url(#bbg-orange)' : undefined}
            />
            <g opacity={handoffBox} transform={`translate(810, 635) scale(${interpolate(handoffBox, [0, 1], [0.88, 1])}) translate(-810, -635)`}>
              <rect x="592" y="558" width="436" height="154" rx="20" fill="#fff7ed" stroke="#f97316" strokeWidth="4" strokeDasharray="10,6" />
              <text x="624" y="612" fontSize="32" fontWeight="900" fill="#c2410c">Po 1 roku: koniec</text>
              <text x="624" y="652" fontSize="23" fontWeight="600" fill="#9a3412">„Kompletnie nas nie</text>
              <text x="624" y="684" fontSize="23" fontWeight="600" fill="#9a3412">interesuje co dalej”</text>
            </g>
          </g>
        )}

        {/* BOTTOM RED LOOP: THE MAINTENANCE TRAP (ByteByteGo red alert block!) */}
        {trapArrow > 0.01 && (
          <g>
            <path
              d="M 810 712 L 810 764 Q 810 780 794 780 L 320 780 Q 304 780 304 796 L 304 836"
              fill="none"
              stroke="#dc2626"
              strokeWidth="5"
              strokeDasharray="650"
              strokeDashoffset={650 * (1 - trapArrow)}
              markerEnd={trapArrow > 0.85 ? 'url(#bbg-red)' : undefined}
            />
          </g>
        )}

        <g opacity={trapBox} transform={`translate(304, 920) scale(${interpolate(trapBox, [0, 1], [0.88, 1])}) translate(-304, -920)`}>
          <rect x="52" y="846" width="504" height="156" rx="20" fill="#fee2e2" stroke="#dc2626" strokeWidth="4.5" />
          <text x="84" y="896" fontSize="22" fontWeight="900" fill="#b91c1c">⚠️ PUŁAPKA UTRZYMANIA</text>
          <text x="84" y="938" fontSize="32" fontWeight="900" fill="#7f1d1d">Ciężkie w utrzymaniu</text>
          <text x="84" y="976" fontSize="22" fontWeight="600" fill="#991b1b">Spaghetti · Vendor Lock-in</text>
        </g>

        {/* Arrow from Trap -> $$$ Billing Box */}
        {clientArrow > 0.01 && (
          <g>
            <line
              x1="556"
              y1="924"
              x2="652"
              y2="924"
              stroke="#dc2626"
              strokeWidth="5"
              strokeDasharray="110"
              strokeDashoffset={110 * (1 - clientArrow)}
              markerEnd={clientArrow > 0.85 ? 'url(#bbg-red)' : undefined}
            />
            {clientArrow >= 1 && (
              <circle
                cx={interpolate(billDot, [0, 1], [560, 648])}
                cy="924"
                r="10"
                fill="#dc2626"
              />
            )}
          </g>
        )}

        <g opacity={billingBox} transform={`translate(845, 924) scale(${interpolate(billingBox, [0, 1], [0.88, 1])}) translate(-845, -924)`}>
          <rect x="662" y="846" width="366" height="156" rx="20" fill="#dc2626" stroke="#991b1b" strokeWidth="4" />
          <text x="845" y="912" textAnchor="middle" fontSize="42" fontWeight="900" fill="#ffffff">$$$ T&amp;M</text>
          <text x="845" y="954" textAnchor="middle" fontSize="24" fontWeight="700" fill="#fecaca">Charge’owanie</text>
          <text x="845" y="984" textAnchor="middle" fontSize="24" fontWeight="700" fill="#fecaca">za utrzymanie</text>
        </g>

        {/* SPEECH CALLOUT ON "Kogo cytujesz?!" */}
        {t >= 47.6 && (
          <g opacity={quoteBubble} transform={`translate(540, 1105) scale(${interpolate(quoteBubble, [0, 1], [0.85, 1])}) translate(-540, -1105)`}>
            <rect x="110" y="1044" width="860" height="114" rx="20" fill="#fef9c3" stroke="#ca8a04" strokeWidth="4" />
            <text x="540" y="1094" textAnchor="middle" fontSize="34" fontWeight="900" fill="#713f12">
              {t < 50.5 ? '👀 Piotrek: „Kogo cytujesz?!”' : '😅 Kajetan: „Nikogo z aktualnej firmy! Poprzednie lata.”'}
            </text>
            <text x="540" y="1134" textAnchor="middle" fontSize="22" fontWeight="700" fill="#a16207">
              BETTER DEV CLUB · REAL TALK
            </text>
          </g>
        )}
      </svg>

      {/* CLEAN BYTEBYTEGO BOTTOM CAPTIONS */}
      {activeChunk && (
        <div
          style={{
            position: 'absolute',
            bottom: ctaOpacity > 0.1 ? 310 : 215,
            left: 52,
            right: 52,
            display: 'flex',
            justifyContent: 'center',
            zIndex: 35,
          }}
        >
          <div
            style={{
              backgroundColor: '#0f172a',
              borderRadius: 16,
              padding: '14px 28px',
              display: 'flex',
              flexWrap: 'wrap',
              justifyContent: 'center',
              gap: '8px 18px',
              maxWidth: 940,
              boxShadow: '0 10px 28px rgba(15,23,42,0.22)',
            }}
          >
            {activeChunk.words.map((w, idx) => {
              const isSpoken = t >= w.start - 0.04 && t <= w.end + 0.08;
              return (
                <span
                  key={`${w.start}-${idx}`}
                  style={{
                    fontSize: 46,
                    fontWeight: 800,
                    lineHeight: 1.14,
                    color: isSpoken ? '#38bdf8' : '#ffffff',
                  }}
                >
                  {w.text}
                </span>
              );
            })}
          </div>
        </div>
      )}

      {/* WHITEBOARD CTA BANNER (last 7s) */}
      {ctaOpacity > 0.01 && (
        <div
          style={{
            position: 'absolute',
            bottom: 185,
            left: 52,
            width: 820,
            opacity: ctaOpacity,
            backgroundColor: '#2563eb',
            borderRadius: 16,
            padding: '18px 26px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            boxShadow: '0 12px 30px rgba(37,99,235,0.35)',
            zIndex: 40,
          }}
        >
          <div>
            <div style={{fontSize: 18, fontWeight: 800, letterSpacing: '0.1em', color: '#bfdbfe'}}>
              CAŁY ODCINEK #48 · BETTER DEV CLUB
            </div>
            <div style={{fontSize: 32, fontWeight: 900, color: '#ffffff'}}>
              Kliknij powiązane wideo poniżej ↓
            </div>
          </div>
        </div>
      )}

      {/* Top blue ByteByteGo progress bar */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: `${(frame / durationInFrames) * 100}%`,
          height: 6,
          backgroundColor: '#2563eb',
          zIndex: 50,
        }}
      />
    </AbsoluteFill>
  );
};
