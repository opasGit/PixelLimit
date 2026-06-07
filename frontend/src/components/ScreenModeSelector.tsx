import ToggleButton from '@mui/material/ToggleButton';
import ToggleButtonGroup from '@mui/material/ToggleButtonGroup';
import Typography from '@mui/material/Typography';

export type ScreenMode = 'mascot-hero' | 'dashboard-list' | 'landscape-stats';

const OPTIONS: { value: ScreenMode; label: string }[] = [
  { value: 'mascot-hero',     label: 'Mascot Hero'    },
  { value: 'dashboard-list',  label: 'Dashboard List' },
  { value: 'landscape-stats', label: 'Landscape Stats' },
];

export interface ScreenModeSelectorProps {
  value: ScreenMode;
  onChange: (mode: ScreenMode) => void;
}

export default function ScreenModeSelector({ value, onChange }: ScreenModeSelectorProps) {
  return (
    <ToggleButtonGroup
      exclusive
      size="small"
      value={value}
      onChange={(_, next) => { if (next) onChange(next as ScreenMode); }}
      aria-label="Screen mode"
    >
      {OPTIONS.map((opt) => (
        <ToggleButton key={opt.value} value={opt.value} aria-label={opt.label}>
          <Typography variant="caption" fontWeight={700} sx={{ textTransform: 'none', px: 0.5 }}>
            {opt.label}
          </Typography>
        </ToggleButton>
      ))}
    </ToggleButtonGroup>
  );
}
