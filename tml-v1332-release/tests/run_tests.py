#!/usr/bin/env python3
"""Score an agent's tomland tree against the hidden tomland 1.3.3.3 test suite.

usage: run_tests.py REPO TESTS LOGS
Replaces REPO/test with the hidden copy, replaces the `tomland-test` test-suite stanza of REPO/tomland.cabal with the hidden one
(allow-newer for the bounds of the tree), builds the library and the test suite with cabal against the cached Hackage packages
(examples and helper definitions of the test modules that do not compile against the agent's library are cut out), runs the hspec
suite and scores
reward = mean over features of (fail-to-pass examples passing / total in that feature)
         x fraction of pass-to-pass examples that still pass.
A library that does not build scores 0. Test ids: the hspec path of an example, "Module/describe/.../it".
"""
import json, os, re, shutil, subprocess, sys

repo, tests, logs = [os.path.abspath(a) for a in sys.argv[1:4]]
hid = os.path.join(tests, "hidden")
NL = chr(10)
os.makedirs(logs, exist_ok=True)
shutil.rmtree(os.path.join(repo, "test"), ignore_errors=True)
shutil.copytree(os.path.join(hid, "test"), os.path.join(repo, "test"))
# the cabal file of the target release (dependencies = the cached ones) replaces the tree's; library modules without a source file are
# dropped from it and source modules it does not list are added to `other-modules`
hc = open(os.path.join(hid, "tomland.cabal"), encoding="utf-8").read()
lm = re.search(r"(?ms)^library\s*$.*?(?=^\S|\Z)", hc)
if lm:
    out = []
    for line in lm.group(0).split(NL):
        mm = re.match(r"^(\s+)([A-Z][A-Za-z0-9_.]*)\s*$", line)
        if mm and not os.path.exists(os.path.join(repo, "src", mm.group(2).replace(".", os.sep) + ".hs")):
            continue
        m1 = re.match(r"^(\s*(?:exposed-modules|other-modules):)\s+([A-Z][A-Za-z0-9_.]*)\s*$", line)
        if m1:
            if not os.path.exists(os.path.join(repo, "src", m1.group(2).replace(".", os.sep) + ".hs")):
                line = m1.group(1)
        out.append(line)
    listed = set(re.findall(r"(?<![\w.])([A-Z][A-Za-z0-9_]*(?:\.[A-Z][A-Za-z0-9_]*)*)(?![\w.])", NL.join(out)))
    # source modules of the tree that the listed modules (transitively) import and that the description does not list
    srcroot = os.path.join(repo, "src")

    def modfile(m):
        return os.path.join(srcroot, m.replace(".", os.sep) + ".hs")

    seen = set(m for m in listed if os.path.exists(modfile(m)))
    todo = list(seen)
    extra = []
    while todo:
        m = todo.pop()
        for imp in re.findall(r"(?m)^import\s+(?:qualified\s+)?([A-Z][A-Za-z0-9_.]*)", open(modfile(m), encoding="utf-8", errors="replace").read()):
            if imp not in seen and os.path.exists(modfile(imp)):
                seen.add(imp)
                todo.append(imp)
                if imp not in listed:
                    extra.append("    " + imp)
    if extra:
        for k, line in enumerate(out):
            if re.match(r"^\s*other-modules:", line):
                out[k + 1:k + 1] = sorted(extra)
                break
        else:
            for k, line in enumerate(out):
                if re.match(r"^\s*exposed-modules:", line):
                    out.insert(k, "  other-modules:")
                    out[k + 1:k + 1] = sorted(extra)
                    break
    hc = hc[:lm.start()] + NL.join(out) + hc[lm.end():]
