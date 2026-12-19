#!/usr/bin/env python3
"""The games an online customer is on - an option, off until the operator turns it on.

What has to hold: with the setting off, nothing about what a customer is using is kept; on, a
report that carries more than a trickle for a game's group marks that group as in use, now; the
generic buckets (_http, _dns) are never kept; a row older than an hour is pruned; the admin's
"online now" list gains a games column only while the setting is on and only for the owner, names
a group one game needs by that game and a shared group by what it is.
"""
import importlib.machinery
import importlib.util
import os
import sys
import tempfile
from datetime import datetime, timedelta, timezone

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
fails = []


def check(label, cond, detail=""):
    print(("  ok   " if cond else "  FAIL ") + label + ((" - " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def load(path, mod):
    spec = importlib.util.spec_from_loader(
        mod, importlib.machinery.SourceFileLoader(mod, os.path.join(HERE, "..", path)))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


panel = load("templates/smartdns-panel", "panel")
admin = load("templates/smartdns-admin", "admin")
admin.log = panel.log = lambda *a: None

tmp = tempfile.mkdtemp()
db = os.path.join(tmp, "panel.db")
store = panel.Store(db)
admin.DB = db
admin.CFG = {"ADMIN_PATH": "p"}
admin.STORE = admin.Store(db)

CATALOGUE = [
    {"key": "steam", "label": "Steam", "groups": [{"key": "main", "label": "همه", "domains": ["steampowered.com"]}]},
    {"key": "fps", "label": "FPS", "groups": [{"key": "cs", "label": "CS", "domains": ["cs-host.example"]}]},
    {"key": "blizzard", "label": "Blizzard", "groups": [{"key": "main", "label": "همه", "domains": ["battle.example"]}]},
]
GAMES = [
    {"key": "steam", "name": "Steam", "kind": "platform", "needs": ["steam/main"]},
    {"key": "cs2", "name": "Counter-Strike 2", "needs": ["fps/cs"]},
    {"key": "cod", "name": "Call of Duty", "needs": ["blizzard/main"]},
    {"key": "ow", "name": "Overwatch", "needs": ["blizzard/main"]},
]
admin.catalogue_now = lambda: CATALOGUE
admin.GAMES = GAMES
admin.custom_groups = lambda: []
admin.seller = lambda: None

store.run("INSERT INTO users (username, created_at, status) VALUES ('ali', ?, 'active')", (panel.now(),))
uid = store.one("SELECT id FROM users WHERE username = 'ali'")["id"]
store.run("INSERT INTO ips (user_id, ip, added_at) VALUES (?, '192.0.2.10', ?)", (uid, panel.now()))
store.run("UPDATE users SET last_seen = ?, last_server = '198.51.100.1' WHERE id = ?", (panel.now(), uid))

REPORT = {"192.0.2.10": {"steampowered.com": 90000, "cs-host.example": 50000, "battle.example": 40000,
                         "cdn.unknown.example": 99000}}


def recent():
    return {r["service"] for r in store.q("SELECT service FROM usage_recent")}


print("off: nothing is kept")
panel.record_services(store, REPORT, CATALOGUE)
check("no row while the setting is off", not recent())
check("usage per service is still counted", store.one("SELECT COUNT(*) c FROM usage_service")["c"] > 0)

print("on: the groups in use are kept")
store.run("INSERT INTO settings (key, value) VALUES ('online_games', '1')")
panel.record_services(store, REPORT, CATALOGUE)
got = recent()
check("steam, cs and blizzard groups kept", {"steam/main", "fps/cs", "blizzard/main"} <= got, str(got))
check("generic buckets never kept", not any(k.startswith("_") for k in got), str(got))
store.run("DELETE FROM usage_recent")
panel.record_services(store, {"192.0.2.10": {"steampowered.com": 100}}, CATALOGUE)
check("a trickle is not 'in use'", not recent())

print("pruning")
panel.record_services(store, REPORT, CATALOGUE)
old = (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat(timespec="seconds")
store.run("UPDATE usage_recent SET last_at = ? WHERE service = 'steam/main'", (old,))
panel.prune_usage(store)
check("a row older than an hour is dropped", "steam/main" not in recent() and "fps/cs" in recent(), str(recent()))

print("the admin's online list")
panel.record_services(store, REPORT, CATALOGUE)
rows = admin.online_rows()
check("the customer is online", len(rows) == 1)
g = admin.recent_games([uid])[uid]
names = {n for n, _ in g}
check("a game one entry needs is named by the game", "Counter-Strike 2" in names, str(g))
check("a platform is named by the platform", "Steam" in names, str(g))
check("a group several games share is named by what it is, flagged shared",
      any(n == "Blizzard" and shared for n, shared in g), str(g))
card = admin.online_card("p", rows)
check("games column shown while on", "<th>بازی‌ها</th>" in card and "Counter-Strike 2" in card)
admin.seller = lambda: {"id": 1}
check("never shown to a seller", "<th>بازی‌ها</th>" not in admin.online_card("p", rows))
admin.seller = lambda: None
store.run("UPDATE settings SET value = '0' WHERE key = 'online_games'")
card = admin.online_card("p", rows)
check("not shown while off", "<th>بازی‌ها</th>" not in card and "Counter-Strike 2" not in card)
check("recent_games is empty while off", admin.recent_games([uid]) == {})

print()
print("FAILED: %d" % len(fails) if fails else "all ok")
sys.exit(1 if fails else 0)
