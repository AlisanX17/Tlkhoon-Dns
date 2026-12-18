<div align="center">

<img src="docs/brand/logo.svg" alt="Tlkhoon-Dns" width="420">

### A clean, focused interface for DNS service administration

**Tlkhoon-Dns** brings service administration, customer management, and operational visibility together in one dashboard.

[فارسی](README.fa.md) · [Brand guide](docs/brand/README.md) · [License](LICENSE)

</div>

---

## Overview

Tlkhoon-Dns is a DNS service management project with a web-based administration experience. Its interface is designed to make everyday administration clearer, keep important information easy to find, and provide a consistent experience across desktop and mobile screens.

<p align="center">
  <img src="docs/screenshots/home.png" alt="Tlkhoon-Dns administration dashboard" width="88%">
</p>

## Interface highlights

| Area | What you'll find |
|:--|:--|
| **Dashboard** | A central overview of service activity and key status information |
| **Customer management** | Customer accounts and usage summaries |
| **Plans and billing** | Plan, receipt, and subscription management |
| **Server overview** | A consolidated view of registered infrastructure and its reported status |
| **Reports** | Usage summaries and operational reporting |
| **Integrations** | Supporting API and Telegram bot interfaces |

<p align="center">
  <img src="docs/screenshots/nodes.png" alt="Infrastructure overview" width="48%">
  <img src="docs/screenshots/user-usage.png" alt="Customer usage view" width="48%">
</p>

<details>
<summary><strong>More interface previews</strong></summary>

<p align="center">
  <img src="docs/screenshots/plans.png" alt="Plans management" width="48%">
  <img src="docs/screenshots/settings.png" alt="Settings interface" width="48%">
  <img src="docs/screenshots/api.png" alt="API management" width="48%">
  <img src="docs/screenshots/home-dark.png" alt="Dark dashboard theme" width="48%">
</p>
</details>

## Design direction

The Tlkhoon-Dns visual identity uses a restrained emerald palette, clear typography, quiet surfaces, and accessible interaction states. The brand assets and reusable design tokens live in:

- [Logo](docs/brand/logo.svg)
- [Favicon](docs/brand/favicon.svg)
- [Design tokens](docs/brand/tokens.css)
- [Brand usage notes](docs/brand/README.md)

The visual system includes light and dark foundations, several accent palettes, visible keyboard focus, and reduced-motion support.

## Installation

The installer is generated from the source files in this repository. On an Ubuntu or Debian server with root access, run:

```bash
sudo apt-get update
sudo apt-get install -y git python3

git clone https://github.com/AlisanX17/Tlkhoon-Dns.git
cd Tlkhoon-Dns

python3 tools/build-installer.py
sudo bash tlkhoon-dns.sh
```

The installer asks which server role to configure. For a two-server setup, run it separately on each server and follow the prompts to pair them. For a single-server setup, choose the single-server option when prompted.

### Useful commands

Run these from the repository directory after generating `tlkhoon-dns.sh`:

| Command | Description |
|:--|:--|
| `sudo bash tlkhoon-dns.sh --check` | Check system compatibility without making changes |
| `sudo bash tlkhoon-dns.sh --version` | Show installer version |
| `sudo bash tlkhoon-dns.sh --help` | Show available options |
| `sudo bash tlkhoon-dns.sh --uninstall` | Remove components managed by the installer |

### Uninstall

```bash
sudo bash tlkhoon-dns.sh --uninstall
```

The uninstaller asks for confirmation, stops the services it installed, removes its managed configuration, and restores backed-up files where available. The database and installed system packages are kept by default. Review the prompts carefully before confirming; deleting the database or purging packages is optional and can affect customer data or other software on the server.

### Rebuild the installer

After changing installer source files or templates, regenerate the standalone installer:

```bash
python3 tools/build-installer.py
bash -n tlkhoon-dns.sh
```


## Credits

- **[BackPack](https://github.com/AminMGMT/BackPack)** by Amin Mohammadi — an external component referenced by the project and distributed under AGPL-3.0.
- **[Vazirmatn](https://github.com/rastikerdar/vazirmatn)** by Saber Rastikerdar — Persian typeface, SIL Open Font License 1.1.
- **[Poppins](https://github.com/itfoundry/Poppins)** — Latin typeface, SIL Open Font License 1.1.
- **[Simple Icons](https://simpleicons.org/)** — service marks and icons, CC0.
- **[Lucide](https://lucide.dev/)** — interface icons, ISC.
- **[HyperDNS](https://github.com/IzumiRain/HyperDNS)** by Rain — acknowledged as an inspiration for ideas described in the original project documentation.
- **[RIPEstat](https://stat.ripe.net/)** and **[rdap.org](https://rdap.org/)** — public network and registration data sources referenced by the project.
- **[rohammosalli/smart-dns](https://github.com/rohammosalli/smart-dns)** — acknowledged as an origin for part of the original nginx configuration.

Please refer to the respective upstream projects for their full license terms and notices.

## License

This project is released under the **MIT License**. See [LICENSE](LICENSE) for details.
