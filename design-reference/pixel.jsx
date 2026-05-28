// pixel.jsx — Pixel art mascot system
// Exports to window: PixelArt, MASCOT_FRAMES, PALETTES, getMood, PixelText

// ===== PIXEL FONT (3x5) =====
const PIXEL_FONT_3x5 = {
  '0': ['###','#.#','#.#','#.#','###'],
  '1': ['.#.','##.','.#.','.#.','###'],
  '2': ['##.','..#','.#.','#..','###'],
  '3': ['##.','..#','.#.','..#','##.'],
  '4': ['#.#','#.#','###','..#','..#'],
  '5': ['###','#..','##.','..#','##.'],
  '6': ['.##','#..','###','#.#','###'],
  '7': ['###','..#','.#.','#..','#..'],
  '8': ['###','#.#','###','#.#','###'],
  '9': ['###','#.#','###','..#','##.'],
  '%': ['#.#','..#','.#.','#..','#.#'],
  ':': ['...','.#.','...','.#.','...'],
  '.': ['...','...','...','...','.#.'],
  '/': ['..#','..#','.#.','#..','#..'],
  ' ': ['...','...','...','...','...'],
  'A': ['.#.','#.#','###','#.#','#.#'],
  'B': ['##.','#.#','##.','#.#','##.'],
  'C': ['.##','#..','#..','#..','.##'],
  'D': ['##.','#.#','#.#','#.#','##.'],
  'E': ['###','#..','##.','#..','###'],
  'F': ['###','#..','##.','#..','#..'],
  'G': ['.##','#..','#.#','#.#','.##'],
  'H': ['#.#','#.#','###','#.#','#.#'],
  'I': ['###','.#.','.#.','.#.','###'],
  'J': ['..#','..#','..#','#.#','.#.'],
  'K': ['#.#','#.#','##.','#.#','#.#'],
  'L': ['#..','#..','#..','#..','###'],
  'M': ['#.#','###','###','#.#','#.#'],
  'N': ['#.#','###','###','###','#.#'],
  'O': ['.#.','#.#','#.#','#.#','.#.'],
  'P': ['##.','#.#','##.','#..','#..'],
  'Q': ['.#.','#.#','#.#','##.','.##'],
  'R': ['##.','#.#','##.','#.#','#.#'],
  'S': ['.##','#..','.#.','..#','##.'],
  'T': ['###','.#.','.#.','.#.','.#.'],
  'U': ['#.#','#.#','#.#','#.#','.#.'],
  'V': ['#.#','#.#','#.#','#.#','.#.'],
  'W': ['#.#','#.#','###','###','#.#'],
  'X': ['#.#','#.#','.#.','#.#','#.#'],
  'Y': ['#.#','#.#','.#.','.#.','.#.'],
  'Z': ['###','..#','.#.','#..','###'],
  '-': ['...','...','###','...','...'],
  '!': ['.#.','.#.','.#.','...','.#.'],
  '+': ['...','.#.','###','.#.','...'],
};

function PixelText({ text, pixelSize = 2, color = '#fff', spacing = 1 }) {
  const chars = String(text).toUpperCase().split('');
  const charWidth = 3;
  const totalChars = chars.length;
  const width = (charWidth + spacing) * totalChars * pixelSize;
  const height = 5 * pixelSize;
  const rects = [];
  chars.forEach((ch, ci) => {
    const glyph = PIXEL_FONT_3x5[ch] || PIXEL_FONT_3x5[' '];
    glyph.forEach((row, ry) => {
      row.split('').forEach((c, cx) => {
        if (c === '#') {
          rects.push(
            <rect
              key={`${ci}-${ry}-${cx}`}
              x={(ci * (charWidth + spacing) + cx) * pixelSize}
              y={ry * pixelSize}
              width={pixelSize}
              height={pixelSize}
              fill={color}
              shapeRendering="crispEdges"
            />
          );
        }
      });
    });
  });
  return (
    <svg
      width={width}
      height={height}
      viewBox={`0 0 ${width} ${height}`}
      style={{ display: 'block', imageRendering: 'pixelated' }}
    >
      {rects}
    </svg>
  );
}

