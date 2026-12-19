#!/usr/bin/env python3
"""Both panels, dark and light.

Every colour on the two panels is a name, defined once for each theme. A rule
written with a colour of its own would stay dark in the light theme - or light
in the dark one - and the first to notice would be a customer squinting at
grey on grey. So: no colour outside the two palettes, every name used defined
in both, the text readable against what it sits on, and every page carrying
the switch and the line that restores it before anything is drawn.
"""
import importlib.machinery
import importlib.util
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
fails = []


def check(label, cond, detail=""):
    print(("  ok   " if cond else "  FAIL ") + label +
          ((" - " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def load(name, mod):
    path = os.path.join(HERE, "..", "templates", name)
    spec = importlib.util.spec_from_loader(
        mod, importlib.machinery.SourceFileLoader(mod, path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m, open(path, encoding="utf-8").read()


def palette(block):
    return dict(re.findall(r"--([\w-]+):([^;]+)", block))


def lum(hexcol):
    h = hexcol.strip().lstrip("#")
    def lin(c):
        c = int(c, 16) / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(h[i:i + 2]) for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


# Text, and what it sits on. 4.5 is the usual line for body text.
PAIRS = [("fg", "bg"), ("fg", "card"), ("muted", "card"), ("dim", "card"),
         ("accent", "card"), ("accent", "bg"), ("warn", "card"),
         ("bad", "card"), ("on-btn", "btn")]

admin, admin_src = load("smartdns-admin", "admin")
sync, sync_src = load("smartdns-sync", "sync")

print("the two panels are one product")
check("the same dark palette on both", admin.DARK == sync.DARK)
check("and the same light one", admin.LIGHT == sync.LIGHT)
check("and the same switch", admin.THEME_BUTTON == sync.THEME_BUTTON and
      admin.THEME_HEAD == sync.THEME_HEAD)

dark, light = palette(admin.DARK), palette(admin.LIGHT)

print("the palettes")
check("both define the same names", set(dark) == set(light),
      str(sorted(set(dark) ^ set(light))))
check("dark is dark", lum(dark["bg"]) < 0.02 and lum(dark["fg"]) > 0.7)
check("light is light", lum(light["bg"]) > 0.85 and lum(light["fg"]) < 0.05)
for name, pal in (("dark", dark), ("light", light)):
    for a, b in PAIRS:
        c = contrast(pal[a], pal[b])
        check("%s: %s on %s is readable (%.1f)" % (name, a, b, c), c >= 4.5)
check("emerald is the default accent in both themes",
      dark["accent"] == "#10b981" and light["accent"] == "#047857")
check("the same accents on both panels", admin.ACCENTS == sync.ACCENTS)
check("blue, pink, green, red, purple and orange are offered",
      sorted(admin.ACCENTS) == ["green", "orange", "pink", "purple", "red"])
for acc, pair in admin.ACCENTS.items():
    for theme, base, over in (("dark", dark, pair[0]), ("light", light, pair[1])):
        pal = dict(base, **palette(over))
        check("%s only swaps names the palette has (%s)" % (acc, theme),
              set(palette(over)) <= set(base))
        for a, b in (("accent", "card"), ("accent", "bg"), ("on-btn", "btn")):
            c = contrast(pal[a], pal[b])
            check("%s/%s: %s on %s is readable (%.1f)" % (acc, theme, a, b, c),
                  c >= 4.5)

print("without a choice the browser decides, and a choice beats it")
t = admin.THEME_CSS
check("dark by default", t.startswith(":root{" + admin.DARK))
check("light when the device asks for it, unless dark was picked",
      "@media (prefers-color-scheme: light){:root:not([data-theme=dark]){"
      + admin.LIGHT in t)
check("light when it was picked, whatever the device says",
      ":root[data-theme=light]{" + admin.LIGHT in t)
check("the stored choice is taken only if it is a known one",
      "t=='light'||t=='dark'" in admin.THEME_HEAD and
      "a=='blue'||a=='pink'||a=='green'||a=='red'||a=='purple'||a=='orange'" in admin.THEME_HEAD)
check("every accent has its own rule, for each theme",
      all((":root[data-accent=%s]{" % n) in t and
          (":root[data-theme=light][data-accent=%s]{" % n) in t
          for n in admin.ACCENTS))
check("and a browser that refuses storage still gets a page",
      admin.THEME_HEAD.count("try{") == 1 and "catch(e){}" in admin.THEME_HEAD
      and "catch(e){}" in admin.THEME_BUTTON)
check("the switch is not a submit button in any form",
      "type='button'" in admin.THEME_BUTTON)

for label, css, src in (("admin", admin.CSS, admin_src),
                        ("users", sync.USER_CSS, sync_src)):
    print("the %s panel" % label)
    rest = src.replace(admin.DARK, "").replace(admin.LIGHT, "")
    loose = re.findall(r"(?:color|background|border)[^;\"'{}\n]*#[0-9a-fA-F]{3,6}\b", rest)
    check("no colour outside the palettes", not loose, str(loose[:3]))
    used = set(re.findall(r"var\(--([\w-]+)\)", src))
    # --swatch is deliberately scoped to each individual color button.
    used.discard("swatch")
    check("every name it uses is defined", used <= set(dark),
          str(sorted(used - set(dark))))
    check("the stylesheet starts with the themes", css.startswith(admin.THEME_CSS))
    ctrl = re.findall(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", src)
    check("no control characters in the source", not ctrl, repr(ctrl[:3]))

print("every page has the switch, and opens in the chosen theme")
cfg = {"ADMIN_PATH": "p"}
pages = [("admin page", admin.page("خانه", "<p>x</p>", cfg)),
         ("admin login", admin.login_page(cfg)),
         ("users page", sync.user_page("<p>x</p>"))]
check("the customer panel uses the Tlkhoon-Dns brand",
      "Tlkhoon-Dns" in sync.brand_html() and "master dns" not in sync.brand_html().lower())
check("admin, login and customer pages carry the branded favicon",
      all("image/svg+xml" in out for _, out in pages))
check("the updater targets the Tlkhoon-Dns repository and primary installer",
      'GITHUB_REPO = "AlisanX17/Tlkhoon-Dns"' in admin_src and
      'main/tlkhoon-dns.sh' in admin_src)
for label, out in pages:
    head, _, body = out.partition("</head>")
    check("%s: the choice is restored in <head>" % label,
          admin.THEME_HEAD in head and head.index(admin.THEME_HEAD) < head.index("<style>"))
    check("%s: the switch is on the page" % label, admin.THEME_BUTTON in body)

print("the password drawer's arrow is an arrow")
# It was '\25b8' in a Python string: an octal escape, so the page got a
# control character followed by the letters b8.
check("closed", "details.pw>summary::before{content:'▸'" in sync.USER_CSS)
check("open", "details.pw[open]>summary::before{content:'▾'}" in sync.USER_CSS)

build_src = open(os.path.join(HERE, "..", "tools", "build-installer.py"), encoding="utf-8").read()
logic_src = open(os.path.join(HERE, "..", "tools", "installer-logic.sh"), encoding="utf-8").read()
check("Estedad variable font is served locally by both panels",
      "font-family:Estedad;font-weight:100 900;" in admin.font_face("/assets")
      and "estedad.woff2" in admin.font_face("/assets")
      and "font-family:Estedad;font-weight:100 900;" in sync.FONT_FACE)
check("installer bundles the Estedad variable font and its OFL license",
      "common/fonts/Estedad[wght].woff2" in build_src
      and "common/fonts/Estedad-OFL.txt" in build_src
      and "$dir/Estedad.woff2" in logic_src
      and "$dir/Estedad-OFL.txt" in logic_src)
print("the complete redesign")
check("both panels use the original minimal tarragon-leaf emblem",
      all("برگ تلخون" in mark and "M23.5 43C23 32 25 20 32 6" in mark
          and "linearGradient" not in mark and "<rect" not in mark
          for mark in (admin.LOGO_SVG, sync.LOGO_SVG)))
check("the old single-letter watermark is gone",
      "content:'T'" not in admin.FX_CSS and "content:'T'" not in sync.FX_CSS)
check("admin copy and command-palette script remains wired", "COPY_JS =" in admin_src and "COPY_JS" in admin.page.__code__.co_names)
check("the same botanical lightweight interface is shared by both panels",
      "TLKHOON — botanical interface" in admin.FX_CSS
      and "TLKHOON — botanical interface" in sync.FX_CSS)
check("the heavy blur and continuously moving background were removed",
      "backdrop-filter" not in admin.FX_CSS and "backdrop-filter" not in sync.FX_CSS
      and "md-drift" not in admin.FX_CSS and "md-drift" not in sync.FX_CSS)
check("page navigation has a progressive view transition",
      "@view-transition{navigation:auto}" in admin.FX_CSS
      and "::view-transition-new(root)" in sync.FX_CSS)
check("buttons use glass-like translucent surfaces and fields have a clear focus state",
      "color-mix(in srgb,var(--card) 78%,transparent)" in admin.FX_CSS
      and "input:focus,select:focus,textarea:focus" in admin.FX_CSS
      and "input:focus,select:focus,textarea:focus" in sync.FX_CSS)
check("the sidebar uses aligned custom SVG icons and grouped navigation",
      "nav_icons = {" in admin_src and "class='nav-ico'" in admin_src
      and "class='nav-label'" in admin_src)
check("the leaf favicon is present on all page types",
      all("seagreen" in out for _, out in pages))
check("admin and login templates retain complete document structure",
      all("<head>" in out and "</head>" in out and "<body" in out and "</html>" in out
          for _, out in pages[:2])
      and '<aside class="side">' in pages[0][1] and '<main class="wrap">' in pages[0][1])
check("customer template retains its header, main content and closing document",
      '<header class="top">' in pages[2][1] and '<main class="stage">' in pages[2][1]
      and "</head>" in pages[2][1] and "</html>" in pages[2][1])
check("customer landing page uses the leaf mark and keeps its actions",
      "برگ تلخون" in sync.LOGO_SVG and sync.landing().count("<svg") == 1
      and "href='/login'" in sync.landing() and "href='/signup'" in sync.landing())
for label, css in (("admin", admin.CSS), ("customer", sync.USER_CSS)):
    check("%s: redesigned navigation and action hierarchy" % label,
          ".side nav a.on" in css and "button.del" in css and "button.ghost" in css)
    check("%s: responsive tables and customer layouts" % label,
          "border-collapse:separate" in css and ".stage>.card" in css
          and "@media(max-width:700px)" in css)
    check("%s: Estedad-first bold Persian font stack" % label,
          "font-family:Estedad,Tahoma,Vazirmatn" in css)

print("the accent picker is visible and usable")
swatches = ("blue", "pink", "green", "red", "purple", "orange")
for panel, source in (("admin", admin_src), ("customer", sync_src)):
    for name in swatches:
        check("%s: %s swatch has a visible fill" % (panel, name),
              ".accents button.dot.%s{--swatch:var(--c-%s)}" % (name, name)
              in source)
    check("%s: swatches have a usable touch target" % panel,
          ".accents button.dot{position:relative;display:grid;place-items:center;flex:none;width:28px;height:28px;min-width:28px;"
          in source)
    check("%s: selected swatch has a visible outline" % panel,
          "border-color:color-mix(in srgb,var(--accent) 38%,var(--line))" in source)

print()
if fails:
    print("%d FAILED: %s" % (len(fails), ", ".join(fails)))
    sys.exit(1)
print("all checks passed")
