// screens.jsx — Three ESP32 240x320 display layouts
// Exports to window: ScreenTamagotchi, ScreenDashboard, ScreenGameBoy
// Each receives: { pct, providerKey, providers, palette, frameIdx, tweaks, resetIn, time, wifi }

const ICONS = {
  wifi: [
    '.######.',
    '#......#',
    '.######.',
    '#......#',
    '..####..',
    '...##...',
    '....#...',
    '...##...',
  ],
  battery: [
    '#######.',
    '#.....##',
    '#.####.#',
    '#.####.#',
    '#.####.#',
    '#.####.#',
    '#.....##',
    '#######.',
  ],
  clock: [
    '..####..',
    '.#....#.',
    '#..#..##',
    '#..#..##',
    '#..####.',
    '#......#',
    '.#....#.',
    '..####..',
  ],
  arrow: [
    '...#....',
    '..##....',
    '.###....',
    '########',
    '########',
    '.###....',
    '..##....',
    '...#....',
  ],
  bolt: [
    '...###..',
    '..##....',
    '.##.....',
    '#######.',
    '....##..',
    '...##...',
    '..##....',
    '.##.....',
  ],
};

function PixelIcon({ icon, pixelSize = 2, color }) {
  const rows = ICONS[icon] || ICONS.wifi;
  const rects = [];
  rows.forEach((row, y) => {
    row.split('').forEach((c, x) => {
      if (c === '#') {
        rects.push(
          <rect
            key={`${x}-${y}`}
            x={x * pixelSize}
            y={y * pixelSize}
            width={pixelSize}
            height={pixelSize}
            fill={color}
            shapeRendering="crispEdges"
          />
        );
      }
    });
  });
  return (
    <svg
      width={8 * pixelSize}
      height={8 * pixelSize}
      style={{ display: 'block', imageRendering: 'pixelated' }}
    >
      {rects}
    </svg>
  );
}

// Pixel progress bar - chunky
function PixelBar({ pct, width, height = 12, palette, danger, fillOverride }) {
  const innerPad = 2;
  const innerW = width - innerPad * 2;
  const fillW = Math.max(0, Math.min(innerW, Math.round((pct / 100) * innerW)));
  const fillColor = fillOverride || (pct < 10 ? palette.danger : pct < 25 ? palette.danger : palette.accent);
  // chunky segmentation - draw vertical gap every 4px
  const segments = [];
  const segSize = 4;
  for (let x = 0; x < fillW; x += segSize) {
    const w = Math.min(segSize - 1, fillW - x);
    if (w > 0) segments.push({ x: x + innerPad, w });
  }
  return (
    <div
      style={{
        width,
        height,
        background: palette.panelDark,
        border: `2px solid ${palette.fg}`,
        position: 'relative',
        boxSizing: 'border-box',
        imageRendering: 'pixelated',
      }}
    >
      <svg width={width - 4} height={height - 4} style={{ display: 'block' }}>
        {segments.map((s, i) => (
          <rect key={i} x={s.x - innerPad} y={0} width={s.w} height={height - 4} fill={fillColor} shapeRendering="crispEdges" />
        ))}
      </svg>
    </div>
  );
}

// CRT scanline overlay
function ScanlineOverlay({ enabled }) {
  if (!enabled) return null;
  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        pointerEvents: 'none',
        background:
          'repeating-linear-gradient(0deg, rgba(0,0,0,0.18) 0px, rgba(0,0,0,0.18) 1px, transparent 1px, transparent 3px)',
        mixBlendMode: 'multiply',
        zIndex: 50,
      }}
    />
  );
}

// Status bar (shared)
function StatusBar({ palette, time = '14:32', wifi = true, battery = 78, providerLabel }) {
  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '4px 6px',
        background: palette.panelDark,
        borderBottom: `2px solid ${palette.fg}`,
        height: 22,
        boxSizing: 'border-box',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
        <PixelIcon icon="wifi" pixelSize={1} color={wifi ? palette.fg : palette.fgDim} />
        <PixelText text={time} pixelSize={1} color={palette.fg} />
      </div>
      <PixelText text={providerLabel || ''} pixelSize={1} color={palette.accent} />
      <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
        <PixelText text={battery + '%'} pixelSize={1} color={palette.fg} />
        <PixelIcon icon="battery" pixelSize={1} color={palette.fg} />
      </div>
    </div>
  );
}

