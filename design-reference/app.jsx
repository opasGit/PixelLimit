// app.jsx — main App with DesignCanvas + Tweaks for ESP32 AI Rate Limit display

const PROVIDERS = [
  { key: 'claude',  name: 'CLAUDE',  short: 'CLD',  label: 'CLAUDE SONNET 4.5', tokens: '142K / 200K',
    color: '#D97757', colorDark: '#8B4A36', colorLight: '#F4B89E' },
  { key: 'codex',   name: 'CODEX',   short: 'CDX',  label: 'CODEX GPT-5',       tokens: '88K / 128K',
    color: '#10A37F', colorDark: '#0A6B53', colorLight: '#4FD9B0' },
  { key: 'gemini',  name: 'GEMINI',  short: 'GEM',  label: 'GEMINI 2.5 PRO',    tokens: '64K / 250K',
    color: '#4285F4', colorDark: '#1A5BC4', colorLight: '#8AB4F8' },
];

const TWEAK_DEFAULTS = /*EDITMODE-BEGIN*/{
  "usage": 62,
  "provider": "claude",
  "palette": "color",
  "scanline": true,
  "animSpeed": 1,
  "claudeUsage": 62,
  "codexUsage": 88,
  "geminiUsage": 31
}/*EDITMODE-END*/;

function App() {
  const [t, setTweak] = useTweaks(TWEAK_DEFAULTS);
  const basePalette = PALETTES[t.palette] || PALETTES.color;
  const frameIdx = usePixelFrame(t.animSpeed);
  const activeProvider = PROVIDERS.find((p) => p.key === t.provider) || PROVIDERS[0];

  // In the full-color palette, tint accent + mascot with the active provider's brand color.
  // Retro palettes keep their canonical look.
  const palette = t.palette === 'color' ? {
    ...basePalette,
    accent: activeProvider.color,
    mascot: {
      ...basePalette.mascot,
      B: activeProvider.color,
      L: activeProvider.colorLight,
      D: activeProvider.colorDark,
    },
  } : basePalette;

  const allUsage = {
    claude: t.claudeUsage,
    codex: t.codexUsage,
    gemini: t.geminiUsage,
  };

  const sharedProps = {
    pct: t.usage,
    providerKey: t.provider,
    providers: PROVIDERS,
    palette,
    frameIdx,
    tweaks: { scanline: t.scanline },
    resetIn: '01H 23M',
    time: '14:32',
    wifi: true,
    allUsage,
    showBrandColors: t.palette === 'color',
  };

  return (
    <React.Fragment>
      <DesignCanvas>
        <DCSection
          id="intro"
          title="ESP32 AI Rate Limit Display"
          subtitle="2.8″ 240×320 TFT · pixel art mascot reacts to usage · drag the slider in Tweaks to watch moods shift"
        >
          <DCArtboard id="notes" label="Design notes" width={520} height={400}>
            <DesignNotes palette={palette} />
          </DCArtboard>
        </DCSection>

        <DCSection
          id="layouts"
          title="Three screen layouts"
          subtitle="Each renders the SAME data at the current % — toggle providers and palettes via Tweaks"
        >
          <DCArtboard id="tamagotchi" label="A · Tamagotchi hero" width={240} height={320}>
            <ScreenTamagotchi {...sharedProps} />
          </DCArtboard>
          <DCArtboard id="dashboard" label="B · Dashboard list (all APIs)" width={240} height={320}>
            <ScreenDashboard {...sharedProps} />
          </DCArtboard>
          <DCArtboard id="gameboy" label="C · Landscape stats" width={320} height={240}>
            <ScreenGameBoy {...sharedProps} />
          </DCArtboard>
        </DCSection>

        <DCSection
          id="moods"
          title="Mascot moods"
          subtitle="Five states — happy → chill → tired → worried → dead, mapped to % thresholds 75 / 50 / 25 / 10"
        >
          {[
            { pct: 92, label: '92% · HAPPY'   },
            { pct: 62, label: '62% · CHILL'   },
            { pct: 38, label: '38% · TIRED'   },
            { pct: 18, label: '18% · WORRIED' },
            { pct: 5,  label: '5% · DEAD'     },
          ].map(({ pct, label }) => (
            <DCArtboard key={pct} id={'mood-' + pct} label={label} width={160} height={220}>
              <MoodFrame pct={pct} palette={palette} frameIdx={frameIdx} />
            </DCArtboard>
          ))}
        </DCSection>

        <DCSection
          id="device"
          title="In the wild"
          subtitle="Cheap-and-cheerful ESP32-WROOM-32 dev board with the 2.8″ ILI9341 + touch — what you'd actually 3D-print a case for"
        >
          <DCArtboard id="device-mockup" label="ESP32-2432S028R · portrait" width={320} height={460}>
            <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#0a0a0a' }}>
              <ESP32Module orientation="portrait">
                <ScreenTamagotchi {...sharedProps} />
              </ESP32Module>
            </div>
          </DCArtboard>
          <DCArtboard id="device-landscape" label="ESP32-2432S028R · landscape" width={400} height={380}>
            <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#0a0a0a' }}>
              <ESP32Module orientation="landscape">
                <ScreenGameBoy {...sharedProps} />
              </ESP32Module>
            </div>
          </DCArtboard>
        </DCSection>
      </DesignCanvas>

      <TweaksPanel title="Tweaks">
        <TweakSection label="Live demo" />
        <TweakSlider
          label="Usage %"
          value={t.usage}
          min={0}
          max={100}
          unit="%"
          onChange={(v) => {
            setTweak('usage', v);
            // also drive the selected provider's slot
            const key = t.provider + 'Usage';
            setTweak(key, v);
          }}
        />
        <TweakSelect
          label="Active provider"
          value={t.provider}
          options={PROVIDERS.map((p) => ({ value: p.key, label: p.name }))}
          onChange={(v) => {
            setTweak('provider', v);
            // sync slider to that provider's usage
            const key = v + 'Usage';
            if (typeof t[key] === 'number') setTweak('usage', t[key]);
          }}
        />

        <TweakSection label="All provider rates (Dashboard view)" />
        <TweakSlider label="Claude" value={t.claudeUsage} min={0} max={100} unit="%" onChange={(v) => setTweak('claudeUsage', v)} />
        <TweakSlider label="Codex"  value={t.codexUsage}  min={0} max={100} unit="%" onChange={(v) => setTweak('codexUsage', v)} />
        <TweakSlider label="Gemini" value={t.geminiUsage} min={0} max={100} unit="%" onChange={(v) => setTweak('geminiUsage', v)} />

        <TweakSection label="Look & feel" />
        <TweakSelect
          label="Palette"
          value={t.palette}
          options={[
            { value: 'color',   label: 'Full Color (brand-tinted)' },
            { value: 'gameboy', label: 'Game Boy (green)' },
            { value: 'pico8',   label: 'PICO-8 (pink)'    },
            { value: 'nes',     label: 'NES (blue)'       },
            { value: 'mono',    label: 'Mono (B&W)'       },
          ]}
          onChange={(v) => setTweak('palette', v)}
        />
        <TweakToggle label="CRT scanlines" value={t.scanline} onChange={(v) => setTweak('scanline', v)} />
        <TweakSlider label="Anim speed" value={t.animSpeed} min={0.5} max={3} step={0.5} unit="x" onChange={(v) => setTweak('animSpeed', v)} />
      </TweaksPanel>
    </React.Fragment>
  );
}

