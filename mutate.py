import sys, subprocess, pathlib, os
# usage: mutate.py <repo> <label> <file> <old> <new>  (plants one bug, runs go test ./..., restores)
repo, label, f, old, new = sys.argv[1:6]
p = pathlib.Path(repo, f); src = p.read_text()
if src.count(old) != 1: print(f"{label}: SKIP (pattern count {src.count(old)})"); sys.exit()
p.write_text(src.replace(old, new))
env = dict(os.environ)
for l in pathlib.Path(repo, ".env.test").read_text().splitlines():
    if "=" in l: k, v = l.split("=", 1); env[k] = v
try:
    try:
        r = subprocess.run(["go","test","-count=1",os.environ.get("PKG","./...")], cwd=repo, env=env, capture_output=True, text=True, timeout=400)
    except subprocess.TimeoutExpired:
        print(f"{label}: CAUGHT (suite hung past 400 s)"); sys.exit()
    out = r.stdout + r.stderr
    fails = sorted({l.split()[2] for l in out.splitlines() if l.startswith("--- FAIL")})
    print(f"{label}: {'CAUGHT' if r.returncode else 'MISSED'} {fails if fails else out.strip().splitlines()[-3:] if r.returncode else ''}")
finally:
    p.write_text(src)
