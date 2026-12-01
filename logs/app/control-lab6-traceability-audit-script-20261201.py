#!/usr/bin/env python3
"""Independent audit of spec/traceability.md (LR-6, stage 7b, step 12).

Reads spec/traceability.md, spec/srs.md, spec/acceptance.feature,
spec/openapi.yaml, tests/test/**, docs/user-guide.md, README.md,
docs/api-reference/code/, and a `gh issue list` JSON dump, then reports
four categories of findings. Makes no changes to any file.
"""
import json
import os
import re
import sys

ROOT = sys.argv[1]
ISSUES_JSON = sys.argv[2]


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


# ---------------------------------------------------------------------------
# Parse the traceability matrix table
# ---------------------------------------------------------------------------

def parse_matrix(text):
    lines = text.splitlines()
    header = None
    rows = []
    in_table = False
    for line in lines:
        if line.startswith("| Вимога |"):
            header = [c.strip() for c in line.strip().strip("|").split("|")]
            in_table = True
            continue
        if in_table:
            if line.startswith("|---"):
                continue
            if not line.startswith("|"):
                break
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            rows.append(cells)
    return header, rows


matrix_text = read("spec/traceability.md")
header, rows = parse_matrix(matrix_text)
assert header is not None, "matrix header not found"
ncols = len(header)
print(f"[matrix] header ({ncols} cols): {header}")
print(f"[matrix] data rows: {len(rows)}")
for i, r in enumerate(rows):
    if len(r) != ncols:
        print(f"[matrix][WARN] row {i} ({r[0] if r else '?'}) has {len(r)} cols, expected {ncols}")

IDX = {name: i for i, name in enumerate(header)}

# ---------------------------------------------------------------------------
# Category 1: empty links
# ---------------------------------------------------------------------------
print("\n=== CATEGORY 1: empty links ===")
truly_empty = []
dash_with_explanation = []
dash_without_explanation = []
for r in rows:
    req = r[0]
    for col_name, idx in IDX.items():
        if idx >= len(r):
            continue
        cell = r[idx]
        if cell == "":
            truly_empty.append((req, col_name))
        elif cell == "—" or re.fullmatch(r"—+", cell):
            dash_without_explanation.append((req, col_name, cell))
        elif cell.startswith("—"):
            dash_with_explanation.append((req, col_name, cell))

print(f"Truly empty cells (no '—', no text): {len(truly_empty)}")
for req, col in truly_empty:
    print(f"  {req} / {col}")

print(f"\n'—' WITHOUT explanation (bare dash, no following text): {len(dash_without_explanation)}")
for req, col, cell in dash_without_explanation:
    print(f"  {req} / {col}: {cell!r}")

print(f"\n'—' WITH explanation (dash + text): {len(dash_with_explanation)}")
for req, col, cell in dash_with_explanation:
    short = cell if len(cell) < 90 else cell[:87] + "..."
    print(f"  {req} / {col}: {short!r}")

# ---------------------------------------------------------------------------
# Category 2: unused identifiers
# ---------------------------------------------------------------------------
print("\n=== CATEGORY 2: unused identifiers ===")

srs_text = read("spec/srs.md")
feature_text = read("spec/acceptance.feature")
openapi_text = read("spec/openapi.yaml")

req_ids_srs = sorted(set(re.findall(r"\bREQ-F-\d+\b", srs_text)) | set(re.findall(r"\bREQ-NF-\d+\b", srs_text)),
                      key=lambda s: (s.split("-")[1], int(s.split("-")[-1])))
ac_ids_srs = sorted(set(re.findall(r"\bAC-F-\d+\b", srs_text)) | set(re.findall(r"\bAC-NF-\d+\b", srs_text)),
                     key=lambda s: (s.split("-")[1], int(s.split("-")[-1])))
bdd_ids_feature = sorted(set(re.findall(r"\bBDD-\d+\b", feature_text)), key=lambda s: int(s.split("-")[1]))
operation_ids = sorted(set(re.findall(r"operationId:\s*(\S+)", openapi_text)))

matrix_req_col = set(r[IDX["Вимога"]] for r in rows)
matrix_criterion_col_text = " ".join(r[IDX["Критерій"]] for r in rows)
matrix_bdd_col_text = " ".join(r[IDX["BDD"]] for r in rows)
matrix_api_op_col_text = " ".join(r[IDX["API operation"]] for r in rows)