// ===== MASCOT FRAMES =====
// 20x20 grid. Each frame is array of 20 strings (each 20 chars long).
// Symbols:
//   .  transparent
//   B  body (mid)
//   L  body light (highlight)
//   D  body dark (shadow)
//   A  antenna stem (dark)
//   T  antenna tip (accent)
//   W  eye white
//   E  eye pupil (black)
//   M  mouth dark
//   m  mouth light (tongue / inner)
//   S  sparkle (yellow)
//   ~  sweat / tear (blue)
//   r  red blush
//   x  X-eye

// Helper to assert 20x20
const F = (arr) => {
  if (arr.length !== 20) console.warn('frame not 20 rows', arr.length);
  arr.forEach((r, i) => { if (r.length !== 20) console.warn('row', i, 'len', r.length); });
  return arr;
};

// HAPPY — frame 0 (idle base)
const happy0 = F([
  '..........T.........',
  '..........A.........',
  '..........A.........',
  '........DDBDD.......',
  '......DDLLLBBBD.....',
  '.....DLLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLLWWLLLLWWLLBD..',
  '...DLLWELLLLWELLBD..',
  '...DLLWWLLLLWWLLBD..',
  '...DLLLLLLLLLLLBBD..',
  '...DLLLMMMMMMLLBBD..',
  '....DLLLMmmmMLBBD...',
  '.....DLLLMMMLBBD....',
  '......DDLLLBBBD.....',
  '........DDBDD.......',
  '.........DBD........',
  '........D...D.......',
  '.......D.....D......',
]);

// HAPPY — frame 1 (bouncy: shifted up, mouth bigger)
const happy1 = F([
  '..........T.........',
  '.........TAT........',
  '..........A.........',
  '........DDBDD.......',
  '......DDLLLBBBD..S..',
  '.....DLLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLLWWLLLLWWLLBD..',
  '...DLLWELLLLWELLBD..',
  '.S.DLLWWLLLLWWLLBD..',
  '...DLLLLrrLLrLLLBD..',
  '...DLLMMMMMMMMLBBD..',
  '....DLMmmmmmmMBBD...',
  '.....DLLMMMMLBBD....',
  '......DDLLLBBBD.....',
  '........DDBDD.......',
  '.........DBD........',
  '.......DD...DD......',
  '......D.......D.....',
]);

// CHILL — frame 0
const chill0 = F([
  '..........T.........',
  '..........A.........',
  '..........A.........',
  '........DDBDD.......',
  '......DDLLLBBBD.....',
  '.....DLLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLEELLLLEELLBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLLLLLLLLLBBD..',
  '...DLLLLMMMMLLLBBD..',
  '....DLLLLLLLLLBBD...',
  '.....DLLLLLLLBBD....',
  '......DDLLLBBBD.....',
  '........DDBDD.......',
  '.........DBD........',
  '........D...D.......',
  '.......D.....D......',
]);

// CHILL — frame 1 (tiny breathe: row shift)
const chill1 = F([
  '..........T.........',
  '..........A.........',
  '..........A.........',
  '..........A.........',
  '........DDBDD.......',
  '......DDLLLBBBD.....',
  '.....DLLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLLEELLLLEELLBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLLLLLLLLLBBD..',
  '...DLLLLMMMMLLLBBD..',
  '....DLLLLLLLLLBBD...',
  '.....DLLLLLLLBBD....',
  '......DDLLLBBBD.....',
  '........DDBDD.......',
  '.........DBD........',
  '........D...D.......',
  '.......D.....D......',
]);

// TIRED — frame 0 (droopy)
const tired0 = F([
  '..........T.........',
  '..........A.........',
  '.........DBD........',
  '.......DDLLBDD......',
  '.....DDLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLL~~~LLL~~~LBD..',
  '...DLLEEELLLEEELBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLLMMMMLLLLBD..',
  '....DLLLLLLLLLBBD...',
  '.....DLLLLLLLBBD....',
  '......DDLLLBBBD.....',
  '........DDBDD.......',
  '........D...D.......',
  '.......D.....D......',
]);