function MoodFrame({ pct, palette, frameIdx }) {
  const mood = getMood(pct);
  const frame = MASCOT_FRAMES[mood][frameIdx];
  return (
    <div
      style={{
        width: '100%',
        height: '100%',
        background: palette.bg,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        padding: 8,
        boxSizing: 'border-box',
        gap: 8,
        imageRendering: 'pixelated',
      }}
    >
      <PixelArt frame={frame} pixelSize={5} palette={palette.mascot} />
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 2 }}>
        <PixelText text={String(pct)} pixelSize={3} color={pct < 25 ? palette.danger : palette.accent} />
        <PixelText text="%" pixelSize={2} color={palette.fg} />
      </div>
      <PixelText text={mood.toUpperCase()} pixelSize={1} color={palette.fgDim} />
    </div>
  );
}

function DesignNotes({ palette }) {
  const Box = ({ children, c }) => (
    <span style={{ display: 'inline-block', padding: '1px 6px', background: c || palette.bg, color: palette.fg, fontFamily: 'monospace', fontSize: 11, marginRight: 4 }}>
      {children}
    </span>
  );
  return (
    <div
      style={{
        width: '100%',
        height: '100%',
        padding: 18,
        boxSizing: 'border-box',
        background: '#fafaf8',
        color: '#222',
        fontFamily: '"IBM Plex Sans", system-ui, sans-serif',
        fontSize: 13,
        lineHeight: 1.55,
        overflow: 'hidden',
      }}
    >
      <div style={{ fontWeight: 700, fontSize: 15, marginBottom: 6 }}>What this is</div>
      <p style={{ margin: '0 0 10px' }}>
        A small status display for an ESP32 + 2.8″ ILI9341 board (240×320). It shows the rate-limit you have left on each AI provider, with a pixel-art mascot whose mood tracks the remaining quota.
      </p>

      <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 4 }}>Mood mapping</div>
      <p style={{ margin: '0 0 10px' }}>
        <Box>75–100</Box> happy &nbsp;
        <Box>50–74</Box> chill &nbsp;
        <Box>25–49</Box> tired &nbsp;
        <Box>10–24</Box> worried &nbsp;
        <Box>0–9</Box> dead
      </p>

      <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 4 }}>System</div>
      <ul style={{ margin: '0 0 10px 18px', padding: 0 }}>
        <li>20×20 mascot grid, rendered at 5–6× via inline SVG rects (LVGL can do the same via lv_canvas + lv_color_t buffer).</li>
        <li>3×5 pixel font for the readouts — no anti-aliasing, deliberately crunchy.</li>
        <li>4 palettes mapped through symbol tokens (B/L/D/W/E/M/m/~/x/S) so the same mascot data swaps colors instantly.</li>
        <li>Two frames per mood for a subtle idle loop — Anim speed in Tweaks controls the swap rate.</li>
      </ul>

      <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 4 }}>Try the Tweaks panel →</div>
      <p style={{ margin: 0, color: '#555' }}>
        Drag <em>Usage %</em> to watch the mascot react in real time across all three layouts. Switch palettes for Game Boy / PICO-8 / NES / Mono.
      </p>
    </div>
  );
}

ReactDOM.createRoot(document.getElementById('root')).render(<App />);
