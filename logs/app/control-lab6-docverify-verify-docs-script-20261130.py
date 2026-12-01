"""Step 9 (lab 6): cross-check README.md / docs/user-guide.md against
spec/openapi.yaml, src/lib/src/http/routes.dart and the ErrorCode enum.
Usage: python3 -I verify_docs.py <clone-root> <openapi.json>
openapi.json is spec/openapi.yaml converted by Ruby's YAML (no semantics lost).
"""
import json, re, sys, pathlib

root = pathlib.Path(sys.argv[1])
spec = json.loads(pathlib.Path(sys.argv[2]).read_text())
fails = []


def section(t):
    print(f"\n=== {t}")


def check(label, ok, detail=""):
    print(f"[{'OK ' if ok else 'FAIL'}] {label}" + (f" -- {detail}" if detail else ""))
    if not ok:
        fails.append(f"{label}: {detail}")


# ---------------------------------------------------------------- spec
HM = {"get", "put", "post", "delete", "patch"}
ops = {}  # operationId -> (METHOD, path)
for p, item in spec["paths"].items():
    for m, op in item.items():
        if m in HM:
            ops[op["operationId"]] = (m.upper(), p)
spec_routes = {(m, p, o) for o, (m, p) in ops.items()}


def resolve(ref):
    node = spec
    for part in ref.lstrip("#/").split("/"):
        node = node[part]
    return node


def codes_of_response(resp):
    if "$ref" in resp:
        resp = resolve(resp["$ref"])
    out = set()
    for mt in resp.get("content", {}).values():
        for ex in mt.get("examples", {}).values():
            if "$ref" in ex:
                ex = resolve(ex["$ref"])
            v = ex.get("value", {})
            if isinstance(v, dict) and "code" in v:
                out.add(v["code"])
    return out


op_status_codes = {}  # opId -> {status: set(codes)}
op_statuses = {}
for p, item in spec["paths"].items():
    for m, op in item.items():
        if m in HM:
            d = {}
            for st, resp in op["responses"].items():
                d[st] = codes_of_response(resp)
            op_status_codes[op["operationId"]] = d

spec_error_enum = set(spec["components"]["schemas"]["Error"]["properties"]["code"]["enum"])
warning_enum = set(spec["components"]["schemas"]["PlanWarning"]["properties"]["code"]["enum"])
spec_text = pathlib.Path(sys.argv[2]).read_text()

# keys / enum values of the spec (fields, query parameters, enum values)
names = set()


def walk(n):
    if isinstance(n, dict):
        for k, v in n.items():
            names.add(k)
            if k == "name" and isinstance(v, str):
                names.add(v)
            if k == "enum" and isinstance(v, list):
                names.update(str(x) for x in v)
            walk(v)
    elif isinstance(n, list):
        for x in n:
            walk(x)


walk(spec)
constraints = set()  # ErrorDetail.constraint values used in spec examples
for m in re.finditer(r"constraint\"?:\s*\"?([A-Z_]+)", spec_text):
    constraints.add(m.group(1))

# ---------------------------------------------------------------- code
routes_src = (root / "src/lib/src/http/routes.dart").read_text()
code_routes = set()
for m in re.finditer(r"route\(\s*'([A-Z]+)',\s*'([^']+)',\s*'(\w+)'", routes_src):
    code_routes.add((m.group(1), re.sub(r"<(\w+)>", r"{\1}", m.group(2)), m.group(3)))
list_src = re.search(r"operationIds = \[(.*?)\];", routes_src, re.S).group(1)
code_ids = re.findall(r"'(\w+)'", list_src)

enums_src = (root / "src/lib/src/domain/enums.dart").read_text()
ec_body = re.search(r"enum ErrorCode \{(.*?);", enums_src, re.S).group(1)
code_error_codes = set(re.findall(r"\('([A-Z_]+)'\)", ec_body))
dom_src = (root / "src/lib/src/domain/domain_error.dart").read_text()
code_constraints = set(re.findall(r"=\s*'([A-Z_]+)';", dom_src.split("abstract final class Constraint")[1]))

