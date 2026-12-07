# Load proof code - directory edition

This is the load-proof check for the directory edition of The Faust Baseline plugin. Community plugins in the Claude directory cannot ship script files, so the check is carried here as text. It does the same work as `faust-open.py` in the full release: it hashes every file against the master manifest, computes the stack-order hashes and counts, draws spot values, prints a read-check, and pulls the live time.

To run it, copy everything between the two fence lines below, exactly, into a new file. The copied text must have sha256 `8e2d739811efe89ce618118f8bcbf6bb15a3180e18075e6ae7252461877e0fd8` and be 4656 bytes long, ending in a single newline. Check that before running it. Run it with Python, giving the path of this `references` folder as the only argument. Add `--key SEED` as two more arguments to reveal the read-check answers, only after the answers are on the page.

```python
import sys, os, json, hashlib, random, secrets, urllib.request
# Faust Baseline - directory-edition load proof. Usage: run with the references folder as the first argument.
# Add "--key SEED" to reveal the read-check answers for that seed, only after the answers are on the page.
A = sys.argv[1:]
KEY = None
if "--key" in A:
    i = A.index("--key"); KEY = A[i + 1]; del A[i:i + 2]
D = A[0] if A else "."
def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()
def load(n):
    with open(os.path.join(D, n), encoding="utf-8") as f:
        return json.load(f)
def pool():
    out = []
    for n in ("faust-baseline-core.json", "derfaust-codex-1.json"):
        for pr in load(n)["protocols"]:
            for k, r in enumerate(pr.get("rules", []) or [], 1):
                if isinstance(r, str):
                    out.append((pr["id"], k, r))
    return out
if KEY is not None:
    print("=== READ-CHECK KEY - seed " + KEY + " ===")
    for q, (pid, k, r) in enumerate(random.Random(KEY).sample(pool(), 3), 1):
        print("Q" + str(q) + ". " + pid + " rule " + str(k) + ":\n   " + r)
    sys.exit(0)
print("=== BLOCK ONE - LOAD PROOF (computed this run, directory edition) ===")
M = "faust-baseline-master-manifest.json"
mp = os.path.join(D, M)
if not os.path.exists(mp):
    print("LOAD FAILURE - manifest not found in " + D); sys.exit(1)
man = load(M)
print("manifest r" + str(man.get("manifest_revision")) + "  sha256 " + sha(mp) + "  " + str(os.path.getsize(mp)) + " bytes")
bad = False
for key, a in sorted(man["artifacts"].items(), key=lambda kv: kv[1]["load_order"]):
    p = os.path.join(D, a["filename"])
    if not os.path.exists(p):
        print(str(a["load_order"]) + ". " + a["filename"] + ": MISSING"); bad = True; continue
    h, b = sha(p), os.path.getsize(p)
    ok = h == a["sha256"] and b == a["bytes"]
    bad |= not ok
    print(str(a["load_order"]) + ". " + a["filename"] + "\n   sha256 " + h + "\n   " + str(b) + " bytes  -> " + ("MATCH" if ok else "MISMATCH vs manifest " + a["sha256"]))
for k, t in man.get("renderings", {}).items():
    p = os.path.join(D, t["filename"])
    if not os.path.exists(p):
        print(t["filename"] + ": MISSING"); bad = True; continue
    ok = sha(p) == t["sha256"]
    bad |= not ok
    print(t["filename"] + " sha256 " + sha(p) + " -> " + ("MATCH" if ok else "MISMATCH vs manifest"))
for k, t in man.get("tools", {}).items():
    print(t["filename"] + ": not shipped in the directory edition (scripts are not accepted from community publishers); its checks run in this code instead")
spots = []
for n in ("faust-baseline-core.json", "derfaust-codex-1.json"):
    d = load(n)
    ids = [i if isinstance(i, str) else i.get("id") for i in d["stack_order"]]
    print("\n" + n + "  edition r" + str(d.get("edition_revision")))
    print("   stack order (" + str(len(ids)) + "): " + ids[0] + " ... " + ids[-1])
    print("   stack-order hash " + hashlib.sha256(",".join(ids).encode()).hexdigest())
    print("   protocols in file " + str(len(d["protocols"])) + " / declared " + str(d.get("protocol_count")) + ("" if len(d["protocols"]) == d.get("protocol_count") else "  <- COUNT MISMATCH"))
    print("   still_undone items: " + str(len(d.get("still_undone", []))))
    if "firing_table" in d:
        ft = d["firing_table"]
        print("   firing table " + ft["id"] + ": " + str(len(ft["tiers"])) + " tiers, " + str(sum(len(t["rows"]) for t in ft["tiers"])) + " rows, status " + ft["status"])
    for pr in d["protocols"]:
        for k, r in enumerate(pr.get("rules", []) or [], 1):
            if isinstance(r, str):
                spots.append((pr["id"], k, r))
print("\nSpot values (random draw this run):")
for pid, k, r in random.sample(spots, 2):
    print("   " + pid + " rule " + str(k) + ": " + r[:110] + ("..." if len(r) > 110 else ""))
seed = secrets.token_hex(4)
print("\nREAD-CHECK (seed " + seed + ") - answer each in substance from the file BEFORE running the key:")
for q, (pid, k, r) in enumerate(random.Random(seed).sample(pool(), 3), 1):
    print("   Q" + str(q) + ". What does " + pid + " rule " + str(k) + " require?")
try:
    with urllib.request.urlopen("https://timeapi.io/api/time/current/zone?timeZone=America/New_York", timeout=10) as r:
        t = json.load(r)
    print("\nLive time: " + t["dayOfWeek"] + " " + t["date"] + " " + t["time"] + " America/New_York (source: timeapi.io)")
except Exception as e:
    print("\nLive time: UNAVAILABLE (" + str(e) + ") - name the gap, do not substitute a recalled time")
print("\nRESULT: " + ("LOAD FAILURE - report before proceeding" if bad else "all artifacts match manifest"))
```