matrix_ac_ids = set(re.findall(r"\bAC-F-\d+\b", matrix_criterion_col_text)) | set(re.findall(r"\bAC-NF-\d+\b", matrix_criterion_col_text))
matrix_bdd_ids = set(re.findall(r"\bBDD-\d+\b", matrix_bdd_col_text))
matrix_operation_ids = set(re.findall(r"`([A-Za-z][A-Za-z0-9]*)`", matrix_api_op_col_text))

print(f"REQ ids in srs.md: {len(req_ids_srs)}")
unused_req = [r for r in req_ids_srs if r not in matrix_req_col]
print(f"  not present as a matrix row (Вимога column): {len(unused_req)} -> {unused_req}")

print(f"\nAC ids in srs.md: {len(ac_ids_srs)}")
unused_ac = [a for a in ac_ids_srs if a not in matrix_ac_ids]
print(f"  not referenced anywhere in 'Критерій' column: {len(unused_ac)} -> {unused_ac}")

print(f"\nBDD ids in acceptance.feature: {len(bdd_ids_feature)}")
unused_bdd = [b for b in bdd_ids_feature if b not in matrix_bdd_ids]
print(f"  not referenced anywhere in 'BDD' column: {len(unused_bdd)} -> {unused_bdd}")

print(f"\noperationId in openapi.yaml: {len(operation_ids)}")
print("NOTE: column 'Елемент інтерфейсу' no longer exists in spec/traceability.md")
print("(removed at LR-6 stage 7a step 11, decision of 30.11.2026 - its content was merged")
print("into the existing 'API operation' column). Checked against 'API operation' instead.")
unused_op = [o for o in operation_ids if o not in matrix_operation_ids]
print(f"  not referenced anywhere in 'API operation' column: {len(unused_op)} -> {unused_op}")

# ---------------------------------------------------------------------------
# Category 3: missing tests
# ---------------------------------------------------------------------------
print("\n=== CATEGORY 3: requirements without a matching test ===")

tests_dir = os.path.join(ROOT, "tests", "test")
test_files = []
for dirpath, _, filenames in os.walk(tests_dir):
    for fn in filenames:
        if fn.endswith(".dart"):
            test_files.append(os.path.join(dirpath, fn))

all_tests_text = ""
per_file_text = {}
for fp in test_files:
    with open(fp, encoding="utf-8") as f:
        t = f.read()
    per_file_text[fp] = t
    all_tests_text += t

# direct REQ-ID literal search (what the task literally asks for)
no_literal_req = []
for req in req_ids_srs:
    if req not in all_tests_text:
        no_literal_req.append(req)
print(f"Requirements with NO literal '<REQ-ID>' string anywhere in tests/: {len(no_literal_req)}")

# cross-check via the project's established test-naming convention:
# tests are named/tagged with the matching AC-ID (same number as the REQ),
# per spec/traceability.md intro ("Вимогу визначено за номером AC, тегами BDD...").
def req_to_ac(req):
    # REQ-F-001 -> AC-F-001 ; REQ-NF-001 -> AC-NF-001
    return req.replace("REQ-", "AC-", 1)

real_gap = []
convention_only = []
for req in no_literal_req:
    ac = req_to_ac(req)
    if ac in all_tests_text:
        convention_only.append((req, ac, all_tests_text.count(ac)))
    else:
        real_gap.append(req)

print("\n  -> of those, with NO literal REQ-ID string, but their paired AC-ID IS present in tests/")
print("     (covered via the project's AC/BDD test-naming convention, not a real gap):")
for req, ac, cnt in convention_only:
    print(f"       {req}: paired {ac} appears {cnt}x in tests/ (no literal '{req}' anywhere)")

print(f"\n  -> of those, with NEITHER the literal REQ-ID NOR the paired AC-ID anywhere in tests/")
print(f"     (candidate real gap): {len(real_gap)}")
for req in real_gap:
    print(f"       {req}")

# ---------------------------------------------------------------------------
# Category 4: stale references
# ---------------------------------------------------------------------------
print("\n=== CATEGORY 4: stale references (files / sections / tickets / IDs that do not exist) ===")

# 4a. Headings actually present in docs/user-guide.md and README.md
def extract_headings(text):
    heads = []
    for line in text.splitlines():
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            heads.append(m.group(2).strip())
    return heads

