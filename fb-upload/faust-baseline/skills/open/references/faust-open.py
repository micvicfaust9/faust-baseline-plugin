#!/usr/bin/env python3
"""The Faust Baseline - session open load proof, one pass.
Computes everything fresh from the files on disk. Recites nothing.
Usage: python3 faust-open.py [folder]            (default: the folder this script sits in)
       python3 faust-open.py [folder] --key SEED (reveal the read-check answers for that seed)
Read-check: the open prints three questions drawn from the rule text. The AI answers them on the
page from what it read, BEFORE running --key. The key is shown only after. Peeking first is a
violation the operator can see in the transcript order; the script cannot prevent it.
"""
import sys, os, json, hashlib, random, urllib.request, secrets

ARGS = [a for a in sys.argv[1:]]
KEY = None
if "--key" in ARGS:
    i = ARGS.index("--key"); KEY = ARGS[i + 1]; del ARGS[i:i + 2]
DIR = ARGS[0] if ARGS else os.path.dirname(os.path.abspath(__file__))
MANIFEST = "faust-baseline-master-manifest.json"

def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()

def load(name):
    with open(os.path.join(DIR, name), encoding="utf-8") as fh:
        return json.load(fh)

def rule_pool():
    pool = []
    for name in ("faust-baseline-core.json", "derfaust-codex-1.json"):
        p = os.path.join(DIR, name)
        if not os.path.exists(p):
            continue
        for pr in load(name)["protocols"]:
            for n, r in enumerate(pr.get("rules", []) or [], 1):
                if isinstance(r, str):
                    pool.append((pr["id"], n, r))
    return pool

if KEY is not None:
    picks = random.Random(KEY).sample(rule_pool(), 3)
    print(f"=== READ-CHECK KEY - seed {KEY} ===")
    for k, (pid, n, r) in enumerate(picks, 1):
        print(f"Q{k}. {pid} rule {n}:\n   {r}")
    sys.exit(0)

print("=== BLOCK ONE - LOAD PROOF (computed this run) ===")

# 1. Hash and byte-check every artifact against the manifest
mpath = os.path.join(DIR, MANIFEST)
if not os.path.exists(mpath):
    print("LOAD FAILURE - manifest not found in", DIR); sys.exit(1)
man = load(MANIFEST)
print(f"manifest r{man.get('manifest_revision')}  sha256 {sha(mpath)}  {os.path.getsize(mpath)} bytes")
failed = False
for key, a in sorted(man["artifacts"].items(), key=lambda kv: kv[1]["load_order"]):
    p = os.path.join(DIR, a["filename"])
    if not os.path.exists(p):
        print(f"{a['load_order']}. {a['filename']}: MISSING"); failed = True; continue
    h, b = sha(p), os.path.getsize(p)
    ok = (h == a["sha256"] and b == a["bytes"])
    failed |= not ok
    print(f"{a['load_order']}. {a['filename']}\n   sha256 {h}\n   {b} bytes  -> {'MATCH' if ok else 'MISMATCH vs manifest ' + a['sha256'][:12] + ' / ' + str(a['bytes'])}")

# 1b. This script's own hash against the manifest. A swapped script can still lie;
#     the manifest hash lets a person check it by hand with sha256sum.
tool = man.get("tools", {}).get("open_script")
me = os.path.abspath(__file__)
if tool:
    ok = (sha(me) == tool["sha256"])
    print(f"open script sha256 {sha(me)} -> {'MATCH' if ok else 'MISMATCH vs manifest'}")
    failed |= not ok

# 1c. Every other tool and rendering the manifest lists (added at manifest r10).
for grp in ("tools", "renderings"):
    for k, t in man.get(grp, {}).items():
        if k == "open_script":
            continue
        p = os.path.join(DIR, t["filename"])
        if not os.path.exists(p):
            print(f"{t['filename']}: MISSING"); failed = True; continue
        ok = (sha(p) == t["sha256"])
        failed |= not ok
        print(f"{t['filename']} sha256 {sha(p)} -> {'MATCH' if ok else 'MISMATCH vs manifest'}")

# 2. Stack-order hashes and counts, derived from the files' own bytes
spot_pool = []
for name in ("faust-baseline-core.json", "derfaust-codex-1.json"):
    if not os.path.exists(os.path.join(DIR, name)):
        continue
    d = load(name)
    ids = [i if isinstance(i, str) else i.get("id") for i in d["stack_order"]]
    j = ",".join(ids)
    actual = len(d["protocols"])
    print(f"\n{name}  edition r{d.get('edition_revision')}")
    print(f"   stack order ({len(ids)}): {ids[0]} ... {ids[-1]}")
    print(f"   stack-order hash {hashlib.sha256(j.encode()).hexdigest()}")
    print(f"   protocols in file {actual} / declared {d.get('protocol_count')}"
          + ("" if actual == d.get("protocol_count") else "  <- COUNT MISMATCH"))
    print(f"   still_undone items: {len(d.get('still_undone', []))}")
    if "firing_table" in d:
        ft = d["firing_table"]
        print(f"   firing table {ft['id']}: {len(ft['tiers'])} tiers, {sum(len(t['rows']) for t in ft['tiers'])} rows, status {ft['status']}")
    for p in d["protocols"]:
        for n, r in enumerate(p.get("rules", []) or [], 1):
            if isinstance(r, str):
                spot_pool.append((name, p["id"], n, r))

# 3. Two spot values, drawn at random so they change session to session
print("\nSpot values (random draw this run):")
for fname, pid, n, r in random.sample(spot_pool, min(2, len(spot_pool))):
    print(f"   {pid} rule {n}: {r[:110]}{'...' if len(r) > 110 else ''}")

# 3b. Read-check: three questions, answers withheld until --key
seed = secrets.token_hex(4)
picks = random.Random(seed).sample(rule_pool(), 3)
print(f"\nREAD-CHECK (seed {seed}) - answer each in substance from the file BEFORE running --key {seed}:")
for k, (pid, n, r) in enumerate(picks, 1):
    print(f"   Q{k}. What does {pid} rule {n} require?")

# 4. Live time
try:
    with urllib.request.urlopen(
        "https://timeapi.io/api/time/current/zone?timeZone=America/New_York", timeout=10) as r:
        t = json.load(r)
    print(f"\nLive time: {t['dayOfWeek']} {t['date']} {t['time']} America/New_York (source: timeapi.io)")
except Exception as e:
    print(f"\nLive time: UNAVAILABLE ({e}) - name the gap, do not substitute a recalled time")

print("\nRESULT:", "LOAD FAILURE - report before proceeding" if failed else "all artifacts match manifest")
