"""Write data/data_sheet.csv: every input and property-data item with value, unit, source and status (skill Section 0)."""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def short(v, n=160):
    s = json.dumps(v) if isinstance(v, (list, dict)) else str(v)
    return s if len(s) <= n else s[:n - 3] + "..."


def walk(prefix, d, rows):
    """Emit every dict that carries a 'value' (nested property database: salts.solar_salt.rho, costs.tank_ss_rate, ...)."""
    if isinstance(d, dict) and "value" in d:
        st = d.get("status", ""); src = d.get("source", "")
        if "(" in st:                                   # e.g. "SOURCED (ASME B36.10M, values from memory: UNVERIFIED)"
            st, extra = st.split("(", 1); st = st.strip(); src = (src + "; " if src else "") + extra.rstrip(")")
        rows.append(["property data", prefix, short(d["value"]), d.get("unit", ""), src, st, short(d.get("range", ""))])
        return
    if isinstance(d, dict) and "status" in d and "source" not in d and "(" in str(d["status"]) and not any(isinstance(v, dict) for v in d.values()):
        st, extra = d["status"].split("(", 1)
        rows.append(["property data", prefix, short({k: v for k, v in d.items() if k not in ("status", "_note")}), "",
                     d.get("_note", "") + "; " + extra.rstrip(")"), st.strip(), ""])
        return
    if isinstance(d, dict) and ("n_fT" in d or ("K" in d and "source" in d)):   # Crane fitting: K = n f_T or fixed K
        val = "K = %g f_T" % d["n_fT"] if "n_fT" in d else "K = %g" % d["K"]
        st = "ASSUMED" if d["source"].startswith("ASSUMED") else "SOURCED"
        rows.append(["property data", prefix, val, "-", d["source"], st, ""])
        return
    if isinstance(d, dict):
        if "status" in d and "source" not in d and not any(isinstance(v, dict) for v in d.values()):
            rows.append(["property data", prefix, short({k: v for k, v in d.items() if k not in ("status", "_note")}), "",
                         d.get("_note", ""), d.get("status", ""), ""])
            return
        for k, v in d.items():
            if not k.startswith("_"):
                walk("%s.%s" % (prefix, k) if prefix else k, v, rows)
    elif prefix.endswith(("name",)):
        return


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
    walk("", db, rows)
    out = os.path.join(HERE, "data_sheet.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["group", "quantity", "value", "unit", "source / note", "status", "range"])
        w.writerows(rows)
    print("data_sheet.csv: %d rows" % len(rows))


if __name__ == "__main__":
    main()
