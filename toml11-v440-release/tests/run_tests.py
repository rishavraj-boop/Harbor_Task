#!/usr/bin/env python3
"""Score an agent's toml11 tree against the hidden toml11 v4.4.0 public-API test suite.

usage: run_tests.py REPO TESTS LOGS
Replaces REPO/tests with the hidden copy, builds one executable per test_*.cpp against the agent's include/ (test cases that do not
compile against the agent's API are cut out, see cutcompile.py), runs every test case in a process of its own with doctest's JUnit
reporter and scores reward = mean over features of (fail-to-pass cases passing / total in that feature)
                              x fraction of pass-to-pass cases that still pass.
Test ids: "<test file>::<test case name>".
"""
import glob, json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cutcompile

repo, tests, logs = [os.path.abspath(a) for a in sys.argv[1:4]]
hid = os.path.join(tests, "hidden")
os.makedirs(logs, exist_ok=True)
NL = chr(10)
shutil.rmtree(os.path.join(repo, "tests"), ignore_errors=True)
shutil.copytree(os.path.join(hid, "test"), os.path.join(repo, "tests"))
tdir = os.path.join(repo, "tests")
# the executables get their main() from a shared object file
for f in glob.glob(os.path.join(tdir, "*.cpp")):
    s = open(f, encoding="utf-8", errors="replace").read()
    s = s.replace("#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN", "")
    open(f, "w", encoding="utf-8", newline="").write(s)
build = os.path.join(repo, "build")
shutil.rmtree(build, ignore_errors=True)
vt = os.path.join(repo, "_verify")
shutil.rmtree(vt, ignore_errors=True)
os.makedirs(vt)
shutil.copy(os.path.join(tests, "verify_cmake.txt"), os.path.join(vt, "CMakeLists.txt"))
shutil.copy(os.path.join(tests, "main_doctest.cpp"), os.path.join(vt, "main_doctest.cpp"))
shutil.copy(os.path.join(hid, "test", "doctest.h"), os.path.join(vt, "doctest.h"))


def fatal(msg):
    json.dump({"reward": 0.0, "error": msg}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)


cfg = ["cmake", "-S", vt, "-B", build, "-G", "Ninja", "-DT11_REPO=" + repo]
with open(os.path.join(logs, "configure.log"), "w") as fh:
    rc = subprocess.run(cfg, cwd=repo, stdout=fh, stderr=subprocess.STDOUT, timeout=900).returncode
if rc != 0:
    fatal("configure failed")

ok, removed, msg = cutcompile.cut_until_compiles(repo, build, tdir)
open(os.path.join(logs, "removed_tests.txt"), "w").write(NL.join(removed))
if not ok:
    fatal(msg)

jobs = []
for exe in sorted(glob.glob(os.path.join(build, "test_*"))):
    if not os.access(exe, os.X_OK) or os.path.isdir(exe):
        continue
    cnt = subprocess.run([exe, "--count"], cwd=tdir, capture_output=True, text=True, timeout=300).stdout
    m = re.search(r"filters:\s*(\d+)", cnt)
    for i in range(1, (int(m.group(1)) if m else 0) + 1):
        jobs.append((exe, i))


def run_case(job):
    exe, i = job
    xml = os.path.join(logs, "%s_%04d.xml" % (os.path.basename(exe), i))
    try:
        subprocess.run([exe, "-r=junit", "-o=" + xml, "--first=%d" % i, "--last=%d" % i], cwd=tdir, capture_output=True, timeout=180)
    except subprocess.TimeoutExpired:
        pass
    return job, xml


status = {}
with ThreadPoolExecutor(6) as ex:
    results = list(ex.map(run_case, jobs))
seen = {}
for (exe, i), xml in results:
    if not os.path.exists(xml):
        continue
    try:
        root = ET.parse(xml).getroot()
    except ET.ParseError:
        continue
    for tc in root.iter("testcase"):
        key = "%s::%s" % (os.path.basename(exe), tc.get("name", ""))
        k = seen.get(key, 0)
        seen[key] = k + 1
        if k:
            key = "%s#%d" % (key, k)
        bad = tc.find("failure") is not None or tc.find("error") is not None
        status[key] = "failed" if bad else "passed"
json.dump(status, open(os.path.join(logs, "status.json"), "w"))

ids_path = os.path.join(tests, "ids.json")
if not os.path.exists(ids_path):
    print("tests seen:", len(status), "passed:", sum(v == "passed" for v in status.values()))
    sys.exit(0)
ids = json.load(open(ids_path))


def frac(keys):
    return sum(status.get(k) == "passed" for k in keys) / len(keys) if keys else 1.0


feature_scores = {k: frac(v) for k, v in ids["features"].items()}
reg = frac(ids["p2p"])
reward = sum(feature_scores.values()) / len(feature_scores) * reg
res = {"reward": round(reward, 4), "features": {k: round(v, 3) for k, v in feature_scores.items()}, "regression": round(reg, 4)}
json.dump(res, open(os.path.join(logs, "score.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