// ============================================================
// VARIANT A — TAMAGOTCHI HERO (Portrait 240×320)
// ============================================================
function ScreenTamagotchi({ pct, providerKey, providers, palette, frameIdx, tweaks, resetIn, time, wifi }) {
  const mood = getMood(pct);
  const frame = MASCOT_FRAMES[mood][frameIdx];
  const provider = providers.find((p) => p.key === providerKey) || providers[0];
  return (
    <div
      style={{
        width: 240,
        height: 320,
        background: palette.bg,
        color: palette.text,
        fontFamily: 'monospace',
        position: 'relative',
        overflow: 'hidden',
        imageRendering: 'pixelated',
      }}
    >
      <StatusBar palette={palette} time={time} wifi={wifi} battery={78} providerLabel={provider.name} />

      {/* Provider label & big % */}
      <div style={{ padding: '8px 12px 0', textAlign: 'center' }}>
        <div style={{ display: 'inline-block', padding: '2px 6px', border: `2px solid ${palette.fg}`, background: palette.panel }}>
          <PixelText text={provider.label || provider.name} pixelSize={2} color={palette.textOnDark} />
        </div>
      </div>

      {/* Mascot, centered */}
      <div style={{ display: 'flex', justifyContent: 'center', marginTop: 6 }}>
        <PixelArt frame={frame} pixelSize={6} palette={palette.mascot} />
      </div>

      {/* Big % readout */}
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 4, marginTop: 4 }}>
        <PixelText text={String(Math.round(pct))} pixelSize={4} color={pct < 25 ? palette.danger : palette.accent} />
        <PixelText text="%" pixelSize={3} color={palette.fg} />
      </div>
      <div style={{ display: 'flex', justifyContent: 'center', marginTop: 2 }}>
        <PixelText text="REMAINING" pixelSize={1} color={palette.fgDim} />
      </div>

      {/* Progress bar */}
      <div style={{ display: 'flex', justifyContent: 'center', marginTop: 6 }}>
        <PixelBar pct={pct} width={210} height={10} palette={palette} />
      </div>

      {/* Reset countdown */}
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 4, marginTop: 6 }}>
        <PixelIcon icon="clock" pixelSize={1} color={palette.fgDim} />
        <PixelText text={'RESET ' + resetIn} pixelSize={1} color={palette.fgDim} />
      </div>

      {/* Provider tabs */}
      <div
        style={{
          position: 'absolute',
          bottom: 0,
          left: 0,
          right: 0,
          display: 'flex',
          borderTop: `2px solid ${palette.fg}`,
          background: palette.panelDark,
          height: 28,
        }}
      >
        {providers.slice(0, 4).map((p) => {
          const active = p.key === providerKey;
          return (
            <div
              key={p.key}
              style={{
                flex: 1,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                background: active ? palette.fg : 'transparent',
                borderRight: `1px solid ${palette.fgDim}`,
              }}
            >
              <PixelText
                text={p.short}
                pixelSize={1}
                color={active ? palette.bg : palette.fg}
              />
            </div>
          );
        })}
      </div>

      <ScanlineOverlay enabled={tweaks.scanline} />
    </div>
  );
}

// ============================================================
// VARIANT B — DASHBOARD LIST (Portrait 240×320)
// ============================================================
function ScreenDashboard({ pct, providerKey, providers, palette, frameIdx, tweaks, resetIn, time, wifi, allUsage, showBrandColors }) {
  // For dashboard view, mascot reflects the SELECTED provider's pct
  const mood = getMood(pct);
  const frame = MASCOT_FRAMES[mood][frameIdx];
  return (
    <div
      style={{
        width: 240,
        height: 320,
        background: palette.bg,
        color: palette.text,
        fontFamily: 'monospace',
        position: 'relative',
        overflow: 'hidden',
        imageRendering: 'pixelated',
      }}
    >
      <StatusBar palette={palette} time={time} wifi={wifi} battery={78} providerLabel="RATE LIMITS" />

      {/* Header row: small mascot + title */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          padding: '6px 10px',
          gap: 10,
          borderBottom: `1px solid ${palette.fgDim}`,
        }}
      >
        <div style={{ background: palette.panel, padding: 2, border: `2px solid ${palette.fg}` }}>
          <PixelArt frame={frame} pixelSize={3} palette={palette.mascot} />
        </div>
        <div style={{ flex: 1 }}>
          <PixelText text="ALL APIS" pixelSize={2} color={palette.fg} />
          <div style={{ height: 4 }} />
          <PixelText text={'RESET ' + resetIn} pixelSize={1} color={palette.fgDim} />
          <div style={{ height: 3 }} />
          <PixelText text={'TODAY ' + time} pixelSize={1} color={palette.fgDim} />
        </div>
      </div>

      {/* Provider rows */}
      <div style={{ padding: '6px 10px' }}>
        {providers.map((p) => {
          const u = (allUsage && allUsage[p.key]) ?? (p.key === providerKey ? pct : 0);
          const active = p.key === providerKey;
          const labelColor = u < 25 ? palette.danger : palette.fg;
          const brandAccent = showBrandColors ? p.color : palette.accent;
          return (
            <div
              key={p.key}
              style={{
                marginBottom: 8,
                padding: '4px 6px',
                background: active ? palette.panel : 'transparent',
                border: active ? `2px solid ${brandAccent}` : `2px solid ${palette.fgDim}`,
                borderLeft: showBrandColors ? `6px solid ${p.color}` : (active ? `2px solid ${brandAccent}` : `2px solid ${palette.fgDim}`),
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 4 }}>
                <PixelText text={p.label || p.name} pixelSize={1} color={palette.fg} />
                <div style={{ display: 'flex', gap: 2, alignItems: 'baseline' }}>
                  <PixelText text={String(Math.round(u))} pixelSize={2} color={labelColor} />
                  <PixelText text="%" pixelSize={1} color={palette.fgDim} />
                </div>
              </div>
              <PixelBar pct={u} width={210} height={8} palette={palette} fillOverride={showBrandColors && u >= 10 ? p.color : undefined} />
            </div>
          );
        })}
      </div>

      <ScanlineOverlay enabled={tweaks.scanline} />
    </div>
  );
}