// TIRED — frame 1 (yawn)
const tired1 = F([
  '..........T.........',
  '..........A.........',
  '.........DBD........',
  '.......DDLLBDD......',
  '.....DDLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLL---LLL---LBD..',
  '...DLLEEELLLEEELBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLLMMMMMMLLBD..',
  '...DLLLMmmmmmMLLBD..',
  '....DLLMmmmmmMLBBD..',
  '.....DLLMMMMMLBBD...',
  '......DDLLLBBBD.....',
  '........DDBDD.......',
  '........D...D.......',
  '.......D.....D......',
]);

// WORRIED — frame 0 (sweat, wide eyes)
const worried0 = F([
  '..........T.........',
  '..........A.........',
  '..........A.........',
  '........DDBDD.......',
  '......DDLLLBBBD.....',
  '.....DLLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLWWWLLLLWWWLBD..',
  '...DLWEWLLLLWEWLBD..',
  '...DLWWWLLLLWWWLB~..',
  '...DLLLLLLLLLLLBB~..',
  '...DLLLLMMMMLLLBB~..',
  '....DLLLLLLLLLBBD~..',
  '.....DLLLLLLLBBD....',
  '......DDLLLBBBD.....',
  '........DDBDD.......',
  '.........DBD........',
  '........D...D.......',
  '.......D.....D......',
]);

// WORRIED — frame 1 (sweat moves, eyes shift)
const worried1 = F([
  '..........T.........',
  '..........A.........',
  '..........A.........',
  '........DDBDD.......',
  '......DDLLLBBBD.....',
  '.....DLLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLWWWLLLLWWWLBD..',
  '...DLWEWLLLLWEWLBD..',
  '...DLWWWLLLLWWWLBD..',
  '...DLLLLLLLLLLLBB~..',
  '...DLLLLOOOOLLLBB~~.',
  '....DLLLLLLLLLBBD.~.',
  '.....DLLLLLLLBBD....',
  '......DDLLLBBBD.....',
  '........DDBDD.......',
  '.........DBD........',
  '........D...D.......',
  '.......D.....D......',
]);

// DEAD — frame 0 (X eyes, tongue out)
const dead0 = F([
  '..........T.........',
  '..........A.........',
  '..........A.........',
  '........DDBDD.......',
  '......DDLLLBBBD.....',
  '.....DLLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLxLxLLLLxLxLBD..',
  '...DLLxLLLLLLxLLBD..',
  '...DLxLxLLLLxLxLBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLMMMMMMLLLBD..',
  '....DLLMmmmmMLLBD...',
  '.....DLLmmmmLBBD....',
  '......DDmmmBBBD.....',
  '........DDBDD.......',
  '.........DBD........',
  '........D...D.......',
  '.......D.....D......',
]);

// DEAD — frame 1 (same but tongue slightly different)
const dead1 = F([
  '..........T.........',
  '..........A.........',
  '..........A.........',
  '........DDBDD.......',
  '......DDLLLBBBD.....',
  '.....DLLLLLLBBBD....',
  '....DLLLLLLLLBBBD...',
  '...DLLLLLLLLLLLBBD..',
  '...DLxLxLLLLxLxLBD..',
  '...DLLxLLLLLLxLLBD..',
  '...DLxLxLLLLxLxLBD..',
  '...DLLLLLLLLLLLLBD..',
  '...DLLLMMMMMMLLLBD..',
  '....DLLMmmmmMLLBD...',
  '.....DLLMmmmLBBD....',
  '......DDLmmBBBD.....',
  '........DDBDD.......',
  '.........DBD........',
  '........D...D.......',
  '.......D.....D......',
]);

const MASCOT_FRAMES = {
  happy:   [happy0, happy1],
  chill:   [chill0, chill1],
  tired:   [tired0, tired1],
  worried: [worried0, worried1],
  dead:    [dead0, dead1],
};