user_guide_text = read("docs/user-guide.md")
readme_text = read("README.md")
user_guide_headings = extract_headings(user_guide_text)
readme_headings = extract_headings(readme_text)
print(f"docs/user-guide.md headings found: {len(user_guide_headings)}")
print(f"README.md headings found: {len(readme_headings)}")

doc_col = IDX["Документація"]
scenario_re = re.compile(r"сценарій\s+(\d+)", re.IGNORECASE)
section_re = re.compile(r"§\s*([\d.]+)")
quoted_section_re = re.compile(r"«([^»]+)»")
code_ref_re = re.compile(r"`([A-Za-z][A-Za-z0-9_]*)`")

num_scenarios = len([h for h in user_guide_headings if h.lower().startswith("сценарій")])
scenario_numbers_present = set()
for h in user_guide_headings:
    m = re.match(r"Сценарій\s+(\d+)", h)
    if m:
        scenario_numbers_present.add(int(m.group(1)))
print(f"docs/user-guide.md: scenarios present = {sorted(scenario_numbers_present)}")

doc_findings = []
for r in rows:
    req = r[0]
    cell = r[doc_col] if doc_col < len(r) else ""
    if not cell or cell == "—":
        continue
    # scenario references -> only meaningful if cell mentions user-guide.md
    if "user-guide.md" in cell:
        for m in scenario_re.finditer(cell):
            num = int(m.group(1))
            if num not in scenario_numbers_present:
                doc_findings.append((req, f"docs/user-guide.md: сценарій {num} not found (present: {sorted(scenario_numbers_present)})"))
    if "README.md" in cell:
        for m in quoted_section_re.finditer(cell):
            name = m.group(1)
            if "." in name or name.startswith("--"):
                continue
            if not any(name in h for h in readme_headings):
                doc_findings.append((req, f"README.md: heading «{name}» not found (actual: {readme_headings})"))
    marker = "`docs/api-reference/code/`:"
    if marker in cell:
        segment = cell.split(marker, 1)[1]
        # drop parenthesised sub-items (nested members, explanatory text in
        # Ukrainian) so only top-level entity names are checked
        segment_top_level = re.sub(r"\([^()]*\)", "", segment)
        for m in code_ref_re.finditer(segment_top_level):
            name = m.group(1)
            base = os.path.join(ROOT, "docs", "api-reference", "code", "boxing_api", name)
            exists = os.path.isdir(base) or os.path.isfile(base + ".html")
            if not exists:
                doc_findings.append((req, f"docs/api-reference/code/: top-level entity `{name}` has no generated page (checked boxing_api/{name}/ and boxing_api/{name}.html)"))

print(f"\nDocumentation references that do not resolve: {len(doc_findings)}")
for req, msg in doc_findings:
    print(f"  {req}: {msg}")

# 4b. test file paths referenced in the "Тест" column
print("\n--- test file paths referenced in 'Тест' column ---")
test_col = IDX["Тест"]
path_re = re.compile(r"`([a-z0-9_/.]+\.dart)`")
missing_test_paths = []
checked_test_paths = set()
for r in rows:
    req = r[0]
    cell = r[test_col] if test_col < len(r) else ""
    for m in path_re.finditer(cell):
        rel = m.group(1)
        checked_test_paths.add(rel)
        full = os.path.join(ROOT, "tests", "test", rel)
        if not os.path.isfile(full):
            missing_test_paths.append((req, rel))
print(f"distinct test paths referenced: {len(checked_test_paths)}; missing on disk: {len(missing_test_paths)}")
for req, rel in missing_test_paths:
    print(f"  {req}: tests/test/{rel} does not exist")

# 4c. code file paths referenced in the "Код" column
print("\n--- code file paths referenced in 'Код' column ---")
code_col = IDX["Код"]
code_path_re = re.compile(r"`([a-z0-9_/.]+\.dart)`")
missing_code_paths = []
checked_code_paths = set()
for r in rows:
    req = r[0]
    cell = r[code_col] if code_col < len(r) else ""
    for m in code_path_re.finditer(cell):
        rel = m.group(1)
        if rel in checked_code_paths:
            continue
        checked_code_paths.add(rel)
        candidates = [
            os.path.join(ROOT, "src", "lib", "src", rel),
            os.path.join(ROOT, "src", rel),
        ]
        if not any(os.path.isfile(c) for c in candidates):
            missing_code_paths.append((req, rel))