# dependencies that older versions of the library still import (boot packages): harmless for the target modules
hc = re.sub(r"(?m)^(\s*build-depends:\s*)bytestring", lambda m: m.group(1) + "transformers" + NL + "                     , bytestring", hc, count=1) if "transformers" not in lm.group(0) else hc
hc = re.sub(r"(?m)^(\s*)-Werror\S*\s*$", "", hc)
hc = re.sub(r"-Werror\S*", "", hc)
open(os.path.join(repo, "tomland.cabal"), "w", encoding="utf-8", newline="").write(hc)
open(os.path.join(repo, "cabal.project.verify"), "w").write(
    "packages: ." + NL + "index-state: 2026-10-30T00:00:00Z" + NL + "tests: True" + NL + "optimization: False" + NL + "allow-newer: tomland:all" + NL)
shutil.rmtree(os.path.join(repo, "dist-newstyle"), ignore_errors=True)
common = ["--project-file=cabal.project.verify"]
removed = []


def fail(msg):
    json.dump({"reward": 0.0, "error": msg}, open(os.path.join(logs, "score.json"), "w"))
    sys.exit(0)


def run(cmd, log, timeout):
    p = subprocess.run(cmd, cwd=repo, capture_output=True, encoding="utf-8", errors="replace", timeout=timeout)
    open(os.path.join(logs, log), "w").write(p.stdout + p.stderr)
    return p


p = run(["cabal", "build"] + common + ["tomland:lib:tomland"], "build-lib.log", 3000)
if p.returncode != 0:
    fail("library does not build")

HEADER = re.compile(r"\s*(it|prop|describe|context|specify|xit|xdescribe|before|beforeAll|around|aroundWith|runIO)\b")
ERR = re.compile(r"^(\S+\.hs):(\d+):(\d+)(?:-\d+)?: error")


def indent_of(line):
    return len(line) - len(line.lstrip(" "))


def cut(path, err_lines):
    """Replace the innermost example/group around each error line (or the helper definition, or the import) by `return ()`."""
    lines = open(path, encoding="utf-8").read().split(NL)
    drops = []  # (start, end_exclusive, replacement)
    for ln in sorted(set(err_lines)):
        i = ln - 1
        if i >= len(lines):
            continue
        if re.match(r"import\s", lines[i]) or (i > 0 and re.match(r"import\s", lines[i].lstrip()) is None and lines[i].startswith(" ") and False):
            j = i + 1
            while j < len(lines) and lines[j].startswith(" ") and lines[j].strip():
                j += 1
            drops.append((i, j, None))
            continue
        # innermost enclosing header with a smaller indentation (or the header line itself)
        cur = indent_of(lines[i])
        k = i
        found = None
        while k >= 0:
            l = lines[k]
            if l.strip() and not l.lstrip().startswith("--"):
                ind = indent_of(l)
                if HEADER.match(l) and (ind < cur or k == i or ind <= cur and k < i and False):
                    found = k
                    break
                if ind < cur:
                    cur = ind
                if ind == 0 and k < i:
                    break
            k -= 1
        if found is None:
            # a top-level helper: drop the whole item (signature and definition)
            k = i
            while k > 0 and (not lines[k].strip() or lines[k].startswith(" ")):
                k -= 1
            name = lines[k].split()[0] if lines[k].strip() else None
            if name == "main" and i > k and re.match(r"\s+[A-Za-z_][A-Za-z0-9_']*\s*$", lines[i]):
                drops.append((i, i + 1, ""))  # a spec of a module that is not there: drop just this statement of main
                continue
            s = k
            while s > 0 and lines[s - 1].strip() and not lines[s - 1].startswith(" ") and name and lines[s - 1].split()[0] == name:
                s -= 1
            e = i + 1
            while e < len(lines) and (not lines[e].strip() or lines[e].startswith(" ") or (name and lines[e].split()[0] == name)):
                e += 1
            if lines[k].startswith("spec") or lines[k].startswith("module"):
                return False
            drops.append((s, e, None))
            continue
        ind = indent_of(lines[found])
        e = found + 1
        while e < len(lines) and (not lines[e].strip() or indent_of(lines[e]) > ind or lines[e].lstrip().startswith("--")):
            e += 1
        while e > found + 1 and not lines[e - 1].strip():
            e -= 1
        drops.append((found, e, " " * ind + "return ()"))
    if not drops:
        return False
    drops.sort(reverse=True)
    last_start = None
    for s, e, rep in drops:
        if last_start is not None and e > last_start:
            continue  # overlaps one that was already handled (the enclosing one was applied first)
        lines[s:e] = [rep] if rep is not None else []
        last_start = s
    open(path, "w", encoding="utf-8", newline="").write(NL.join(lines))
    removed.append("%s (%d cuts)" % (os.path.relpath(path, repo), len(drops)))
    return True