// ===== PALETTES =====
// Each palette maps mascot symbols + screen tokens
const PALETTES = {
  color: {
    name: 'Full Color',
    bg:        '#0d1117',
    bgAlt:     '#161b22',
    panel:     '#1c2230',
    panelDark: '#0a0d14',
    fg:        '#e6edf3',
    fgDim:     '#7d8590',
    accent:    '#58a6ff',
    danger:    '#f85149',
    text:      '#e6edf3',
    textOnDark:'#e6edf3',
    border:    '#30363d',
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
    bg:        '#0f380f', // darkest green
    bgAlt:     '#306230',
    panel:     '#8bac0f',
    panelDark: '#306230',
    fg:        '#9bbc0f',
    fgDim:     '#306230',
    accent:    '#9bbc0f',
    danger:    '#306230',
    text:      '#0f380f',
    textOnDark:'#9bbc0f',
    border:    '#0f380f',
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
    bg:        '#1d2b53',
    bgAlt:     '#7e2553',
    panel:     '#29366f',
    panelDark: '#1d2b53',
    fg:        '#fff1e8',
    fgDim:     '#83769c',
    accent:    '#ffec27',
    danger:    '#ff004d',
    text:      '#fff1e8',
    textOnDark:'#fff1e8',
    border:    '#000000',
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
    bg:        '#0d0d0d',
    bgAlt:     '#1d1d1d',
    panel:     '#1d1d1d',
    panelDark: '#0d0d0d',
    fg:        '#fcfcfc',
    fgDim:     '#7c7c7c',
    accent:    '#fcbcb0',
    danger:    '#e40058',
    text:      '#fcfcfc',
    textOnDark:'#fcfcfc',
    border:    '#fcfcfc',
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
    bg:        '#000000',
    bgAlt:     '#1a1a1a',
    panel:     '#1a1a1a',
    panelDark: '#000000',
    fg:        '#ffffff',
    fgDim:     '#666666',
    accent:    '#ffffff',
    danger:    '#ffffff',
    text:      '#ffffff',
    textOnDark:'#ffffff',
    border:    '#ffffff',
    mascot: {
      B: '#ffffff', L: '#ffffff', D: '#ffffff',
      A: '#ffffff', T: '#ffffff',
      W: '#000000', E: '#ffffff',
      M: '#ffffff', m: '#ffffff',
      S: '#ffffff', '~': '#ffffff', r: '#ffffff', x: '#ffffff',
    },
  },
};

// ===== PIXEL ART RENDERER =====
function PixelArt({ frame, pixelSize = 4, palette, style }) {
  const rows = frame;
  const w = rows[0].length;
  const h = rows.length;
  const rects = [];
  for (let y = 0; y < h; y++) {
    const row = rows[y];
    for (let x = 0; x < w; x++) {
      const ch = row[x];
      const color = palette[ch];
      if (!color) continue;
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
  }
  return (
    <svg
      width={w * pixelSize}
      height={h * pixelSize}
      viewBox={`0 0 ${w * pixelSize} ${h * pixelSize}`}
      style={{ display: 'block', imageRendering: 'pixelated', ...style }}
    >
      {rects}
    </svg>
  );
}

// ===== Mood selector =====
function getMood(pct) {
  if (pct >= 75) return 'happy';
  if (pct >= 50) return 'chill';
  if (pct >= 25) return 'tired';
  if (pct >= 10) return 'worried';
  return 'dead';
}

// Hook for animated frames
function usePixelFrame(speed = 1) {
  const [frame, setFrame] = React.useState(0);
  React.useEffect(() => {
    const ms = Math.max(80, 600 / speed);
    const id = setInterval(() => setFrame((f) => (f + 1) % 2), ms);
    return () => clearInterval(id);
  }, [speed]);
  return frame;
}

Object.assign(window, { PixelArt, PixelText, MASCOT_FRAMES, PALETTES, getMood, usePixelFrame });
