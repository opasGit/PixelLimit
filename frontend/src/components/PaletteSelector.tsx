import MenuItem from '@mui/material/MenuItem';
import Select from '@mui/material/Select';
import type { SelectChangeEvent } from '@mui/material/Select';

import type { PaletteKey } from '../lib/palette';
import { PALETTES } from '../lib/palette';

export interface PaletteSelectorProps {
  value: PaletteKey;
  onChange: (key: PaletteKey) => void;
}

const PALETTE_KEYS = Object.keys(PALETTES) as PaletteKey[];

export default function PaletteSelector({ value, onChange }: PaletteSelectorProps) {
  function handleChange(e: SelectChangeEvent) {
    onChange(e.target.value as PaletteKey);
  }
  return (
    <Select<PaletteKey>
      size="small"
      value={value}
      onChange={handleChange}
      inputProps={{ 'aria-label': 'Palette' }}
      sx={{ minWidth: 140, fontSize: 13 }}
    >
      {PALETTE_KEYS.map((key) => (
        <MenuItem key={key} value={key}>
          {PALETTES[key].name}
        </MenuItem>
      ))}
    </Select>
  );
}
