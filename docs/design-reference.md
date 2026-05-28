# Design Reference Policy

`design-reference/` is a read-only reference folder for PixelLimit Focus MVP.

Implementation tasks must not edit, rename, format, or regenerate files inside
`design-reference/`. UI ideas should be migrated into new React components under
`frontend/src/`.

## Reference Map

| Reference file | Role | New implementation target |
| --- | --- | --- |
| `design-reference/ESP32 AI Rate Limit Display.html` | Overall layout and color reference | Reference only |
| `design-reference/screens.jsx` | Screen state and transition reference | Reference only |
| `design-reference/app.jsx` | App structure reference | `frontend/src/App.tsx` |
| `design-reference/pixel.jsx` | Pixel progress bar reference | `frontend/src/components/PixelProgressBar.tsx` |
| `design-reference/device.jsx` | ESP32 device preview reference | `frontend/src/components/DevicePreview.tsx` |
| `design-reference/tweaks-panel.jsx` | Usage edit controls reference | `frontend/src/components/UsageEditForm.tsx` |
| `design-reference/design-canvas.jsx` | Dashboard composition reference | `frontend/src/components/DashboardPage.tsx` |
| `design-reference/ai_mascots_3x4_states.html` | Mascot mood visual reference | `frontend/src/components/MascotMood.tsx` |

## Implementation Rule

When a design-reference file inspires implementation, create or edit only files
outside `design-reference/`, usually in `frontend/src/components/`. If a future
task genuinely needs to modify the reference folder, create a separate task with
the reason and expected file changes before editing.

## Read-Only Audit

Audit date: 2026-05-28

Result: no implementation task edited files inside `design-reference/`.

Evidence inspected:

- Current implementation files for migrated UI live in `frontend/src/components/`.
- `git status --short -- design-reference` reports the folder as untracked rather than modified, so there is no tracked diff inside the reference folder to review.
- The reference folder currently contains the original reference set:
  `ESP32 AI Rate Limit Display.html`, `screens.jsx`, `app.jsx`, `pixel.jsx`,
  `device.jsx`, `tweaks-panel.jsx`, `design-canvas.jsx`, and
  `ai_mascots_3x4_states.html`.

Constraint: because `design-reference/` is not tracked by git in this worktree,
future audits should avoid using git diff alone as proof. Keep the folder
read-only and inspect file paths before applying patches.