# ---------------------------------------------------------------- Part A: counts
section("A. Spec vs routes: counts and equality")
check("operations in spec/openapi.yaml", True, str(len(ops)))
check("routes registered in routes.dart (route(...) calls)", True, str(len(code_routes)))
check("entries of operationIds const in routes.dart", True, str(len(code_ids)))
check("spec operations == routes == operationIds",
      len(ops) == len(code_routes) == len(code_ids) == len(set(code_ids)))
check("(method, path, operationId) sets identical", spec_routes == code_routes,
      f"only spec: {sorted(spec_routes - code_routes)}; only code: {sorted(code_routes - spec_routes)}")
check("operationIds const == set of spec operationIds", set(code_ids) == set(ops))
check("operationIds const order == spec order", code_ids == list(ops.keys()))
check("ErrorCode enum (code) == Error.code enum (spec)", code_error_codes == spec_error_enum,
      f"only code: {sorted(code_error_codes - spec_error_enum)}; only spec: {sorted(spec_error_enum - code_error_codes)}")
print("ErrorCode count:", len(code_error_codes))

# ---------------------------------------------------------------- docs tokens
docs = {"README.md": (root / "README.md").read_text(),
        "docs/user-guide.md": (root / "docs/user-guide.md").read_text()}

# Terms that are intentionally not contract names (CLI params, shell vars, file names, SDK, etc.)
IGNORE = set()


def strip_fences(t):
    return t


def path_regex(p):
    return re.compile("^" + re.sub(r"\\\{[^}]+\\\}", r"[^/]+", re.escape(p)) + "$")


spec_path_res = [(p, path_regex(p)) for p in spec["paths"]]


def match_spec_path(path):
    path = re.sub(r"\$\{?\w+\}?", "X", path)
    path = re.sub(r"<[^>]+>", "X", path)
    path = re.sub(r"\{[^}]+\}", "X", path)
    path = path.split("?")[0].rstrip("/") or "/"
    for p, rx in spec_path_res:
        if rx.match(re.sub(r"\{[^}]+\}", "X", p).replace("X", "X")) or rx.match(path):
            if rx.match(path):
                return p
    return None


def doc_items(text):
    ticks = re.findall(r"`([^`\n]+)`", text)
    return ticks


section("B. Operations named in docs (camelCase operationId candidates)")
for name, text in docs.items():
    cand = set()
    for t in doc_items(text):
        for w in re.findall(r"\b[a-z]+(?:[A-Z][a-z0-9]+)+\b", t):
            cand.add(w)
    op_hits = sorted(c for c in cand if c in ops)
    other = sorted(c for c in cand if c not in ops)
    print(f"{name}: operationId mentions: {len(op_hits)} distinct -> {op_hits}")
    # camelCase tokens that are not operations must be fields/params/etc. in the spec
    unknown = [c for c in other if c not in names]
    for c in other:
        check(f"{name}: `{c}` (camelCase, not an operationId) exists as field/param/enum in spec",
              c in names)
    print(f"{name}: operations of spec NOT mentioned: {sorted(set(ops) - set(op_hits))}")