built = False
for _ in range(80):
    p = run(["cabal", "build", "--keep-going"] + common + ["--enable-tests", "tomland:test:tomland-test"], "build.log", 3000)
    if p.returncode == 0:
        built = True
        break
    out = p.stdout + p.stderr
    errs = {}
    for line in out.splitlines():
        m = ERR.match(line)
        if m:
            f = os.path.normpath(os.path.join(repo, m.group(1)))
            errs.setdefault(f, set()).add(int(m.group(2)))
    if not errs:
        fail("build failed without a source error")
    tdir = os.path.join(repo, "test") + os.sep
    if any(not f.startswith(tdir) for f in errs):
        fail("library or build description does not compile against the tests")
    progressed = False
    for f, lns in errs.items():
        if cut(f, lns):
            progressed = True
        elif f.endswith("Spec.hs") is False:
            mod = re.sub(r"[^A-Za-z0-9_.]", "", os.path.relpath(f, os.path.join(repo, "test")).replace(os.sep, ".")[:-3])
            open(f, "w", encoding="utf-8").write("module %s where" % mod + NL)
            removed.append(os.path.relpath(f, repo) + " (whole)")
            progressed = True
    if not progressed:
        fail("tests do not compile")
open(os.path.join(logs, "removed_tests.txt"), "w").write(NL.join(removed))
if not built:
    fail("tests do not compile")

p = run(["cabal", "test"] + common + ["--test-show-details=direct", "tomland:test:tomland-test"], "test.log", 2400)
status = {}
leaf = re.compile(r"^(\s*)(.*?) \[(✔|✘)\]\s*$")
stack = []  # (indent, text)
for line in open(os.path.join(logs, "test.log"), encoding="utf-8", errors="replace"):
    line = line.rstrip(NL)
    m = leaf.match(line)
    if m:
        ind, name = len(m.group(1)), m.group(2)
        while stack and stack[-1][0] >= ind:
            stack.pop()
        key = "/".join([t for _, t in stack] + [name])
        k, n = key, 1
        while k in status:
            n += 1
            k = "%s#%d" % (key, n)
        status[k] = "passed" if m.group(3) == "✔" else "failed"
        continue
    s = line.strip()
    if s and not s.startswith(("Test suite", "Running", "Randomized", "Finished", "Failures", "Examples", "Test suite logged")) \
            and re.match(r"^\s{0,40}\S", line) and not re.match(r"^\s*\d+\)", line):
        ind = len(line) - len(line.lstrip(" "))
        if ind >= 0 and (not stack or ind > stack[-1][0] or True):
            while stack and stack[-1][0] >= ind:
                stack.pop()
            stack.append((ind, s))
json.dump(status, open(os.path.join(logs, "status.json"), "w"), ensure_ascii=False)

ids_path = os.path.join(tests, "ids.json")
if not os.path.exists(ids_path):
    print("examples seen:", len(status), "passed:", sum(v == "passed" for v in status.values()))
    sys.exit(0)
ids = json.load(open(ids_path, encoding="utf-8"))


def frac(keys):
    return sum(status.get(k) == "passed" for k in keys) / len(keys) if keys else 1.0


feature_scores = {k: frac(v) for k, v in ids["features"].items()}
reg = frac(ids["p2p"])
reward = sum(feature_scores.values()) / len(feature_scores) * reg
res = {"reward": round(reward, 4), "features": {k: round(v, 3) for k, v in feature_scores.items()}, "regression": round(reg, 4)}
json.dump(res, open(os.path.join(logs, "score.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
