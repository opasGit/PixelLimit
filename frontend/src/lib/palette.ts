export type PaletteKey = 'color' | 'gameboy' | 'pico8' | 'nes' | 'mono';

export interface MascotTokens {
  B: string; L: string; D: string;
  A: string; T: string;
  W: string; E: string;
  M: string; m: string;
  S: string; '~': string; r: string; x: string;
}

export interface Palette {
  name: string;
  bg: string;
  bgAlt: string;
  panel: string;
  panelDark: string;
  fg: string;
  fgDim: string;
  accent: string;
  danger: string;
  text: string;
  textOnDark: string;
  border: string;
  mascot: MascotTokens;
}

export const PALETTES: Record<PaletteKey, Palette> = {
  color: {
    name: 'Full Color',
    bg: '#0d1117', bgAlt: '#161b22', panel: '#1c2230', panelDark: '#0a0d14',
    fg: '#e6edf3', fgDim: '#7d8590', accent: '#58a6ff', danger: '#f85149',
    text: '#e6edf3', textOnDark: '#e6edf3', border: '#30363d',
    mascot: {
      B: '#58a6ff', L: '#a6d3ff', D: '#1f6feb',
      A: '#30363d', T: '#f0c419',
      W: '#ffffff', E: '#0d1117',
      M: '#0d1117', m: '#ff7b72',
      S: '#f0c419', '~': '#79c0ff', r: '#ff7b72', x: '#f85149',
    },
  },
  gameboy: {
    name: 'Game Boy',
    bg: '#0f380f', bgAlt: '#306230', panel: '#8bac0f', panelDark: '#306230',
    fg: '#9bbc0f', fgDim: '#306230', accent: '#9bbc0f', danger: '#306230',
    text: '#0f380f', textOnDark: '#9bbc0f', border: '#0f380f',
    mascot: {
      B: '#306230', L: '#8bac0f', D: '#0f380f',
      A: '#0f380f', T: '#9bbc0f',
      W: '#9bbc0f', E: '#0f380f',
      M: '#0f380f', m: '#306230',
      S: '#9bbc0f', '~': '#306230', r: '#306230', x: '#0f380f',
    },
  },
  pico8: {
    name: 'PICO-8',
    bg: '#1d2b53', bgAlt: '#7e2553', panel: '#29366f', panelDark: '#1d2b53',
    fg: '#fff1e8', fgDim: '#83769c', accent: '#ffec27', danger: '#ff004d',
    text: '#fff1e8', textOnDark: '#fff1e8', border: '#000000',
    mascot: {
      B: '#ff77a8', L: '#ffccaa', D: '#7e2553',
      A: '#5f574f', T: '#ffec27',
      W: '#fff1e8', E: '#000000',
      M: '#7e2553', m: '#ff004d',
      S: '#ffec27', '~': '#29adff', r: '#ff004d', x: '#000000',
    },
  },
  nes: {
    name: 'NES',
    bg: '#0d0d0d', bgAlt: '#1d1d1d', panel: '#1d1d1d', panelDark: '#0d0d0d',
    fg: '#fcfcfc', fgDim: '#7c7c7c', accent: '#fcbcb0', danger: '#e40058',
    text: '#fcfcfc', textOnDark: '#fcfcfc', border: '#fcfcfc',
    mascot: {
      B: '#0078f8', L: '#3cbcfc', D: '#0000bc',
      A: '#7c7c7c', T: '#fcfcfc',
      W: '#fcfcfc', E: '#0d0d0d',
      M: '#bc0000', m: '#f87858',
      S: '#fce0a8', '~': '#3cbcfc', r: '#f87858', x: '#0d0d0d',
    },
  },
  mono: {
    name: 'Mono',
    bg: '#000000', bgAlt: '#1a1a1a', panel: '#1a1a1a', panelDark: '#000000',
    fg: '#ffffff', fgDim: '#666666', accent: '#ffffff', danger: '#ffffff',
    text: '#ffffff', textOnDark: '#ffffff', border: '#ffffff',
    mascot: {
      B: '#ffffff', L: '#ffffff', D: '#ffffff',
      A: '#ffffff', T: '#ffffff',
      W: '#000000', E: '#ffffff',
      M: '#ffffff', m: '#ffffff',
      S: '#ffffff', '~': '#ffffff', r: '#ffffff', x: '#ffffff',
    },
  },
};

export function getActivePalette(key: PaletteKey, providerColor?: { color: string; colorDark: string; colorLight: string }): Palette {
  const base = PALETTES[key];
  if (key !== 'color' || !providerColor) return base;
  return {
    ...base,
    accent: providerColor.color,
    mascot: {
      ...base.mascot,
      B: providerColor.color,
      L: providerColor.colorLight,
      D: providerColor.colorDark,
    },
  };
}