print(f"distinct code paths referenced: {len(checked_code_paths)}; missing on disk: {len(missing_code_paths)}")
for req, rel in missing_code_paths:
    print(f"  {req}: {rel} not found under src/lib/src/ or src/")

# 4d. catalog asset path
print("\n--- asset paths ---")
asset_re = re.compile(r"`(assets/[a-z0-9_/.-]+)`")
for r in rows:
    req = r[0]
    for col_name in ("Код",):
        cell = r[IDX[col_name]] if IDX[col_name] < len(r) else ""
        for m in asset_re.finditer(cell):
            rel = m.group(1)
            full = os.path.join(ROOT, "src", rel)
            status = "OK" if os.path.isfile(full) else "MISSING"
            print(f"  {req}: src/{rel} -> {status}")

# 4e. tickets: T-xx (#NN) vs gh issue list
print("\n--- tickets (T-xx / #NN) vs `gh issue list --state all --limit 200 --json number,title` ---")
with open(ISSUES_JSON, encoding="utf-8") as f:
    issues = json.load(f)
title_by_number = {d["number"]: d["title"] for d in issues}
number_by_tkey = {}
for d in issues:
    m = re.match(r"^\[(T-\d+)\]", d["title"])
    if m:
        number_by_tkey[m.group(1)] = d["number"]

ticket_col = IDX["Тікет"]
ticket_ref_re = re.compile(r"(T-\d+)\s*\(#(\d+)\)")
stale_tickets = []
checked_tickets = set()
for r in rows:
    req = r[0]
    cell = r[ticket_col] if ticket_col < len(r) else ""
    for m in ticket_ref_re.finditer(cell):
        tkey, num = m.group(1), int(m.group(2))
        if (tkey, num) in checked_tickets:
            continue
        checked_tickets.add((tkey, num))
        if num not in title_by_number:
            stale_tickets.append((req, tkey, num, "issue #%d does not exist" % num))
        elif number_by_tkey.get(tkey) != num:
            stale_tickets.append((req, tkey, num, "issue #%d title is %r, expected [%s]" % (num, title_by_number[num], tkey)))
print(f"distinct (T-xx, #NN) pairs referenced: {len(checked_tickets)}; mismatched/stale: {len(stale_tickets)}")
for req, tkey, num, msg in stale_tickets:
    print(f"  {req}: {tkey} (#{num}) -> {msg}")

# 4f. D-xx decision ids referenced in the matrix vs defined in srs.md
print("\n--- D-xx decision ids referenced in matrix vs defined in spec/srs.md ---")
d_ids_defined = set(re.findall(r"(?<![A-Za-z])D-\d+\b", srs_text))
matrix_full_text = "\n".join("\t".join(r) for r in rows)
d_ids_referenced = set(re.findall(r"(?<![A-Za-z])D-\d+\b", matrix_full_text))
stale_d_ids = sorted(d_ids_referenced - d_ids_defined, key=lambda s: int(s.split("-")[1]))
print(f"D-xx referenced in matrix: {len(d_ids_referenced)}; defined in srs.md: {len(d_ids_defined)}; stale: {len(stale_d_ids)} -> {stale_d_ids}")

# 4g. TG-xx ids referenced in the matrix vs defined anywhere in logs/
print("\n--- TG-xx ids referenced in matrix vs defined in logs/ ---")
logs_text = ""
logs_dir = os.path.join(ROOT, "logs")
for dirpath, _, filenames in os.walk(logs_dir):
    for fn in filenames:
        if fn.endswith(".md"):
            with open(os.path.join(dirpath, fn), encoding="utf-8") as f:
                logs_text += f.read()
tg_ids_defined = set(re.findall(r"\bTG-\d+\b", logs_text))
tg_ids_referenced = set(re.findall(r"\bTG-\d+\b", matrix_full_text))
stale_tg_ids = sorted(tg_ids_referenced - tg_ids_defined, key=lambda s: int(s.split("-")[1]))
print(f"TG-xx referenced in matrix: {sorted(tg_ids_referenced)}; stale (not found in logs/): {stale_tg_ids}")

print("\n=== DONE ===")
