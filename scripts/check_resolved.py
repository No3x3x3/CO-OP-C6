#!/usr/bin/env python3
"""Verify every CONFIG_ in sdkconfig.defaults + boards/<p>.defaults survived Kconfig resolution."""
import sys, re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
prof = sys.argv[1]
cfg = {}
for l in (root/"build_c6"/prof/"sdkconfig").read_text().splitlines():
    m = re.match(r'(CONFIG_\w+)=(.*)', l)
    if m: cfg[m[1]] = m[2]
    m = re.match(r'# (CONFIG_\w+) is not set', l)
    if m: cfg[m[1]] = 'n'
bad = 0
for f in (root/"sdkconfig.defaults", root/"boards"/f"{prof}.defaults"):
    for l in f.read_text().splitlines():
        m = re.match(r'(CONFIG_\w+)=(.*)', l.strip())
        if not m: continue
        k, v = m.groups()
        got = cfg.get(k, 'n' if v == 'n' else None)
        if got != v:
            print(f"MISMATCH {f.name}: {k} wanted {v} got {got}"); bad += 1
print(prof, "OK" if not bad else f"{bad} mismatches")
sys.exit(bad > 0)
