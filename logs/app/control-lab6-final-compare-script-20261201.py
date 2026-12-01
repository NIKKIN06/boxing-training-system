"""Compare two `dart test --reporter json` reports: count, names, statuses."""
import json, sys

def load(path):
    names, results = {}, {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            e = json.loads(line)
            if e.get("type") == "testStart":
                t = e["test"]
                if t.get("metadata", {}).get("skip") is not None and t["name"].startswith("loading "):
                    continue
                names[t["id"]] = t["name"]
            elif e.get("type") == "testDone" and not e.get("hidden"):
                results[e["testID"]] = (e["result"], e.get("skipped", False))
    return {names[i]: r for i, r in results.items() if i in names}

a, b = load(sys.argv[1]), load(sys.argv[2])
print(f"baseline {sys.argv[1]}: {len(a)} tests")
print(f"current  {sys.argv[2]}: {len(b)} tests")
from collections import Counter
print("baseline statuses:", dict(Counter(v[0] for v in a.values())))
print("current  statuses:", dict(Counter(v[0] for v in b.values())))
only_a, only_b = sorted(set(a) - set(b)), sorted(set(b) - set(a))
diff = sorted(n for n in set(a) & set(b) if a[n] != b[n])
print("only in baseline:", len(only_a)); [print("  ", n) for n in only_a]
print("only in current:", len(only_b)); [print("  ", n) for n in only_b]
print("status differences:", len(diff)); [print("  ", n, a[n], b[n]) for n in diff]
ok = not only_a and not only_b and not diff and len(a) == len(b)
print("RESULT:", "IDENTICAL" if ok else "DIFFERENT")
sys.exit(0 if ok else 1)
