# Tlkhoon-Dns brand kit

This directory contains standalone visual identity assets. It does not change DNS, relay, routing, account, installer, or service behavior.

## Assets
- `logo.svg`: horizontal wordmark for dark surfaces.
- `favicon.svg`: compact browser-tab mark.
- `tokens.css`: design tokens, optional light theme, five accent palettes, subtle dot pattern, accessible focus and reduced-motion-aware hover treatment.

## Visual direction
- Primary hue: emerald (`#10b981`).
- Base: deep green-black (`#0b1714`), layered forest surfaces.
- Typography: system sans-serif / Inter where installed.
- Corners: 16px; restrained shadows; thin low-contrast borders.
- Use motion sparingly and respect `prefers-reduced-motion`.

## Integration note
These assets are intentionally not wired into the installer or runtime panel. Apply them only to an independently lawful DNS administration interface after a separate UI review. Keep internal service identifiers and filesystem paths unchanged for compatibility.
