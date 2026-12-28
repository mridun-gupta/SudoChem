"""Write data/data_sheet.csv (group, quantity, symbol, value, unit, source, status, note) from default_case.json and
property_database.json. Every input of the program appears once with its status (GIVEN, SOURCED, CHOSEN, ASSUMED)."""
import csv, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SYM = {"F": "F", "z": "z_{i}", "T": "T", "P": "P", "spec": "-", "recovery": "R_{EtOH}", "model": "-", "eta": "η_{p}",
       "eta_motor": "η_{m}", "P_steam": "P_{st}", "dP": "Δp", "U_preheat": "U_{pre}", "U_boil": "U_{boil}", "U": "U",
       "T_cw_in": "T_{cw,in}", "T_cw_out": "T_{cw,out}", "K_SB": "K_{SB}", "flood": "f_{flood}", "t_hold": "t_{hold}",
       "t_surge": "t_{surge}", "steam_price": "c_{st}", "cw_price": "c_{cw}", "elec_price": "c_{el}", "hours": "t_{op}",
       "CEPCI_ref": "I_{2001}", "CEPCI_now": "I_{now}", "USD_INR": "e", "rate": "i", "life": "n", "contingency": "f_{c}"}


def main():
    case = json.load(open(os.path.join(HERE, "default_case.json"), encoding="utf-8"))
    db = json.load(open(os.path.join(HERE, "property_database.json"), encoding="utf-8"))
    rows = []
    for grp, items in case.items():
        if not isinstance(items, dict):
            continue
        for k, x in items.items():
            if isinstance(x, dict) and "value" in x:
                rows.append([grp, x.get("label", k), SYM.get(k, k), json.dumps(x["value"]) if isinstance(x["value"], list) else x["value"],
                             x.get("unit", ""), x.get("source", "default_case.json"), x.get("status", ""), x.get("note", "")])
    comps = db["components"]
    for key, unit in (("MW", "g/mol"), ("Tc", "K"), ("Pc", "Pa"), ("omega", "-")):
        d = db[key]
        vals = d.get("value", d.get("values"))
        for i, c in enumerate(comps):
            rows.append(["property", "%s %s" % (key, c), key, vals[i] if isinstance(vals, list) else vals, d.get("unit", unit),
                         d.get("source", ""), d.get("status", ""), d.get("note", "")])
    for key in ("psat", "hvap", "cp_ig", "rho_liq", "nrtl", "srk"):
        d = db[key]
        rows.append(["property", key + " correlation", key, d.get("eq", ""), d.get("unit", ""), d.get("source", ""),
                     d.get("status", ""), d.get("range", d.get("note", ""))])
    with open(os.path.join(HERE, "data_sheet.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["group", "quantity", "symbol", "value", "unit", "source", "status", "note"]); w.writerows(rows)
    print("data_sheet.csv:", len(rows), "rows")


if __name__ == "__main__":
    main()
