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

// Group words into crisp 3-4 word phrases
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

// Diagram Design tokens (default light editorial skin from cathrynlavery/diagram-design)
const T = {
  paper: '#f5f5f5',
  paper2: '#ececec',
  ink: '#2d3142',
  inkStrong: '#111111',
  muted: '#4f5d75',
  soft: '#5a6580',
  rule: 'rgba(45,49,66,0.14)',
  ruleSolid: '#bfc0c0',
  accent: '#bf4520', // Burnt tangerine — STRICTLY 1-2 focal elements max
  accentTint: 'rgba(191,69,32,0.08)',
  link: '#2e5aa8',
};

const EditorialDiagram: React.FC<{t: number; frame: number; fps: number}> = ({t, frame, fps}) => {
  // Progressive reveal timings synced to Kajetan & Piotrek
  const reveal = (startSec: number) =>
    spring({
      frame: Math.max(0, frame - Math.round(startSec * fps)),
      fps,
      config: {damping: 20, stiffness: 150, mass: 0.7},
    });

  const drawProgress = (startSec: number, durSec = 0.65) =>
    interpolate(t, [startSec, startSec + durSec], [0, 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });

  // Beat 1: Product Company (0.5s -> 15s)
  const pGroup = reveal(0.4);
  const pNode1 = reveal(0.8);
  const pArrow1 = drawProgress(8.5, 0.7);
  const pNode2 = reveal(9.2);

  // Beat 2: Software House / Consulting (15.5s -> 34s)
  const cGroup = reveal(15.6);
  const cNode1 = reveal(16.2);
  const cArrow1 = drawProgress(23.2, 0.7);
  const cNode2 = reveal(24.0);

  // Beat 3: The Focal Incentive ("ciężkie w utrzymaniu -> charge'ować") (38.0s+)
  const focalArrow = drawProgress(38.2, 0.75);
  const focalNode = reveal(39.0);
  const calloutIn = reveal(44.8);

  // Beat 4: Disclaimer stamp ("Kogo cytujesz?!" -> "poprzednie lata") (48.0s+)
  const disclaimerIn = reveal(48.2);

  // SVG stroke draw helper
  const dash = (len: number, prog: number) => ({
    strokeDasharray: `${len}`,
    strokeDashoffset: `${len * (1 - prog)}`,
  });

  return (
    <svg
      role="img"
      aria-labelledby="bdc048-title bdc048-desc"
      viewBox="0 0 980 760"
      width="980"
      height="760"
      style={{display: 'block', overflow: 'visible'}}
    >
      <title id="bdc048-title">Produkt vs Software House — bodźce architektoniczne</title>
      <desc id="bdc048-desc">
        Porównanie horyzontu i motywacji w firmie produktowej oraz w konsultingu IT.
      </desc>

      <defs>
        {/* Dotted editorial paper grid */}
        <pattern id="dot-grid" width="24" height="24" patternUnits="userSpaceOnUse">
          <circle cx="2" cy="2" r="1.2" fill="rgba(45,49,66,0.16)" />
        </pattern>
        <marker id="arrow-muted" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto">
          <path d="M 1 1.5 L 8.5 5 L 1 8.5" fill="none" stroke={T.muted} strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
        </marker>
        <marker id="arrow-accent" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="9" markerHeight="9" orient="auto">
          <path d="M 1 1.5 L 8.5 5 L 1 8.5" fill="none" stroke={T.accent} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
        </marker>
      </defs>

      {/* Background dotted paper surface */}
      <rect x="0" y="0" width="980" height="760" fill={T.paper} rx="8" />
      <rect x="0" y="0" width="980" height="760" fill="url(#dot-grid)" rx="8" />
      <rect x="0.5" y="0.5" width="979" height="759" fill="none" stroke={T.rule} strokeWidth="1.5" rx="8" />

      {/* Editorial Header inside diagram */}
      <text
        x="40"
        y="46"
        fontFamily="'Geist Mono', ui-monospace, monospace"
        fontSize="16"
        fontWeight="500"
        letterSpacing="2.8"
        fill={T.soft}
      >
        FIG. 01 · SYSTEM INCENTIVES
      </text>
      <text
        x="40"
        y="94"
        fontFamily="'Instrument Serif', 'Noto Serif', Georgia, serif"
        fontSize="44"
        fontWeight="400"
        fill={T.ink}
      >
        Gdzie architektura ma znaczenie?
      </text>
      <line x1="40" y1="114" x2="940" y2="114" stroke={T.ruleSolid} strokeWidth="1.2" />

      {/* ======================================================== */}
      {/* COLUMN 1: FIRMA PRODUKTOWA (Left)                        */}
      {/* ======================================================== */}
      <g opacity={pGroup} transform={`translate(0, ${(1 - pGroup) * 14})`}>
        {/* Container box */}
        <rect
          x="40"
          y="144"
          width="420"
          height="360"
          rx="6"
          fill={T.paper2}
          stroke={T.ruleSolid}
          strokeWidth="1.5"
        />
        <text
          x="64"
          y="178"
          fontFamily="'Geist Mono', ui-monospace, monospace"
          fontSize="15"
          fontWeight="600"
          letterSpacing="2.4"
          fill={T.muted}
        >
          01 / FIRMA PRODUKTOWA
        </text>
      </g>

      {/* Connector: Product Node 1 -> Node 2 (drawn BEFORE boxes) */}
      {pArrow1 > 0.01 && (
        <g>
          <line
            x1="250"
            y1="308"
            x2="250"
            y2="372"
            stroke={T.muted}
            strokeWidth="2.2"
            markerEnd={pArrow1 > 0.85 ? 'url(#arrow-muted)' : undefined}
            {...dash(64, pArrow1)}
          />
          {pArrow1 > 0.4 && (
            <g opacity={interpolate(pArrow1, [0.4, 0.85], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}>
              <rect x="266" y="324" width="112" height="28" fill={T.paper2} />
              <text
                x="274"
                y="344"
                fontFamily="'Geist Mono', ui-monospace, monospace"
                fontSize="15"
                fontWeight="500"
                letterSpacing="1.2"
                fill={T.soft}
              >
                5+ LAT
              </text>
            </g>
          )}
        </g>
      )}

      {/* Product Node 1: Architekt */}
      <g opacity={pNode1} transform={`translate(0, ${(1 - pNode1) * 14})`}>
        <rect x="64" y="200" width="372" height="108" rx="6" fill={T.paper} />
        <rect x="64" y="200" width="372" height="108" rx="6" fill={T.paper} stroke={T.ink} strokeWidth="2" />
        {/* Rectangular type tag (rx=2, not pill) */}
        <rect x="84" y="218" width="76" height="24" rx="2" fill={T.paper2} stroke={T.ruleSolid} strokeWidth="1" />
        <text x="94" y="235" fontFamily="'Geist Mono', ui-monospace, monospace" fontSize="13" fontWeight="600" letterSpacing="1.5" fill={T.muted}>
          ROLA
        </text>
        <text x="84" y="271" fontFamily="'Geist', 'Libre Franklin', sans-serif" fontSize="27" fontWeight="700" fill={T.ink}>
          Architekt z krwi i kości
        </text>
        <text x="84" y="294" fontFamily="'Geist Mono', ui-monospace, monospace" fontSize="15" fill={T.soft}>
          standardy · granice · długofalowo
        </text>
      </g>

      {/* Product Node 2: Kod na lata */}
      <g opacity={pNode2} transform={`translate(0, ${(1 - pNode2) * 14})`}>
        <rect x="64" y="376" width="372" height="104" rx="6" fill={T.paper} />
        <rect x="64" y="376" width="372" height="104" rx="6" fill={T.paper} stroke={T.muted} strokeWidth="1.8" />
        <rect x="84" y="394" width="94" height="24" rx="2" fill={T.paper2} stroke={T.ruleSolid} strokeWidth="1" />
        <text x="94" y="411" fontFamily="'Geist Mono', ui-monospace, monospace" fontSize="13" fontWeight="600" letterSpacing="1.5" fill={T.muted}>
          CEL
        </text>
        <text x="84" y="446" fontFamily="'Geist', 'Libre Franklin', sans-serif" fontSize="26" fontWeight="700" fill={T.ink}>
          System ma przetrwać
        </text>
        <text x="84" y="468" fontFamily="'Geist Mono', ui-monospace, monospace" fontSize="15" fill={T.soft}>
          niski koszt utrzymania · skalowanie
        </text>
      </g>

      {/* ======================================================== */}
      {/* COLUMN 2: SOFTWARE HOUSE / KONSULTING (Right)            */}
      {/* ======================================================== */}
      <g opacity={cGroup} transform={`translate(0, ${(1 - cGroup) * 14})`}>
        <rect
          x="500"
          y="144"
          width="440"
          height="360"
          rx="6"
          fill={T.paper}
          stroke={T.ruleSolid}
          strokeWidth="1.5"
          strokeDasharray="6,4"
        />
        <text
          x="524"
          y="178"
          fontFamily="'Geist Mono', ui-monospace, monospace"
          fontSize="15"
          fontWeight="600"
          letterSpacing="2.4"
          fill={T.muted}
        >
          02 / KONSULTING · SOFTWARE HOUSE
        </text>
      </g>

      {/* Connector: Consulting Node 1 -> Node 2 (drawn BEFORE boxes) */}
      {cArrow1 > 0.01 && (
        <g>
          <line
            x1="720"
            y1="308"
            x2="720"
            y2="372"
            stroke={T.muted}
            strokeWidth="2.2"
            strokeDasharray="6,4"
            markerEnd={cArrow1 > 0.85 ? 'url(#arrow-muted)' : undefined}
          />
          {cArrow1 > 0.4 && (
            <g opacity={interpolate(cArrow1, [0.4, 0.85], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}>
              <rect x="736" y="324" width="136" height="28" fill={T.paper} />
              <text
                x="744"
                y="344"
                fontFamily="'Geist Mono', ui-monospace, monospace"
                fontSize="15"
                fontWeight="500"
                letterSpacing="1.2"
                fill={T.soft}
              >
                PO 12 MIES.
              </text>
            </g>
          )}
        </g>
      )}

      {/* Consulting Node 1: Projekt na rok */}
      <g opacity={cNode1} transform={`translate(0, ${(1 - cNode1) * 14})`}>
        <rect x="524" y="200" width="392" height="108" rx="6" fill={T.paper} />
        <rect x="524" y="200" width="392" height="108" rx="6" fill={T.paper} stroke={T.ink} strokeWidth="2" />
        <rect x="544" y="218" width="96" height="24" rx="2" fill={T.paper2} stroke={T.ruleSolid} strokeWidth="1" />
        <text x="554" y="235" fontFamily="'Geist Mono', ui-monospace, monospace" fontSize="13" fontWeight="600" letterSpacing="1.5" fill={T.muted}>
          DELIVERY
        </text>
        <text x="544" y="271" fontFamily="'Geist', 'Libre Franklin', sans-serif" fontSize="27" fontWeight="700" fill={T.ink}>
          Projekt na ~1 rok
        </text>
        <text x="544" y="294" fontFamily="'Geist Mono', ui-monospace, monospace" fontSize="15" fill={T.soft}>
          dowieźć MVP · oddać klientowi
        </text>
      </g>

      {/* Consulting Node 2: Brak interesu w utrzymaniu */}
      <g opacity={cNode2} transform={`translate(0, ${(1 - cNode2) * 14})`}>
        <rect x="524" y="376" width="392" height="104" rx="6" fill={T.paper} />
        <rect x="524" y="376" width="392" height="104" rx="6" fill={T.paper} stroke={T.muted} strokeWidth="1.8" strokeDasharray="6,4" />
        <rect x="544" y="394" width="110" height="24" rx="2" fill={T.paper2} stroke={T.ruleSolid} strokeWidth="1" />
        <text x="554" y="411" fontFamily="'Geist Mono', ui-monospace, monospace" fontSize="13" fontWeight="600" letterSpacing="1.5" fill={T.muted}>
          HANDOFF
        </text>
        <text x="544" y="446" fontFamily="'Geist', 'Libre Franklin', sans-serif" fontSize="26" fontWeight="700" fill={T.ink}>
          „Potem nas nie interesuje”
        </text>
        <text x="544" y="468" fontFamily="'Geist Mono', ui-monospace, monospace" fontSize="15" fill={T.soft}>
          zero konsekwencji po wdrożeniu
        </text>
      </g>

      {/* ======================================================== */}
      {/* FOCAL PATH & NODE (THE ONLY BURNT-TANGERINE ACCENT!)     */}
      {/* Orthogonal rounded elbow r=8 from Consulting -> Bottom   */}
      {/* ======================================================== */}
      {focalArrow > 0.01 && (
        <g>
          {/* Orthogonal elbow down from right column to center-bottom focal box */}
          <path
            d="M 720 480 L 720 532 Q 720 540 712 540 L 498 540 Q 490 540 490 548 L 490 572"
            fill="none"
            stroke={T.accent}
            strokeWidth="2.8"
            markerEnd={focalArrow > 0.85 ? 'url(#arrow-accent)' : undefined}
            {...dash(340, focalArrow)}
          />
          {focalArrow > 0.45 && (
            <g opacity={interpolate(focalArrow, [0.45, 0.85], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}>
              <rect x="526" y="510" width="176" height="24" fill={T.paper} />
              <text
                x="534"
                y="527"
                fontFamily="'Geist Mono', ui-monospace, monospace"
                fontSize="14"
                fontWeight="600"
                letterSpacing="1.6"
                fill={T.accent}
              >
                UKRYTY BODZIEC
              </text>
            </g>
          )}
        </g>
      )}

      {/* THE SINGLE FOCAL NODE (#bf4520 burnt-tangerine) */}
      <g opacity={focalNode} transform={`translate(0, ${(1 - focalNode) * 16})`}>
        <rect x="40" y="576" width="900" height="122" rx="6" fill={T.paper} />
        <rect
          x="40"
          y="576"
          width="900"
          height="122"
          rx="6"
          fill={T.accentTint}
          stroke={T.accent}
          strokeWidth="2.5"
        />
        <rect x="64" y="596" width="166" height="26" rx="2" fill={T.accent} />
        <text
          x="76"
          y="614"
          fontFamily="'Geist Mono', ui-monospace, monospace"
          fontSize="14"
          fontWeight="600"
          letterSpacing="1.8"
          fill="#ffffff"
        >
          EFEKT · T&amp;M
        </text>
        <text
          x="64"
          y="656"
          fontFamily="'Geist', 'Libre Franklin', sans-serif"
          fontSize="31"
          fontWeight="700"
          fill={T.ink}
        >
          Ciężkie w utrzymaniu = wyższa faktura dla klienta
        </text>
        <text
          x="64"
          y="682"
          fontFamily="'Geist Mono', ui-monospace, monospace"
          fontSize="16"
          fill={T.accent}
        >
          billing_model: time_and_materials · vendor_lock_in: high
        </text>
      </g>

      {/* Editorial Italic Callout (Instrument Serif italic, diagram-design annotation) */}
      {calloutIn > 0.01 && (
        <g opacity={calloutIn} transform={`translate(0, ${(1 - calloutIn) * 8})`}>
          <text
            x="40"
            y="738"
            fontFamily="'Instrument Serif', 'Noto Serif', Georgia, serif"
            fontStyle="italic"
            fontSize="26"
            fill={T.muted}
          >
            „Nie moje słowa, żeby nie było — ale wiemy jak jest.”
          </text>
        </g>
      )}

      {/* Disclaimer stamp on "Kogo cytujesz?!" -> "poprzednie lata" */}
      {disclaimerIn > 0.01 && (
        <g opacity={disclaimerIn} transform={`translate(0, ${(1 - disclaimerIn) * 8})`}>
          <rect
            x="612"
            y="712"
            width="328"
            height="34"
            rx="2"
            fill={T.paper2}
            stroke={T.ink}
            strokeWidth="1.5"
          />
          <text
            x="776"
            y="734"
            textAnchor="middle"
            fontFamily="'Geist Mono', ui-monospace, monospace"
            fontSize="14"
            fontWeight="600"
            letterSpacing="1.6"
            fill={T.ink}
          >
            DISCLAIMER: POPRZEDNIE LATA
          </text>
        </g>
      )}
    </svg>
  );
};

export const VariantDDiagramDesign: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const t = frame / fps;

  // Dynamic camera cuts: Kajetan (right half) vs Piotrek (left half on "Kogo cytujesz?!")
  const isPiotrekShot = t >= 47.55 && t <= 50.15;

  // Subtle rhythmic punch-in zoom every 4.2s for natural pacing
  const beatIndex = Math.floor(t / 4.2);
  const beatLocal = (t % 4.2) / 4.2;
  const punchZoom = isPiotrekShot
    ? interpolate(t, [47.55, 50.15], [1.08, 1.15], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})
    : beatIndex % 2 === 0
      ? interpolate(beatLocal, [0, 1], [1.02, 1.07])
      : interpolate(beatLocal, [0, 1], [1.09, 1.04]);

  const activeChunk = CHUNKS.find((c) => t >= c.start - 0.08 && t <= c.end + 0.16);

  // Mid-video + late CTA banner in safe zone above Shorts UI
  const ctaOpacity = (() => {
    if (t >= 18.0 && t <= 26.5) {
      return interpolate(t, [18.0, 18.4, 26.0, 26.5], [0, 1, 1, 0], {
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

  const progressPct = (frame / durationInFrames) * 100;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: T.paper,
        fontFamily: "'Geist', 'Libre Franklin', sans-serif",
        overflow: 'hidden',
      }}
    >
      {/* Load Google Fonts for authentic diagram-design typography + Polish diacritics */}
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600;700&family=Geist+Mono:wght@400;500;600&family=Noto+Serif:ital@0;1&display=swap');
        @font-face {
          font-family: 'Libre Franklin';
          src: url('${staticFile('LibreFranklin.ttf')}') format('truetype');
          font-weight: 100 900;
        }
      `}</style>

      {/* TOP EDITORIAL MASTHEAD BAR */}
      <div
        style={{
          position: 'absolute',
          top: 46,
          left: 50,
          right: 50,
          height: 52,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          borderBottom: `1.5px solid ${T.ink}`,
          paddingBottom: 10,
          zIndex: 20,
        }}
      >
        <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
          <div
            style={{
              width: 12,
              height: 12,
              backgroundColor: T.accent,
              borderRadius: 2,
            }}
          />
          <span
            style={{
              fontFamily: "'Geist Mono', ui-monospace, monospace",
              fontSize: 20,
              fontWeight: 600,
              letterSpacing: '0.14em',
              color: T.ink,
            }}
          >
            BETTER DEV CLUB
          </span>
        </div>
        <span
          style={{
            fontFamily: "'Geist Mono', ui-monospace, monospace",
            fontSize: 18,
            fontWeight: 500,
            letterSpacing: '0.12em',
            color: T.muted,
          }}
        >
          {isPiotrekShot ? 'SPEAKER: PIOTREK' : 'EP. 048 · ARCHITEKTURA'}
        </span>
      </div>

      {/* TOP VIDEO FRAME (Framed Editorial Window, 980x690) */}
      <div
        style={{
          position: 'absolute',
          top: 118,
          left: 50,
          width: 980,
          height: 690,
          borderRadius: 8,
          overflow: 'hidden',
          border: `2px solid ${T.ink}`,
          backgroundColor: '#1a1d26',
        }}
      >
        {/* Crop to active speaker half (Kajetan = right half, Piotrek = left half) */}
        <div
          style={{
            position: 'absolute',
            top: 0,
            left: isPiotrekShot ? 0 : -980,
            width: 1960,
            height: 690,
            transform: `scale(${punchZoom})`,
            transformOrigin: isPiotrekShot ? '25% 38%' : '75% 38%',
          }}
        >
          <OffthreadVideo
            src={staticFile('clip.mp4')}
            style={{
              width: 1960,
              height: 1102,
              marginTop: -155,
              objectFit: 'cover',
            }}
          />
        </div>

        {/* Minimal corner speaker tag inside video */}
        <div
          style={{
            position: 'absolute',
            top: 18,
            left: 18,
            backgroundColor: T.paper,
            border: `1.5px solid ${T.ink}`,
            borderRadius: 3,
            padding: '6px 14px',
            fontFamily: "'Geist Mono', ui-monospace, monospace",
            fontSize: 16,
            fontWeight: 600,
            letterSpacing: '0.12em',
            color: T.ink,
          }}
        >
          {isPiotrekShot ? 'PIOTREK STAPP' : 'KAJETAN DUSZYŃSKI'}
        </div>
      </div>

      {/* EDITORIAL KARAOKE CAPTIONS (sitting cleanly on the seam below video) */}
      {activeChunk && (
        <div
          style={{
            position: 'absolute',
            top: 752,
            left: 50,
            right: 50,
            display: 'flex',
            justifyContent: 'center',
            zIndex: 30,
          }}
        >
          <div
            style={{
              backgroundColor: T.ink,
              border: `2px solid ${T.ink}`,
              borderRadius: 6,
              padding: '14px 28px',
              display: 'flex',
              flexWrap: 'wrap',
              justifyContent: 'center',
              gap: '8px 22px',
              maxWidth: 940,
            }}
          >
            {activeChunk.words.map((w, idx) => {
              const isSpoken = t >= w.start - 0.04 && t <= w.end + 0.08;
              const isPast = t > w.end + 0.08;
              return (
                <span
                  key={`${w.start}-${idx}`}
                  style={{
                    fontFamily: "'Geist', 'Libre Franklin', sans-serif",
                    fontSize: 48,
                    fontWeight: 800,
                    lineHeight: 1.12,
                    letterSpacing: '-0.01em',
                    color: isSpoken ? '#f59e77' : isPast ? '#ffffff' : 'rgba(245,245,245,0.68)',
                    borderBottom: isSpoken ? `4px solid ${T.accent}` : '4px solid transparent',
                    paddingBottom: 2,
                  }}
                >
                  {w.text}
                </span>
              );
            })}
          </div>
        </div>
      )}

      {/* BOTTOM EDITORIAL DIAGRAM CANVAS (cathrynlavery/diagram-design) */}
      <div
        style={{
          position: 'absolute',
          top: 868,
          left: 50,
          width: 980,
          height: 760,
          zIndex: 10,
        }}
      >
        <EditorialDiagram t={t} frame={frame} fps={fps} />
      </div>

      {/* LARGE MOBILE-READABLE EDITORIAL CTA BANNER (YT Shorts Safe Zone) */}
      {ctaOpacity > 0.01 && (
        <div
          style={{
            position: 'absolute',
            bottom: 182,
            left: 50,
            width: 820,
            opacity: ctaOpacity,
            transform: `translateY(${(1 - ctaOpacity) * 18}px)`,
            backgroundColor: T.ink,
            border: `2px solid ${T.ink}`,
            borderLeft: `10px solid ${T.accent}`,
            borderRadius: 6,
            padding: '20px 26px',
            display: 'flex',
            alignItems: 'center',
            gap: 20,
            zIndex: 40,
          }}
        >
          <Img
            src={staticFile('bdc-logo.png')}
            style={{
              width: 68,
              height: 68,
              borderRadius: 6,
              backgroundColor: T.paper,
              padding: 4,
              flexShrink: 0,
            }}
          />
          <div style={{display: 'flex', flexDirection: 'column', gap: 4}}>
            <span
              style={{
                fontFamily: "'Geist Mono', ui-monospace, monospace",
                fontSize: 18,
                fontWeight: 600,
                letterSpacing: '0.12em',
                color: '#f08a59',
              }}
            >
              CAŁY ODCINEK #48 · BETTER DEV CLUB
            </span>
            <span
              style={{
                fontFamily: "'Geist', 'Libre Franklin', sans-serif",
                fontSize: 33,
                fontWeight: 800,
                color: '#ffffff',
                lineHeight: 1.15,
              }}
            >
              Kliknij powiązane wideo poniżej ↓
            </span>
          </div>
        </div>
      )}

      {/* Subtle hairline editorial progress bar at very top */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: `${progressPct}%`,
          height: 6,
          backgroundColor: T.accent,
          zIndex: 50,
        }}
      />
    </AbsoluteFill>
  );
};