// ============================================================
// VARIANT C — GAME BOY (Landscape 320×240)
// ============================================================
function ScreenGameBoy({ pct, providerKey, providers, palette, frameIdx, tweaks, resetIn, time, wifi }) {
  const mood = getMood(pct);
  const frame = MASCOT_FRAMES[mood][frameIdx];
  const provider = providers.find((p) => p.key === providerKey) || providers[0];
  return (
    <div
      style={{
        width: 320,
        height: 240,
        background: palette.bg,
        color: palette.text,
        fontFamily: 'monospace',
        position: 'relative',
        overflow: 'hidden',
        imageRendering: 'pixelated',
        display: 'flex',
        flexDirection: 'column',
      }}
    >
      <StatusBar palette={palette} time={time} wifi={wifi} battery={78} providerLabel="GB-MODE" />

      <div style={{ flex: 1, display: 'flex', padding: 8, gap: 8 }}>
        {/* Left: mascot in frame */}
        <div
          style={{
            background: palette.panel,
            border: `2px solid ${palette.fg}`,
            padding: 6,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'space-between',
            width: 140,
          }}
        >
          <PixelText text={(provider.label || provider.name).toUpperCase()} pixelSize={1} color={palette.textOnDark} />
          <PixelArt frame={frame} pixelSize={5} palette={palette.mascot} />
          <PixelText text={mood.toUpperCase()} pixelSize={1} color={palette.textOnDark} />
        </div>

        {/* Right: stats stack */}
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: 6 }}>
          <div style={{ border: `2px solid ${palette.fg}`, padding: '6px 8px', background: palette.panel }}>
            <PixelText text="USAGE" pixelSize={1} color={palette.textOnDark} />
            <div style={{ height: 4 }} />
            <div style={{ display: 'flex', alignItems: 'baseline', gap: 2 }}>
              <PixelText text={String(Math.round(pct))} pixelSize={4} color={pct < 25 ? palette.danger : palette.accent} />
              <PixelText text="%" pixelSize={2} color={palette.textOnDark} />
            </div>
            <div style={{ height: 4 }} />
            <PixelBar pct={pct} width={140} height={8} palette={palette} />
          </div>

          <div style={{ border: `2px solid ${palette.fg}`, padding: '4px 6px', background: palette.panelDark }}>
            <PixelText text="RESET IN" pixelSize={1} color={palette.fgDim} />
            <div style={{ height: 3 }} />
            <PixelText text={resetIn} pixelSize={2} color={palette.fg} />
          </div>

          <div style={{ border: `2px solid ${palette.fg}`, padding: '4px 6px', background: palette.panelDark, flex: 1 }}>
            <PixelText text="TOKENS" pixelSize={1} color={palette.fgDim} />
            <div style={{ height: 3 }} />
            <PixelText text={provider.tokens || '0 / 0'} pixelSize={1} color={palette.fg} />
          </div>
        </div>
      </div>

      {/* Bottom: provider selector "D-pad" */}
      <div
        style={{
          borderTop: `2px solid ${palette.fg}`,
          background: palette.panelDark,
          display: 'flex',
          height: 26,
        }}
      >
        {providers.slice(0, 4).map((p) => {
          const active = p.key === providerKey;
          return (
            <div
              key={p.key}
              style={{
                flex: 1,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: 4,
                background: active ? palette.fg : 'transparent',
                borderRight: `1px solid ${palette.fgDim}`,
              }}
            >
              <PixelText text={p.short} pixelSize={1} color={active ? palette.bg : palette.fg} />
            </div>
          );
        })}
      </div>

      <ScanlineOverlay enabled={tweaks.scanline} />
    </div>
  );
}

Object.assign(window, { ScreenTamagotchi, ScreenDashboard, ScreenGameBoy, PixelIcon, PixelBar, ScanlineOverlay, StatusBar });
