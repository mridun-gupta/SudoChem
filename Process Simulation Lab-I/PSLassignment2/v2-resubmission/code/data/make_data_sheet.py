"""Write data/data_sheet.csv: every input and property-data item with value, unit, source and status (skill Section 0)."""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def short(v, n=160):
    s = json.dumps(v) if isinstance(v, (list, dict)) else str(v)
    return s if len(s) <= n else s[:n - 3] + "..."


def main():
    case = json.load(open(os.path.join(HERE, "default_case.json"), encoding="utf-8"))
    db = json.load(open(os.path.join(HERE, "property_database.json"), encoding="utf-8"))
    rows = []
    for sec, block in case.items():
        if not isinstance(block, dict):
            continue
        for key, d in block.items():
            if isinstance(d, dict) and "value" in d:
                rows.append(["design basis", "%s.%s" % (sec, key), short(d["value"]), d.get("unit", ""),
                             d.get("note", ""), d.get("status", ""), short(d.get("range", ""))])
    for key, d in db.items():
        if key.startswith("_") or not isinstance(d, dict):
            continue
        val = d.get("value", {k: v for k, v in d.items() if k not in ("source", "status", "eq", "unit", "range")})
        rows.append(["property data", key, short(val), d.get("unit", ""), d.get("source", ""), d.get("status", ""),
                     short(d.get("range", ""))])
    out = os.path.join(HERE, "data_sheet.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["group", "quantity", "value", "unit", "source / note", "status", "range"])
        w.writerows(rows)
    print("data_sheet.csv: %d rows" % len(rows))


if __name__ == "__main__":
    main()
