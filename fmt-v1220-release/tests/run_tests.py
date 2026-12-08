#!/usr/bin/env python3
"""Score an agent's {fmt} tree against the hidden fmt 12.2.0 unit tests.

usage: run_tests.py REPO TESTS LOGS
Copies the hidden test/ directory into REPO, compiles src/format.cc, src/os.cc, googletest and every unit-test source with
g++ -std=c++20, cutting out the test blocks and top-level items that do not compile against the agent's headers, links one
executable per test source and runs every gtest test case in a process of its own, then scores
reward = mean over features of (fail-to-pass tests passing / total in that feature)
         x fraction of pass-to-pass tests that still pass.
A tree whose library sources do not compile scores 0. Test id: "<file>::<Suite.Name>".
"""
import json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

repo, tests, logs = [os.path.abspath(a) for a in sys.argv[1:4]]
hid = os.path.join(tests, "hidden", "test")
os.makedirs(logs, exist_ok=True)
NL = chr(10)
work = tempfile.mkdtemp(prefix="fmt-")

shutil.rmtree(os.path.join(repo, "test"), ignore_errors=True)
shutil.copytree(hid, os.path.join(repo, "test"))
inc = os.path.join(repo, "include")
CXX = ["g++", "-std=c++20", "-O0", "-w", "-I", inc, "-I", os.path.join(repo, "test"), "-I", os.path.join(repo, "test", "gtest")]
removed = []


def fatal(msg):
    json.dump({"reward": 0.0, "error": msg}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)


def compile_one(src, obj, log, extra=()):
    p = subprocess.run(CXX + list(extra) + ["-c", src, "-o", obj], cwd=repo, capture_output=True, encoding="utf-8", errors="replace", timeout=1700)
    open(os.path.join(logs, log), "w").write(p.stdout + p.stderr)
    return p


# ---- the library -------------------------------------------------------------------------------------------------------
libobjs = []
for name in ("src/format.cc", "src/os.cc"):
    obj = os.path.join(work, os.path.basename(name) + ".o")
    p = compile_one(os.path.join(repo, name), obj, "build-%s.log" % os.path.basename(name))
    if p.returncode != 0:
        fatal("library source does not compile: " + name)
    libobjs.append(obj)

# ---- shared test support: googletest and the test main --------------------------------------------------------------------
supports = [("test/gtest/gmock-gtest-all.cc", ["-I", os.path.join(repo, "test", "gtest", "gmock"), "-I", os.path.join(repo, "test", "gtest", "gtest")]),
            ("test/test-main.cc", []), ("test/gtest-extra.cc", []), ("test/util.cc", [])]
supobjs = []


def build_support(item):
    name, extra = item
    obj = os.path.join(work, os.path.basename(name) + ".o")
    p = compile_one(os.path.join(repo, name), obj, "build-%s.log" % os.path.basename(name), extra)
    return obj if p.returncode == 0 else None


with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(build_support, supports))
if any(r is None for r in res):
    fatal("test support does not compile against the library")
supobjs = res

# ---- unit-test sources ------------------------------------------------------------------------------------------------
HDR = re.compile(r"^(TEST|TEST_F|TEST_P|TYPED_TEST|TYPED_TEST_P)\(")
ERR = re.compile(r"^(\S+?):(\d+):(\d+): (?:fatal )?error")


def chunk_of(lines, i):
    """(start, end_exclusive) of the top-level item that holds line i (attributes/comments above it included)."""
    s = i
    while s > 0 and not (lines[s] and not lines[s][0].isspace() and not lines[s].startswith(("}", ")", "]", "//", "#"))):
        s -= 1
    while s > 0 and re.match(r"(//|\[\[|template\s*<)", lines[s - 1]):
        s -= 1
    e = i + 1
    while e < len(lines):
        if lines[e] and not lines[e][0].isspace() and not lines[e].startswith(("}", ")", "]", "//", "#")):
            break
        e += 1
    return s, e


def cut_file(path, errlines):
    lines = open(path, encoding="utf-8", errors="replace").read().split(NL)
    drop = set()
    for ln in errlines:
        i = ln - 1
        if i >= len(lines):
            continue
        k = i
        while k >= 0 and not HDR.match(lines[k]):
            if k < i and lines[k] == "}":
                k = -1
                break
            k -= 1
        if k >= 0:
            e = k
            while e < len(lines) and lines[e] != "}":
                e += 1
            drop.update(range(k, e + 1))
        else:
            s, e = chunk_of(lines, i)
            if lines[s].startswith("#") or s == e - 1 and not lines[s].strip():
                drop.add(i)
            else:
                drop.update(range(s, e))
    for ix in range(len(lines)):
        if ix in drop and lines[ix].startswith("#"):
            drop.discard(ix)
    open(path, "w", encoding="utf-8", newline="").write(NL.join("" if i in drop else l for i, l in enumerate(lines)))
    return bool(drop)


