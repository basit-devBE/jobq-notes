import sys, subprocess, pathlib, os
# usage: crash-mutate.py <repo> <label> <seed> (<file> <old> <new>)+ : plant all edits, build crashtest, run 30 s, restore
repo, label, seed = sys.argv[1:4]; edits = sys.argv[4:]
env = dict(os.environ)
for l in pathlib.Path(repo, ".env.test").read_text().splitlines():
    if "=" in l: k, v = l.split("=", 1); env[k] = v
saved = {}
try:
    for i in range(0, len(edits), 3):
        f, old, new = edits[i:i+3]; p = pathlib.Path(repo, f)
        src = saved.setdefault(p, p.read_text()) if p not in saved else p.read_text()
        cur = p.read_text()
        if cur.count(old) != 1: print(f"{label}: SKIP ({f} pattern count {cur.count(old)})"); sys.exit()
        p.write_text(cur.replace(old, new))
    b = pathlib.Path(repo, "..", f"ct-{label}").resolve()
    r = subprocess.run(["go","build","-o",str(b),"./cmd/crashtest"], cwd=repo, env=env, capture_output=True, text=True)
    if r.returncode: print(f"{label}: BUILD FAIL {r.stderr[-300:]}"); sys.exit()
    r = subprocess.run([str(b),"run","--database-url",env["JOBQ_TEST_DATABASE_URL"],"--seed",seed,"--duration","30s","--workers","6","--jobs","3000"], cwd=repo, env=env, capture_output=True, text=True, timeout=400)
    out = (r.stdout + r.stderr).splitlines()
    fails = [l.strip()[:140] for l in out if "FAIL" in l] or [l.strip()[:160] for l in out[-3:]]
    print(f"{label}: {'CAUGHT' if r.returncode else 'MISSED'} {fails[:3]}")
finally:
    for p, s in saved.items(): p.write_text(s)
