"""FAIR 0.1.0. Local search over user-selected JSON sources."""
import json
import sys
from pathlib import Path


def strings(values):
    return (isinstance(values, list) and bool(values)
            and all(isinstance(v, str) and v.strip() for v in values))


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def search(policy, query=None):
    audit, excluded, candidates = [], [], {}
    try:
        path = Path(policy)
        p = read(path)
        terms = p["terms"] if query is None else query
        weights = p["priorities"]
        sources = p["sources"]
        if not strings(terms) or not strings(sources) or not strings(p["required"]):
            raise ValueError("Expected nonempty lists of terms, sources and required features")
        if (not isinstance(weights, dict) or not strings(list(weights))
                or any(type(w) is not int or w <= 0 for w in weights.values())):
            raise ValueError("Use positive integer feature weights")
        seen = set()
        for source in sources:
            file = (path.parent / source).resolve()
            if file in seen:
                raise ValueError("Duplicate source")
            seen.add(file)
            rows = read(file)
            if not isinstance(rows, list) or not rows:
                raise ValueError(f"Missing records in {source}")
            step = {"source": source, "records": len(rows), "matches": 0}
            audit.append(step)
            for row in rows:
                if not strings([row["id"], row["evidence"]]) or not strings(row["features"]):
                    raise ValueError("Invalid record")
                features = set(row["features"])
                if not all(t.casefold() in {f.casefold() for f in features} for t in terms):
                    continue
                step["matches"] += 1
                key = row["id"]
                evidence = {"id": key, "source": source, "evidence": row["evidence"]}
                if row.get("sponsored") is not False:
                    excluded.append(dict(evidence, reason="paid or unknown disclosure"))
                    continue
                candidates.setdefault(key, []).append((features, evidence))
        ranked = []
        for key, hits in candidates.items():
            facts = hits[0][0]
            missing = sorted(set(p["required"]) - facts)
            refs = [ref for _, ref in hits]
            if any(other != facts for other, _ in hits):
                excluded.append(dict(id=key, reason="conflicting features", records=refs))
            elif missing:
                excluded.append(dict(id=key, reason="missing requirements", missing=missing, records=refs))
            else:
                points = {f: w for f, w in weights.items() if f in facts}
                ranked.append(dict(id=key, score=sum(points.values()), points=points, records=refs))
        ranked.sort(key=lambda r: (-r["score"], r["id"]))
        return dict(status="complete", terms=terms, required=p["required"], priorities=weights,
                    steps=audit, ranked=ranked, excluded=excluded)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError) as err:
        return dict(status="blocked", error=str(err), steps=audit, ranked=[])


if __name__ == "__main__":
    result = search(sys.argv[1] if len(sys.argv) > 1 else "examples/policy.json",
                    sys.argv[2:] or None)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["status"] == "complete" else 2)