section("C. Paths and methods in docs vs spec and routes")
code_route_paths = {p for _, p, _ in code_routes}
for name, text in docs.items():
    paths = set()
    for m in re.finditer(r"(?<![\w.])(GET|POST|PUT|PATCH|DELETE)\s+(/[\w\-/{}<>$]*)", text):
        paths.add((m.group(1), m.group(2)))
    for m in re.finditer(r"curl[^\n]*?-X\s+([A-Z]+)\s+\$B(/[\w\-/{}<>$]*)", text):
        paths.add((m.group(1), m.group(2)))
    # curl without -X: GET (or POST when -d); take all $B/... URLs
    for line in text.splitlines():
        if "curl" in line and "$B" in line:
            for m in re.finditer(r"\$B(/[\w\-/{}<>$]*)", line):
                meth = re.search(r"-X\s+([A-Z]+)", line)
                paths.add((meth.group(1) if meth else ("POST" if " -d " in line else "GET"), m.group(1)))
    for m in re.finditer(r"`(/[a-z][\w\-/{}<>$]*)`", text):
        paths.add((None, m.group(1)))
    for meth, pth in sorted(paths, key=lambda x: (x[1], x[0] or "")):
        sp = match_spec_path(pth)
        if sp is None:
            # a repo path such as /exercises is only valid when it is a route
            check(f"{name}: {meth or '-'} {pth} exists in spec", False, "no such path")
            continue
        in_code = sp in code_route_paths
        if meth:
            ok_spec = meth.lower() in spec["paths"][sp]
            ok_code = any(mm == meth and pp == sp for mm, pp, _ in code_routes)
            check(f"{name}: {meth} {pth} -> spec {sp}; in routes.dart", ok_spec and ok_code,
                  f"spec={ok_spec} code={ok_code}")
        else:
            check(f"{name}: {pth} -> spec {sp}; in routes.dart", in_code)

section("D. Error codes in docs (UPPER_SNAKE tokens in backticks)")
for name, text in docs.items():
    toks = set()
    for t in doc_items(text):
        for w in re.findall(r"\b[A-Z][A-Z0-9]+(?:_[A-Z0-9]+)+\b|\b[A-Z]{4,}\b", t):
            toks.add(w)
    for w in sorted(toks):
        kind = []
        if w in spec_error_enum: kind.append("Error.code (spec)")
        if w in code_error_codes: kind.append("ErrorCode (code)")
        if w in warning_enum: kind.append("PlanWarning.code (spec)")
        if w in constraints: kind.append("ErrorDetail.constraint (spec examples)")
        if w in code_constraints: kind.append("Constraint (code)")
        if not kind and w in names: kind.append("enum/field value in spec")
        NOT_CODES = {"SQLite", "JSON", "HTTP", "SIGINT", "SIGTERM", "SRS", "REST", "API", "TEST", "UTC", "ADD",
                     "HHMMSS", "YYYYMMDD", "GET", "POST", "PUT", "PATCH", "DELETE", "README",
                     "EX_ID", "VAR_ID", "OPEN_ID", "OPEN2_ID", "PLAN_ID", "ITEM_ID", "EXEC_ITEM_ID", "TRAINING_ID"}
        if w in NOT_CODES and not kind:
            print(f"[N/A] {name}: `{w}` is not an error code (placeholder / HTTP method / file name / format mask)")
            continue
        # requirement-like IDs (REQ-F-001 etc.) are not matched (hyphen). Check the rest.
        check(f"{name}: `{w}` known -> {', '.join(kind) or '-'}", bool(kind))
    # HTTP statuses in tables must correspond to spec for (status, code)

