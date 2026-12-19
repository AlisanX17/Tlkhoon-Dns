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
The admin panel (`templates/smartdns-admin`) and the customer pages (`templates/smartdns-sync`) use these assets: the palette and the five accents in `tokens.css` (plus pink, red and orange), the T mark, the favicon and the dot pattern. Keep internal service identifiers and filesystem paths unchanged for compatibility.


## Install, remove and reinstall

Install or update on Ubuntu/Debian:

```bash
curl -fsSLO https://raw.githubusercontent.com/AlisanX17/Tlkhoon-Dns/main/tlkhoon-dns.sh
sudo bash tlkhoon-dns.sh
```

Remove the components managed by the installer:

```bash
sudo bash tlkhoon-dns.sh --uninstall
```

To remove and reinstall using the latest installer, run these commands in order:

```bash
curl -fsSLO https://raw.githubusercontent.com/AlisanX17/Tlkhoon-Dns/main/tlkhoon-dns.sh
sudo bash tlkhoon-dns.sh --uninstall
sudo bash tlkhoon-dns.sh
```

The normal uninstall keeps the customer database and system packages by default. Do not set `DELETE_DB=1` unless you intend to permanently delete customer data.
