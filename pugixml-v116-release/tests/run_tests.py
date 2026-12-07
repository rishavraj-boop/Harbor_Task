#!/usr/bin/env python3
"""Score an agent's pugixml tree against the hidden pugixml 1.16 test suite.

usage: run_tests.py REPO TESTS LOGS
Copies the hidden tests/ directory into REPO, compiles src/pugixml.cpp and every test source with g++ -std=c++17, cutting out the
TEST blocks that do not compile against the agent's headers, links one test executable and runs each test in a process of its own
(from REPO, test data is read from tests/data), then scores
reward = mean over features of (fail-to-pass tests passing / total in that feature)
         x fraction of pass-to-pass tests that still pass.
A tree whose pugixml.cpp does not compile scores 0. Test id: the name of the TEST in the sources.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

repo, tests, logs = [os.path.abspath(a) for a in sys.argv[1:4]]
hid = os.path.join(tests, "hidden", "tests")
os.makedirs(logs, exist_ok=True)
NL = chr(10)
work = tempfile.mkdtemp(prefix="px-")

shutil.rmtree(os.path.join(repo, "tests"), ignore_errors=True)
shutil.copytree(hid, os.path.join(repo, "tests"))
CXX = ["g++", "-std=c++17", "-O1", "-w", "-I", os.path.join(repo, "src")]
removed = []


def fatal(msg):
    json.dump({"reward": 0.0, "error": msg}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)


def compile_one(src, obj, log):
    p = subprocess.run(CXX + ["-c", src, "-o", obj], cwd=repo, capture_output=True, text=True, timeout=1500)
    open(os.path.join(logs, log), "w").write(p.stdout + p.stderr)
    return p


p = compile_one(os.path.join(repo, "src", "pugixml.cpp"), os.path.join(work, "pugixml.o"), "build-lib.log")
if p.returncode != 0:
    fatal("src/pugixml.cpp does not compile")

HDR = re.compile(r"^(TEST|TEST_XML|TEST_XML_FLAGS|TEST_FIXTURE)\(")
ERR = re.compile(r"^(\S+?):(\d+):(\d+): (?:fatal )?error")
REQ = re.compile(r"^(\S+?):(\d+):(\d+):\s+(?:required from|in expansion of|in instantiation)")


def cut_file(path, lines_with_errors):
    lines = open(path, encoding="utf-8", errors="replace").read().split(NL)
    drop = set()
    for ln in lines_with_errors:
        i = ln - 1
        k = i
        while k >= 0 and not HDR.match(lines[k]):
            if k < i and lines[k] == "}":
                k = -1
                break
            k -= 1
        if k < 0:
            return False
        e = k
        while e < len(lines) and lines[e] != "}":
            e += 1
        drop.update(range(k, e + 1))
    open(path, "w", encoding="utf-8", newline="").write(NL.join(l for i, l in enumerate(lines) if i not in drop))
    return True


sources = sorted(f for f in os.listdir(os.path.join(repo, "tests")) if f.endswith(".cpp")
                 and not f.startswith(("fuzz_", "test_header_", "autotest")))
objs = [os.path.join(work, "pugixml.o")]
tdir = os.path.join(repo, "tests") + os.sep


def build_test_source(name):
    path = os.path.join(repo, "tests", name)
    obj = os.path.join(work, name + ".o")
    for _ in range(60):
        p = compile_one(path, obj, "build-%s.log" % name)
        if p.returncode == 0:
            return obj
        out = (p.stdout + p.stderr).split(NL)
        errs = []
        last_req = None
        for line in out:
            m = REQ.match(line)
            if m and os.path.abspath(os.path.join(repo, m.group(1))).startswith(tdir) and m.group(1).endswith(".cpp"):
                last_req = (m.group(1), int(m.group(2)))
            m = ERR.match(line)
            if not m:
                continue
            f, ln = m.group(1), int(m.group(2))
            fa = os.path.abspath(os.path.join(repo, f))
            if fa == os.path.abspath(path):
                errs.append(ln)
            elif last_req and os.path.abspath(os.path.join(repo, last_req[0])) == os.path.abspath(path):
                errs.append(last_req[1])
            elif fa.startswith(os.path.join(repo, "src") + os.sep):
                errs.append(None)
            else:
                errs.append(-1)
        if not errs or None in errs or -1 in errs or not cut_file(path, sorted(set(errs))):
            removed.append("%s (whole file)" % name)
            return None
        removed.append("%s (cut)" % name)
    return None


with ThreadPoolExecutor(4) as ex:
    for name, obj in zip(sources, ex.map(build_test_source, sources)):
        if obj:
            objs.append(obj)
open(os.path.join(logs, "removed_tests.txt"), "w").write(NL.join(removed))
exe = os.path.join(work, "w0", "pugitests")
os.makedirs(os.path.dirname(exe))
p = subprocess.run(["g++", "-o", exe] + objs, cwd=repo, capture_output=True, text=True, timeout=900)
open(os.path.join(logs, "link.log"), "w").write(p.stdout + p.stderr)
if p.returncode != 0:
    fatal("tests do not link")

names = subprocess.run([exe, "--list"], cwd=repo, capture_output=True, text=True, timeout=120).stdout.split(NL)
names = [n for n in names if n.strip()]
nworkers = 6
exes = []
for k in range(nworkers):
    d = os.path.join(work, "w%d" % k)
    os.makedirs(d, exist_ok=True)
    e = os.path.join(d, "pugitests")
    if e != exe:
        shutil.copy(exe, e)
    exes.append(e)


def run_one(args):
    i, name = args
    try:
        p = subprocess.run([exes[i % nworkers], name], cwd=repo, capture_output=True, text=True, timeout=300)
        return name, "passed" if p.returncode == 0 else "failed"
    except subprocess.TimeoutExpired:
        return name, "failed"


status = {}
with ThreadPoolExecutor(nworkers) as ex:
    for name, st in ex.map(run_one, list(enumerate(names))):
        status[name] = st
json.dump(status, open(os.path.join(logs, "status.json"), "w"))

ids_path = os.path.join(tests, "ids.json")
if not os.path.exists(ids_path):
    print("tests:", len(status), "passed:", sum(v == "passed" for v in status.values()))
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
