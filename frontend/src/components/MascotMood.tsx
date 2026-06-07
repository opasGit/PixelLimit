import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';

import type { ProviderId } from '../types/provider';
import type { PaletteKey, MascotTokens } from '../lib/palette';
import { PROVIDER_META } from '../lib/providers';
import { getActivePalette } from '../lib/palette';
import { MASCOT_FRAMES, getMood, usePixelFrame } from '../lib/mascot';

export interface MascotMoodProps {
  pct: number;
  providerKey: ProviderId;
  paletteKey?: PaletteKey;
  size?: 'sm' | 'md' | 'lg';
}

const PIXEL_SIZE_MAP = { sm: 3, md: 4, lg: 5 };

function PixelArt({ frame, pixelSize, mascot }: { frame: string[]; pixelSize: number; mascot: MascotTokens }) {
  const rects: React.ReactNode[] = [];
  frame.forEach((row, y) => {
    row.split('').forEach((ch, x) => {
      const color = mascot[ch as keyof MascotTokens];
      if (!color) return;
      rects.push(
        <rect
          key={`${x}-${y}`}
          x={x * pixelSize}
          y={y * pixelSize}
          width={pixelSize}
          height={pixelSize}
          fill={color}
          shapeRendering="crispEdges"
        />,
      );
    });
  });
  const w = 20 * pixelSize;
  const h = 20 * pixelSize;
  return (
    <svg
      width={w}
      height={h}
      viewBox={`0 0 ${w} ${h}`}
      style={{ display: 'block', imageRendering: 'pixelated' }}
    >
      {rects}
    </svg>
  );
}

export default function MascotMood({ pct, providerKey, paletteKey = 'color', size = 'md' }: MascotMoodProps) {
  const frameIdx = usePixelFrame(1);
  const mood = getMood(pct);
  const frame = MASCOT_FRAMES[mood][frameIdx];
  const pixelSize = PIXEL_SIZE_MAP[size];

  const providerMeta = PROVIDER_META[providerKey];
  const palette = getActivePalette(paletteKey, {
    color: providerMeta.color,
    colorDark: providerMeta.colorDark,
    colorLight: providerMeta.colorLight,
  });

  return (
    <Box
      aria-label={`Mascot mood ${mood}`}
      sx={{ display: 'grid', placeItems: 'center', gap: 0.5 }}
    >
      <PixelArt frame={frame} pixelSize={pixelSize} mascot={palette.mascot} />
      <Typography color="text.secondary" variant="caption">
        {mood}
      </Typography>
    </Box>
  );
}