section("E. user-guide: (HTTP status, code) rows vs spec responses of the scenario operations")
guide = docs["docs/user-guide.md"]
parts = re.split(r"^### (Сценарій \d+)\.", guide, flags=re.M)
general = {(400, "BAD_REQUEST"), (404, "NOT_FOUND"), (500, "STORAGE_WRITE_FAILED"), (422, "VALIDATION_FAILED")}
for i in range(1, len(parts), 2):
    title, body = parts[i], parts[i + 1]
    head = re.search(r"\*\*Операці[яї]?:?\*\*:?(.*)", body)
    head_line = re.search(r"Операці[яї].*", body.split("```")[0]).group(0)
    opnames = [w for w in re.findall(r"`(\w+)`", head_line) if w in ops]
    # 'також' operations are also in the scenario
    for w in re.findall(r"`(\w+)`", body.split("**Типові помилки")[0].split("**Очікуваний")[0]):
        pass
    avail = {}
    for o in opnames:
        for st, cs in op_status_codes[o].items():
            for c in cs:
                avail.setdefault((int(st), c), set()).add(o)
    tbl = body.split("**Типові помилки:**")[1].split("\n\n##")[0] if "**Типові помилки:**" in body else ""
    for row in re.finditer(r"^\|\s*(\d{3})\s*\|\s*([^|]+?)\s*\|(.*)$", tbl, re.M):
        st = int(row.group(1))
        codes = re.findall(r"`([A-Z_]+)`", row.group(2))
        rest = row.group(3)
        mentioned_ops = [w for w in re.findall(r"`(\w+)`", rest) if w in ops]
        for c in codes:
            any_op = {o for o, d in op_status_codes.items() if c in d.get(str(st), set())}
            in_scn = avail.get((st, c), set())
            # 400 BAD_REQUEST: openapi BadRequest response; check for ops with body
            ok = bool(in_scn) or ((st, c) in general and bool(any_op))
            check(f"{title}: HTTP {st} `{c}`  (scenario ops: {sorted(in_scn) or '-'}; "
                  f"anywhere in spec: {len(any_op)} ops)", bool(any_op) and ok,
                  "" if ok else f"not in responses of scenario operations {opnames}")
            for o in mentioned_ops:
                ok2 = c in op_status_codes[o].get(str(st), set())
                check(f"{title}: row `{c}` {st} attributed to `{o}` exists in its responses", ok2,
                      "" if ok2 else f"{o} responses: {op_status_codes[o]}")

section("G. Other backticked identifiers in user-guide.md (fields, parameters, enum values; lower-case and dotted)")
TOOLS = {"curl", "jq", "dart", "export", "cd", "run", "test", "get", "pub", "build", "doc", "format"}
seen = set()
for t in doc_items(docs["docs/user-guide.md"]):
    if re.fullmatch(r"[a-z][a-zA-Z0-9]*(?:[.\-][a-zA-Z0-9]+)*", t) and t not in seen:
        seen.add(t)
        parts = t.split(".")
        ok = all((x in names) for x in parts) or t in names
        if t in TOOLS or t in ops:
            continue
        print(f"[{'OK ' if ok else 'REVIEW'}] `{t}` {'found in spec as key/param/enum' if ok else 'NOT found as key/param/enum in spec'}")
        if not ok:
            fails.append(f"G: `{t}` not found in spec names")

section("F. Doc comments 'Throws [DomainError] ...' -> ErrorCode")
tot = 0
bad = []
for f in sorted((root / "src").rglob("*.dart")):
    if f.name.endswith(".g.dart"):
        continue
    lines = f.read_text().splitlines()
    i = 0
    while i < len(lines):
        if re.match(r"\s*///.*Throws \[DomainError\]", lines[i]) or re.match(r"\s*///\s*Throws\s*$", lines[i]):
            j = i
            para = []
            while j < len(lines) and re.match(r"\s*///", lines[j]) and (j == i or lines[j].strip() != "///"):
                para.append(re.sub(r"^\s*///\s?", "", lines[j]))
                j += 1
            text = " ".join(para)
            text = text[text.index("Throws"):]
            # drop identifiers in square brackets and `details` descriptions
            toks = re.findall(r"\b[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+\b", text)
            tot += 1
            for t in toks:
                kind = "ErrorCode" if t in code_error_codes else ("Constraint" if t in code_constraints else "?")
                if kind == "?":
                    bad.append((str(f.relative_to(root)), i + 1, t))
                print(f"  {f.relative_to(root)}:{i+1}: {t} -> {kind}")
            i = j
        else:
            i += 1
print("doc comments with 'Throws [DomainError]':", tot)
grep_count = sum(f.read_text().count("Throws [DomainError]") for f in (root / "src").rglob("*.dart")
                 if not f.name.endswith(".g.dart"))
print("occurrences of 'Throws [DomainError]' (text count):", grep_count)
check("all codes in 'Throws [DomainError]' comments exist in ErrorCode or Constraint", not bad, str(bad))
# codes after 'Throws [DomainError]' that are neither of these
print("\nSUMMARY: failures =", len(fails))
for f in fails:
    print(" -", f)
