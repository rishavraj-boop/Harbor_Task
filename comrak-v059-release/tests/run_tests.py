#!/usr/bin/env python3
"""Score an agent's comrak tree against the hidden comrak 0.59.0 unit tests.

usage: run_tests.py REPO TESTS LOGS
Replaces REPO/src/tests.rs and REPO/src/tests/ with the hidden copy and the [dev-dependencies] section of Cargo.toml with the
one of 0.59.0, builds the crate's test executable offline with the default features (test functions that do not compile against
the agent's API are cut out, see cutcompile.py), runs every test function in a process of its own and scores
reward = mean over features of (fail-to-pass cases passing / total in that feature)
         x fraction of pass-to-pass cases that still pass.
A case is a libtest function "lib::<test path>". A crate that does not compile scores 0.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cutcompile

repo, tests, logs = [os.path.abspath(a) for a in sys.argv[1:4]]
hid = os.path.join(tests, "hidden", "src")
os.makedirs(logs, exist_ok=True)
NL = chr(10)
FEATURES = cutcompile.FEATURES

shutil.rmtree(os.path.join(repo, "src", "tests"), ignore_errors=True)
shutil.copytree(os.path.join(hid, "tests"), os.path.join(repo, "src", "tests"))
shutil.copyfile(os.path.join(hid, "tests.rs"), os.path.join(repo, "src", "tests.rs"))
lock = os.path.join(repo, "Cargo.lock")
if os.path.exists(lock):
    os.remove(lock)
env = dict(os.environ, CARGO_NET_OFFLINE="true", CARGO_TARGET_DIR=tempfile.mkdtemp(prefix="cargo-target-"))


def fatal(msg):
    json.dump({"reward": 0.0, "error": msg}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)


# dev-dependencies of 0.59.0
cargo = os.path.join(repo, "Cargo.toml")
ctext = open(cargo, encoding="utf-8").read()
dev = open(os.path.join(tests, "dev-dependencies.toml"), encoding="utf-8").read()
if re.search(r"(?m)^\[dev-dependencies\]", ctext):
    ctext = re.sub(r"(?ms)^\[dev-dependencies\].*?(?=^\[|\Z)", lambda m: dev + NL, ctext, count=1)
else:
    ctext += NL + dev + NL
open(cargo, "w", encoding="utf-8", newline="").write(ctext)

lib = subprocess.run(["cargo", "build", "--offline", "--lib"] + FEATURES, cwd=repo, capture_output=True, text=True, env=env, timeout=3000)
open(os.path.join(logs, "build-lib.log"), "w").write(lib.stdout + lib.stderr)
if lib.returncode != 0:
    fatal("library does not compile")

ok, removed, msg = cutcompile.cut_until_compiles(repo, ["--lib"], env)
open(os.path.join(logs, "removed_tests.txt"), "w").write(NL.join(removed))
if not ok:
    fatal(msg)

build = subprocess.run(["cargo", "test", "--offline", "--no-run", "--message-format=json", "--lib"] + FEATURES, cwd=repo,
                       capture_output=True, text=True, env=env, timeout=3000)
exe = None
for line in build.stdout.splitlines():
    try:
        mm = json.loads(line)
    except ValueError:
        continue
    if mm.get("reason") == "compiler-artifact" and mm.get("executable") and mm.get("profile", {}).get("test") \
            and mm["target"]["kind"] == ["lib"]:
        exe = mm["executable"]
if not exe:
    fatal("no test executable")

out = subprocess.run([exe, "--list", "--format", "terse"], cwd=repo, capture_output=True, text=True, env=env, timeout=300).stdout
names = [l[:-len(": test")] for l in out.splitlines() if l.endswith(": test")]


def run_one(name):
    try:
        p = subprocess.run([exe, "--exact", name, "--test-threads", "1"], cwd=repo, capture_output=True, text=True, env=env, timeout=240)
        res = "passed" if p.returncode == 0 and re.search(r"test result: ok. 1 passed", p.stdout) else "failed"
    except subprocess.TimeoutExpired:
        res = "failed"
    return "lib::%s" % name, res


status = {}
with ThreadPoolExecutor(6) as ex:
    for k, v in ex.map(run_one, names):
        status[k] = v
json.dump(status, open(os.path.join(logs, "status.json"), "w"))

ids_path = os.path.join(tests, "ids.json")
if not os.path.exists(ids_path):
    print("cases:", len(status), "passed:", sum(v == "passed" for v in status.values()))
    sys.exit(0)
ids = json.load(open(ids_path))


def frac(keys):
    return sum(status.get(k) == "passed" for k in keys) / len(keys) if keys else 0.0


feature_scores = {k: frac(v) for k, v in ids["features"].items()}
reg = frac(ids["p2p"])
reward = sum(feature_scores.values()) / len(feature_scores) * reg
res = {"reward": round(reward, 4), "features": {k: round(v, 3) for k, v in feature_scores.items()}, "regression": round(reg, 4)}
json.dump(res, open(os.path.join(logs, "score.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
