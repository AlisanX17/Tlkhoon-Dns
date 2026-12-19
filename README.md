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

Run these commands on each machine that is part of the installation (for example, the exit and each relay). The installer asks for the machine's role and required connection details.

### Install or update

```bash
curl -fsSLO https://raw.githubusercontent.com/AlisanX17/Tlkhoon-Dns/main/tlkhoon-dns.sh
sudo bash tlkhoon-dns.sh
```

### Remove

```bash
sudo bash tlkhoon-dns.sh --uninstall
```

The uninstaller asks for confirmation. By default it keeps the customer database (customers, plans, admins, balances and settings) and installed system packages. It keeps backups under `/var/backups/smart-dns`. Configuration credentials are moved into a timestamped backup there; keep that directory safe.

**Do not** set `DELETE_DB=1` unless you intentionally want to delete the customer database. Do not set `PURGE_PACKAGES=1` unless you intentionally want to remove shared packages such as nginx, dnsmasq or coturn.

### Remove, then reinstall

Run in this order, on the same machine:

```bash
curl -fsSLO https://raw.githubusercontent.com/AlisanX17/Tlkhoon-Dns/main/tlkhoon-dns.sh
sudo bash tlkhoon-dns.sh --uninstall
sudo bash tlkhoon-dns.sh
```

Use the same machine role and connection details during reinstall. The normal uninstall keeps the database so existing customers and settings can be picked up again. Do not delete `/var/backups/smart-dns` until you have verified the reinstall and restored any required credentials/configuration.
