"""Cut test code that does not compile out of the crate unit tests (src/tests.rs, src/tests/*.rs) of the comrak crate.

An error inside a test file removes the top-level item (function, helper, import name) it is in; errors anywhere else in src/ are fatal.
"""
import os
import re
import subprocess

NL = chr(10)
FEATURES = []
BS = chr(92)
Q = chr(34)


def find_spans(text):
    """Brace blocks as (open_line, close_line, depth_before), ignoring braces in comments, strings, raw strings and chars."""
    spans, stack = [], []
    depth = 0
    line_no = 0
    state = None
    raw_end = None
    j = 0
    n = len(text)
    while j < n:
        c = text[j]
        nxt = text[j + 1] if j + 1 < n else ""
        if state is None:
            if c == "/" and nxt == "/":
                state = "line"
                j += 2
                continue
            if c == "/" and nxt == "*":
                state = "block"
                j += 2
                continue
            m = re.match(r'b?r(#*)"', text[j:j + 24]) if c in "br" else None
            if m and (j == 0 or not (text[j - 1].isalnum() or text[j - 1] == "_")):
                raw_end = Q + m.group(1)
                state = "raw"
                j += m.end()
                continue
            if c == Q:
                state = "str"
            elif c == "'":
                if re.match(r"'(?:[^'\\]|\\.[^']*)'", text[j:j + 12]):
                    k = text.find("'", j + 2 if text[j + 1] != BS else j + 3)
                    j = k if k > 0 else j
            elif c == "{":
                stack.append((line_no, depth))
                depth += 1
            elif c == "}":
                depth -= 1
                if stack:
                    o, d = stack.pop()
                    spans.append((o, line_no, d))
            elif c == NL:
                line_no += 1
        else:
            if c == NL:
                line_no += 1
            if state == "line":
                if c == NL:
                    state = None
            elif state == "block":
                if c == "*" and nxt == "/":
                    state = None
                    j += 1
            elif state == "raw":
                if text.startswith(raw_end, j):
                    state = None
                    j += len(raw_end) - 1
            elif c == BS:
                j += 1
            elif state == "str" and c == Q:
                state = None
        j += 1
    return spans


def fn_span(lines, spans, err_line):
    """Outermost `fn` block containing err_line (modules do not count), extended over its attributes; None if outside any fn."""
    best = None
    for o, e, d in spans:
        if not (o <= err_line <= e):
            continue
        k = o
        hdr = lines[o]
        while not re.search(r"\bfn\b", hdr) and k > o - 8 and k > 0:
            if lines[k].rstrip().endswith((";", "}")) and k != o:
                break
            k -= 1
            hdr = lines[k]
        if re.search(r"\bfn\b", hdr) and not re.search(r"\bmod\b", lines[o]):
            if best is None or o < best[2]:
                best = (k, e, o)
    if best is None:
        return None
    start = best[0]
    while start > 0 and re.match(r"\s*(#\[|#!\[|//|///)", lines[start - 1]):
        start -= 1
    return start, best[1]


def top_chunks(lines):
    """Top-level items of a Rust file as (start, end_exclusive); attributes and doc comments belong to the item below them."""
    heads = [i for i, l in enumerate(lines)
             if l and not l[0].isspace() and not l.startswith(("#[", "#![", "//", "}", ")", "]", "*", "/*"))]
    out = []
    for k, h in enumerate(heads):
        s0 = h
        while s0 > 0 and re.match(r"(#\[|///|//)", lines[s0 - 1]) and (k == 0 or s0 - 1 > heads[k - 1]):
            s0 -= 1
        e = heads[k + 1] if k + 1 < len(heads) else len(lines)
        out.append((s0, e))
    return out


def cut_until_compiles(repo, targets, env, max_rounds=120):
    """targets: list of `--test name` cargo arguments. Returns (ok, removed_descriptions, message).
    An unresolved import loses the imported name; any other error in a test file removes the top-level item (function, macro,
    impl, ...) it is in."""
    removed = []
    err_hdr = re.compile(r"^error(\[E\d+\])?: (.*)$")
    pat = re.compile(r"^\s*--> (\S+?):(\d+):(\d+)\s*$")
    for _ in range(max_rounds):
        p = subprocess.run(["cargo", "build", "--offline", "--keep-going", "--tests"] + FEATURES,
                           cwd=repo, capture_output=True, text=True, env=env, timeout=3400)
        if p.returncode == 0:
            return True, removed, ""
        out = (p.stdout + p.stderr).split(NL)
        errs = []
        for i, l in enumerate(out):
            m = err_hdr.match(l)
            if m and not m.group(2).startswith(("could not compile", "aborting due to")):
                for k in range(i + 1, min(i + 8, len(out))):
                    mm = pat.match(out[k])
                    if mm:
                        errs.append((mm.group(1), int(mm.group(2)) - 1, m.group(2)))
                        break
        if not errs:
            return False, removed, "build failed without a located source error"
        for f, _ln, _msg in errs:
            if not (f.replace(BS, "/").startswith("src/tests/") or f.replace(BS, "/") == "src/tests.rs"):
                return False, removed, "library sources do not compile: " + f
        byfile = {}
        for f, ln, msg in errs:
            byfile.setdefault(f, []).append((ln, msg))
        changed = False
        for f, items in byfile.items():
            fp = os.path.join(repo, f)
            if not os.path.exists(fp):
                continue
            lines = open(fp, encoding="utf-8", errors="replace").read().split(NL)
            chunks = top_chunks(lines)
            blank = set()
            edited = {}
            for ln, msg in items:
                hit = [(s0, e) for s0, e in chunks if s0 <= ln < e]
                if not hit:
                    blank.add(ln)
                    continue
                s0, e = hit[0]
                mu = re.match(r"unresolved import `([^`]+)`", msg)
                head = next((lines[k] for k in range(s0, e) if not lines[k].startswith(("#[", "//"))), "")
                if head.startswith("use ") and mu:
                    name = mu.group(1).split("::")[-1]
                    chunk = NL.join(edited.get(s0, lines[s0:e]))
                    new = re.sub(r"\s*,?\s*%s(?:\s+as\s+\w+)?\s*(?=[,}])" % re.escape(name), "", chunk, count=1)
                    if new == chunk:
                        new = re.sub(r"use\s+[^;]*%s\s*;" % re.escape(name), "", chunk, count=1)
                    edited[s0] = (new.split(NL) + [""] * (e - s0))[: e - s0] if new != chunk else [""] * (e - s0)
                else:
                    blank.update(range(s0, e))
            for s0, nl in edited.items():
                if not blank.intersection(range(s0, s0 + len(nl))):
                    lines[s0:s0 + len(nl)] = nl
            for k in blank:
                if k < len(lines):
                    lines[k] = ""
            open(fp, "w", encoding="utf-8", newline="").write(NL.join(lines))
            removed.append("%s (%d items)" % (f, len(blank) + len(edited)))
            changed = True
        if not changed:
            return False, removed, "could not cut the failing tests"
    return False, removed, "tests do not compile"
