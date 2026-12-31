#!/usr/bin/env python3
"""Regression test for admin globals/helpers in the source and generated installer."""
import importlib.machinery
import importlib.util
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []

def check(label, condition):
    print(("  ok   " if condition else "  FAIL ") + label)
    if not condition:
        fails.append(label)

def load_namespace(path, name):
    # the template has no .py suffix, so the loader has to be named
    loader = importlib.machinery.SourceFileLoader(name, path)
    spec = importlib.util.spec_from_loader(name, loader)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return vars(module)

def verify(ns, where):
    check(where + ": ATTEMPTS initialized", isinstance(ns.get("ATTEMPTS"), dict))
    check(where + ": HTTP default ports present",
          ns.get("DEFAULT_PORTS") == {"http": 80, "https": 443})
    csp = ns.get("ADMIN_CSP", "")
    check(where + ": strict content security policy",
          "default-src 'none'" in csp and "frame-ancestors 'none'" in csp
          and "form-action 'self'" in csp)
    bar = ns.get("bar")
    rendered = bar(75, 100) if callable(bar) else ""
    check(where + ": usage bar helper renders percentage and bar",
          "75%" in rendered and "class='bar'" in rendered)
    check(where + ": zero total is handled",
          callable(bar) and "muted" in bar(0, 0))

template = os.path.join(ROOT, "templates", "smartdns-admin")
verify(load_namespace(template, "admin_template_test"), "template")

installer = os.path.join(ROOT, "tlkhoon-dns.sh")
with open(installer, encoding="utf-8") as fh:
    source = fh.read()
match = re.search(r"(?ms)^#__BEGIN_ADMIN__\n(.*?)^#__END_ADMIN__$", source)
if not match:
    raise SystemExit("admin payload markers are missing from tlkhoon-dns.sh")
payload = "\n".join(line[1:] if line.startswith("#") else line
                     for line in match.group(1).splitlines())
namespace = {"__name__": "admin_payload_test"}
exec(compile(payload, installer + ":ADMIN", "exec"), namespace)
verify(namespace, "generated installer payload")

if fails:
    print("\n%d FAILED: %s" % (len(fails), ", ".join(fails)))
    sys.exit(1)
print("\nall admin definition checks passed")
