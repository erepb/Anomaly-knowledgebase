"""Usage: [REF=<git ref>] py extract_lua_api.py <repo root> <out.json>  -- luabind export inventory from src/ (working tree, or REF via git show)"""
import json, re, subprocess, sys, os
from collections import defaultdict

ROOT = sys.argv[1]
OUT = sys.argv[2]

REF = os.environ.get("REF")
files = subprocess.run(
    ["git", "grep", "-z", "-l", "-E", r'def\(|class_<|module\('] + ([REF] if REF else []) + ["--", "src/*.cpp", "src/*.h"],
    cwd=ROOT, capture_output=True, text=True).stdout.split("\0")
files = [f for f in files if f and "3rd party" not in f and "/luabind/" not in f]

def strip_comments(s):
    out, i, n = [], 0, len(s)
    comments = []  # (pos, text) of line comments
    while i < n:
        if s.startswith("//", i):
            j = s.find("\n", i)
            j = n if j < 0 else j
            comments.append((len("".join(out)), s[i+2:j].strip()))
            out.append(" " * (j - i)); i = j
        elif s.startswith("/*", i):
            j = s.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append("".join(c if c == "\n" else " " for c in s[i:j])); i = j
        elif s[i] == '"':
            j = i + 1
            while j < n and s[j] != '"':
                j += 2 if s[j] == "\\" else 1
            out.append(s[i:j+1]); i = j + 1
        else:
            out.append(s[i]); i += 1
    return "".join(out), comments

def balanced_arg(s, start):
    """Return text from start up to the comma/paren closing the current call level."""
    depth, i = 0, start
    while i < len(s):
        c = s[i]
        if c in "([<{":
            depth += 1
        elif c in ")]>}":
            if depth == 0:
                break
            depth -= 1
        elif c == "," and depth == 0:
            break
        i += 1
    return s[start:i].strip()

tok = re.compile(
    r'luabind_class_\w+\s*\(\s*(?P<mtype>\w+)\s*,\s*"(?P<mname>\w+)"'
    r'|\b(?P<tdef>\w*_class)\s+\w+\s*\(\s*"(?P<tname>\w+)"\s*\)'
    r'|module\s*\(\s*\w+\s*(?:,\s*"(?P<ns>\w+)")?\s*\)'
    r'|(?P<cls_open>\bclass_\s*<)'
    r'|\.enum_\s*\(\s*"(?P<enum>\w+)"\s*\)'
    r'|\bvalue\s*\(\s*"(?P<val>\w+)"\s*,'
    r'|(?P<dot>\.)?\s*\bdef\s*\(\s*"(?P<fn>\w+)"\s*,'
    r'|\.def\s*\(\s*(?P<ctor>constructor\s*<[^;]*?>\s*\(\s*\))'
    r'|\.(?P<fkind>def_readonly|def_readwrite|property)\s*\(\s*"(?P<field>\w+)"\s*,'
)

entries = []
type_to_lua = {}
for f in files:
    if REF:
        f = f.split(":", 1)[1]
        raw = subprocess.run(["git", "show", REF + ":" + f], cwd=ROOT, capture_output=True).stdout.decode("utf-8", "replace")
    else:
        raw = open(os.path.join(ROOT, f), encoding="utf-8", errors="replace").read()
    s, comments = strip_comments(raw)
    cpos = [p for p, _ in comments]
    ns = None; cls = None; ctype = None; enum = None
    import bisect
    for m in tok.finditer(s):
        line_end = s.find("\n", m.end())
        line_start = s.rfind("\n", 0, m.start()) + 1
        # same-line trailing comment
        k = bisect.bisect_left(cpos, m.end())
        note = comments[k][1] if k < len(comments) and comments[k][0] < (line_end if line_end >= 0 else len(s)) else ""
        if m.group(0).startswith("module"):
            ns = m.group("ns") or "_G"; cls = None; ctype = None; enum = None
        elif m.group("mtype") or m.group("tdef"):
            ctype = (m.group("mtype") or m.group("tdef")).strip()
            cls = m.group("mname") or m.group("tname")
            type_to_lua.setdefault(ctype, cls)
            entries.append(dict(file=f, ns=ns, cls=cls, kind="class", name=cls, ctype=ctype, bases=""))
            enum = None
        elif m.group("cls_open"):
            i, depth = m.end(), 1
            while i < len(s) and depth:
                if s[i] == "<": depth += 1
                elif s[i] == ">": depth -= 1
                i += 1
            targs = re.sub(r"\s+", " ", s[m.end():i-1]).strip()
            parts, d, cur = [], 0, ""
            for ch in targs:
                if ch == "<": d += 1
                if ch == ">": d -= 1
                if ch == "," and d == 0: parts.append(cur.strip()); cur = ""
                else: cur += ch
            parts.append(cur.strip())
            base = parts[0]
            nm = re.match(r'\s*(?:\w+\s*)?\(\s*"([\w:]+)"\s*\)', s[i:i+120])
            if nm:
                cls = nm.group(1)
                type_to_lua.setdefault(base, cls)
                entries.append(dict(file=f, ns=ns, cls=cls, kind="class", name=cls, ctype=base, bases=", ".join(parts[1:])))
            else:
                cls = "@" + base
            enum = None
        elif m.group("enum"):
            enum = m.group("enum")
        elif m.group("val"):
            entries.append(dict(file=f, ns=ns, cls=cls, kind="const", name=m.group("val"), enum=enum, note=note))
        elif m.group("fn"):
            impl = balanced_arg(s, m.end())
            kind = "method" if (m.group("dot") and cls) else ("static" if cls and not m.group("dot") and s[max(0, m.start()-40):m.start()].rstrip().endswith("[") else "function")
            if kind == "function" and cls and m.group("dot"):
                kind = "method"
            entries.append(dict(file=f, ns=ns, cls=cls if kind != "function" else None, kind=kind,
                                name=m.group("fn"), impl=re.sub(r"\s+", " ", impl)[:160], note=note))
            if kind == "function":
                cls_after = cls  # free def inside a module block keeps class context for later .def chains
        elif m.group("ctor"):
            entries.append(dict(file=f, ns=ns, cls=cls, kind="ctor", name=re.sub(r"\s+", " ", m.group("ctor")), note=note))
        elif m.group("field"):
            entries.append(dict(file=f, ns=ns, cls=cls, kind=m.group("fkind"), name=m.group("field"), note=note))

for e in entries:
    c = e.get("cls")
    if c and c.startswith("@"):
        e["cls"] = type_to_lua.get(c[1:], c)

json.dump(entries, open(OUT, "w"), indent=0)
by = defaultdict(int)
for e in entries:
    by[(e.get("cls") or ("ns:" + str(e["ns"])))] += 1
print(len(files), "files", len(entries), "entries", len(by), "groups")
for k, v in sorted(by.items(), key=lambda x: -x[1])[:60]:
    print(v, k)