sources = sorted(f for f in os.listdir(os.path.join(repo, "test")) if f.endswith("-test.cc")
                 and f not in ("module-test.cc", "header-only-test.cc", "noexception-test.cc", "perf-sanity.cc", "format-impl-test.cc", "posix-mock-test.cc"))
tdir = os.path.join(repo, "test") + os.sep


def build_test(name):
    path = os.path.join(repo, "test", name)
    obj = os.path.join(work, name + ".o")
    for rnd in range(80):
        p = compile_one(path, obj, "build-%s.log" % name)
        if p.returncode == 0:
            return obj
        out = (p.stdout + p.stderr).split(NL)
        errs = []
        last_req = None
        header_err = None
        for line in out:
            m = re.match(r"^(\S+?):(\d+):(\d+):\s+(?:required from|in expansion of macro|in instantiation)", line)
            if m and os.path.abspath(os.path.join(repo, m.group(1))) == os.path.abspath(path):
                last_req = int(m.group(2))
            m = ERR.match(line)
            if not m:
                continue
            fa = os.path.abspath(os.path.join(repo, m.group(1)))
            if fa == os.path.abspath(path):
                errs.append(int(m.group(2)))
            elif last_req is not None and not fa.startswith(os.path.join(repo, "src")):
                errs.append(last_req)
            elif fa.startswith(inc + os.sep) or fa.startswith(os.path.join(repo, "src")):
                if last_req is not None:
                    errs.append(last_req)
                else:
                    header_err = os.path.relpath(fa, repo)
            else:
                errs.append(-1)
        errs = sorted({e for e in errs if e > 0})
        if not errs and header_err:
            removed.append("%s (error in %s)" % (name, header_err))
            return None
        if not errs or not cut_file(path, errs):
            removed.append("%s (could not cut)" % name)
            return None
        removed.append("%s round %d" % (name, rnd))
    return None


with ThreadPoolExecutor(4) as ex:
    built = list(ex.map(build_test, sources))
open(os.path.join(logs, "removed_tests.txt"), "w").write(NL.join(removed))

# ---- link and run -----------------------------------------------------------------------------------------------------
exes = {}
for name, obj in zip(sources, built):
    if not obj:
        continue
    exe = os.path.join(work, name[:-3])
    p = subprocess.run(["g++", "-o", exe, obj] + supobjs + libobjs + ["-lpthread"], cwd=repo, capture_output=True, encoding="utf-8", errors="replace", timeout=900)
    open(os.path.join(logs, "link-%s.log" % name), "w").write(p.stdout + p.stderr)
    if p.returncode == 0:
        exes[name] = exe

jobs = []
for name, exe in exes.items():
    out = subprocess.run([exe, "--gtest_list_tests"], cwd=os.path.join(repo, "test"), capture_output=True, encoding="utf-8", errors="replace", timeout=120).stdout
    suite = None
    for line in out.splitlines():
        if not line.strip() or line.startswith("Running main"):
            continue
        if not line.startswith(" "):
            suite = line.split("#")[0].strip()
        elif suite:
            jobs.append((name, exe, suite + line.split("#")[0].strip()))


def run_one(job):
    name, exe, test = job
    try:
        p = subprocess.run([exe, "--gtest_filter=" + test], cwd=os.path.join(repo, "test"), capture_output=True, encoding="utf-8", errors="replace", timeout=240)
        ok = p.returncode == 0 and "[  PASSED  ] 1 test" in p.stdout
    except subprocess.TimeoutExpired:
        ok = False
    return "%s::%s" % (name[:-3], test), ("passed" if ok else "failed")


status = {}
with ThreadPoolExecutor(6) as ex:
    for k, v in ex.map(run_one, jobs):
        status[k] = v
json.dump(status, open(os.path.join(logs, "status.json"), "w"))

ids_path = os.path.join(tests, "ids.json")
if not os.path.exists(ids_path):
    print("tests:", len(status), "passed:", sum(v == "passed" for v in status.values()))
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
