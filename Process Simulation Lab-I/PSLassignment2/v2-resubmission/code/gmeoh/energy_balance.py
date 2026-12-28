"""Energy balance (statement Section 20 module energy_balance): unit list with streams, heat and work; duties; closure.

Sign convention: Q > 0 heat INTO the unit; W > 0 work INTO the unit. Every heat term carries the temperature of the
boundary where it crosses (used by the entropy balance): cooling water at its mean temperature, steam at its
saturation temperature, process-process heat at the receiving (colder) side.
"""
import numpy as np

from .material_balance import make_stream, scale_stream
from . import unit_ops as uo
from . import utilities_model as ut


def side_reboiler(pr, c, mb):
    """Alt B: reactor effluent S9 heats the column bottoms (E-303B) before the CW cooler E-202."""
    S = mb["streams"]; col = mb["column"]; f = mb["scale"]
    S9 = S["S9"]
    if c["steam.reboiler_from_effluent"] < 0.5:
        return None, 0.0
    T_out = col["T_B"] + c["separation.dTmin"]
    if S9["T"] <= T_out + 1e-6:
        return None, 0.0
    b = make_stream(pr, "S9b", "Effluent after side reboiler E-303B", S9["n"] / f, T_out, S9["P"], "flash")
    b = scale_stream(b, f)
    Q = S9["H"] - b["H"]
    Qr = col["Qr"] * f
    if Q > Qr:            # cap at the reboiler need
        h = (S9["H"] - Qr) / S9["N"]
        fl = uo.ph_flash(pr, h, S9["P"], S9["n"] / S9["N"], T_out, S9["T"])
        b = scale_stream(make_stream(pr, "S9b", "Effluent after side reboiler E-303B", S9["n"] / f, fl["T"], S9["P"], "flash"), f)
        Q = S9["H"] - b["H"]
    return b, Q


def build(pr, c, mb):
    """Returns utilities, units (with streams, Q, W) and duty table, all at plant scale (W, mol/s)."""
    S = dict(mb["streams"]); f = mb["scale"]; col = mb["column"]
    T_cw = 0.5 * (c["cooling_water.T_in"] + c["cooling_water.T_out"])
    S9b, Q_side = side_reboiler(pr, c, mb)
    hot_in_202 = "S9"
    if S9b is not None:
        S["S9b"] = S9b; hot_in_202 = "S9b"
    # ---------------- compressors (per stage, scaled)
    n1 = S["S1"]["N"]
    W101 = sum(st["w"] for st in mb["k101"]) * n1
    Q101 = sum(st["q_ic"] for st in mb["k101"]) * n1
    W102 = mb["k102"]["w"] * S["S3"]["N"] if mb["k102"] else 0.0
    W201 = mb["k201"]["w"] * S["S13"]["N"]
    # turndown: anti-surge spill-back keeps each compressor at its minimum flow; the extra work leaves via a CW cooler
    spill = {"K-101": 0.0, "K-102": 0.0, "K-201": 0.0}
    des = c.get("_design")
    if des:
        mf = c["compressors.min_flow"]
        w101 = sum(st["w"] for st in mb["k101"])
        spill["K-101"] = max(mf * des["N_K101"] - n1, 0.0) * w101
        if mb["k102"]:
            spill["K-102"] = max(mf * des["N_K102"] - S["S3"]["N"], 0.0) * mb["k102"]["w"]
        spill["K-201"] = max(mf * des["N_K201"] - S["S13"]["N"], 0.0) * mb["k201"]["w"]
        W101 += spill["K-101"]; W102 += spill["K-102"]; W201 += spill["K-201"]
    # ---------------- reactor, exchangers, column
    Q_R = S["S8"]["H"] - S["S7"]["H"]
    Q201 = S["S7"]["H"] - S["S6"]["H"]
    Q202 = S["S10"]["H"] - S[hot_in_202]["H"]
    Qc = col["Qc"] * f; Qr = col["Qr"] * f; Q301 = col["Q301"] * f
    Q304 = S["S21"]["H"] - S["S20b"]["H"]
    # ---------------- utilities
    ely = ut.electrolyser(pr, c, S["S3"])
    steam = ut.steam_system(pr, c, -Q_R, Qr, Q_side)
    pmp = ut.pumps(pr, c, {"column": col, "scale": f, "streams": S}, steam)
    W_pumps = sum(p["P_shaft"] for p in pmp)
    cwd = {"K-101 intercoolers": -Q101, "E-202": -Q202, "E-302 condenser": Qc,
           "E-304": -Q304, "Electrolyser stack cooling": -ely["Q"]}
    if sum(spill.values()) > 0:
        cwd["Anti-surge spill-back coolers"] = sum(spill.values())
    cw = ut.cooling_water(c, cwd)
    T_mp, T_lp = steam["T_mp"], steam["T_lp"]
    units = []

    def U(tag, name, ins, outs, Q=(), W=0.0, xin=(), xout=()):
        units.append({"tag": tag, "name": name, "in": list(ins), "out": list(outs), "Q": list(Q), "W": W,
                      "xin": list(xin), "xout": list(xout)})
    Mw = pr.MW[3]
    U("EL-101", "PEM electrolyser", [], ["S3"], [("to cooling water", ely["Q"], T_cw)], ely["W"],
      xin=[("Demineralised water", ely["n_water"], ely["h_w"], ely["s_w"], {"H": 2, "O": 1})],
      xout=[("O2 by-product", ely["n_o2"], ely["h_o2"], ely["s_o2"], {"O": 2}),
            ("Water reject", ely["n_drain"], ely["h_drain"], ely["s_drain"], {"H": 2, "O": 1})])
    sp = lambda k: [("anti-surge spill-back cooler to CW", -spill[k], T_cw)] if spill[k] > 0 else []
    U("K-101", "CO2 compressor, %d stages + intercoolers" % len(mb["k101"]), ["S1"], ["S2"],
      [("intercoolers to CW", Q101, T_cw)] + sp("K-101"), W101)
    if mb["k102"]:
        U("K-102", "H2 compressor", ["S3"], ["S4"], sp("K-102"), W102)
    else:
        U("K-102", "H2 (no compression needed)", ["S3"], ["S4"], [], 0.0)
    U("M-201", "Loop gas mixer", ["S2", "S4", "S5"], ["S6"])
    U("E-201", "Feed-effluent exchanger", ["S6", "S8"], ["S7", "S9"])
    U("R-201", "Boiling-water methanol reactor", ["S7"], ["S8"], [("to steam drum", Q_R, T_mp)])
    if S9b is not None:
        U("E-303B", "Side reboiler on reactor effluent", ["S9"], ["S9b"], [("to column bottoms", -Q_side, col["T_B"])])
    U("E-202", "Loop cooler (CW)", [hot_in_202], ["S10"], [("to CW", Q202, T_cw)])
    U("V-201", "HP separator + purge split", ["S10"], ["S12", "S13", "S14"])
    U("K-201", "Recycle compressor", ["S13"], ["S5"], sp("K-201"), W201)
    U("V-202", "Let-down valve + LP flash drum", ["S14"], ["S15", "S16"])
    U("E-301", "Feed/bottoms interchanger", ["S16", "S20"], ["S17", "S20b"])
    qcol = [("reboiler (LP steam)", Qr - Q_side, T_lp), ("condenser to CW", -Qc, T_cw)]
    if Q_side > 0:
        qcol.append(("side reboiler (effluent)", Q_side, col["T_B"]))
    U("T-301", "Methanol column with condenser and reboiler", ["S17"], ["S18", "S19", "S20"], qcol)
    U("E-304", "Wastewater cooler (CW)", ["S20b"], ["S21"], [("to CW", Q304, T_cw)])
    mp, lp = steam["mp"], steam["lp"]
    xin = [("Boiler feed water", steam["n_mp"] + steam["n_bd"], steam["h_bfw"], steam["s_bfw"], {"H": 2, "O": 1})]
    xout = [("Blowdown", steam["n_bd"], mp["hf"], mp["sf"], {"H": 2, "O": 1}),
            ("Reboiler condensate", steam["n_lp"], lp["hf"], lp["sf"], {"H": 2, "O": 1})]
    s_lp_in = _s_lp(pr, steam)
    if steam["n_import"] > 0:
        xin.append(("Imported LP steam", steam["n_import"], steam["h_lp_in"], s_lp_in, {"H": 2, "O": 1}))
    if steam["n_export"] > 0:
        xout.append(("Exported MP steam", steam["n_export"], mp["hg"], mp["sg"], {"H": 2, "O": 1}))
    U("U-400", "Steam system (drum D-401, let-down%s, reboiler steam side)" % (" turbine" if c["steam.turbine"] >= 0.5 else " valve"),
      [], [], [("from R-201", -Q_R, T_mp), ("to T-301 reboiler", -(Qr - Q_side), T_lp)],
      steam["W_turb"], xin=xin, xout=xout)
    # ---------------- closure
    for u in units:
        Hin = sum(S[k]["H"] for k in u["in"]) + sum(n * h for _, n, h, _, _ in u["xin"])
        Hout = sum(S[k]["H"] for k in u["out"]) + sum(n * h for _, n, h, _, _ in u["xout"])
        Qs = sum(q for _, q, _ in u["Q"])
        u["H_in"], u["H_out"], u["Q_sum"] = Hin, Hout, Qs
        u["closure_W"] = Hin + Qs + u["W"] - Hout
        ref = {"E-201": abs(Q201), "E-301": abs(col["Q301"] * f)}.get(u["tag"], 0.0)
        u["closure_rel"] = abs(u["closure_W"]) / max(abs(Qs) + abs(u["W"]), ref, 1.0e3)
    duties = [
        ("K-101 intercoolers", "Cooler", -Q101, "Cooling water"),
        ("E-201", "Feed-effluent exchanger", Q201, "Process-process"),
        ("R-201", "Reactor heat removal", -Q_R, "Raises MP steam"),
        ("E-202", "Loop cooler", -Q202, "Cooling water"),
        ("E-301", "Feed/bottoms interchanger", Q301, "Process-process"),
        ("E-302", "Column condenser", Qc, "Cooling water"),
        ("E-303", "Column reboiler (steam)", Qr - Q_side, "LP steam"),
        ("E-304", "Wastewater cooler", -Q304, "Cooling water"),
        ("EL-101 cooling", "Electrolyser heat rejection", -ely["Q"], "Cooling water"),
    ]
    if Q_side > 0:
        duties.insert(6, ("E-303B", "Side reboiler on effluent", Q_side, "Process-process"))
    power = [("EL-101", "Electrolyser", ely["W"]), ("K-101", "CO2 compressor", W101 / c["compressors.eta_motor"]),
             ("K-102", "H2 compressor", W102 / c["compressors.eta_motor"]),
             ("K-201", "Recycle compressor", W201 / c["compressors.eta_motor"])]
    for p in pmp:
        power.append((p["tag"], "Pump " + p["service"].split(",")[0], p["P_el"]))
    if steam["W_turb"] < 0:
        power.append(("ST-401", "Back-pressure steam turbine (generator 0.95)", steam["W_turb"] * 0.95))
    return {"streams": S, "units": units, "duties": duties, "power": power, "electrolyser": ely, "steam": steam,
            "pumps": pmp, "cw": cw, "Q_R": Q_R, "Q201": Q201, "Q202": Q202, "Q101": Q101, "W101": W101, "W102": W102,
            "W201": W201, "Qc": Qc, "Qr": Qr, "Q301": Q301, "Q304": Q304, "Q_side": Q_side, "T_cw": T_cw,
            "hot_in_202": hot_in_202, "spill": spill}


def _s_lp(pr, steam):
    """Entropy of the LP steam entering the reboiler (superheated after let-down or wet after the turbine)."""
    lp = steam["lp"]
    h = steam["h_lp_in"]
    if h <= lp["hg"]:
        x = (h - lp["hf"]) / (lp["hg"] - lp["hf"])
        return lp["sf"] + x * (lp["sg"] - lp["sf"])
    z = np.zeros(pr.n); z[3] = 1.0
    T = uo.gas_T_from_h(pr, h, steam["P_lp"], z, steam["T_lp"], 900.0)
    return pr.gas(T, steam["P_lp"], z)["s"]


def plant_balance(pr, eb):
    """Overall boundary: mass, element and energy closure (statement Sections 7 and 8)."""
    S = eb["streams"]; ely = eb["electrolyser"]
    ins = ["S1"]; outs = ["S12", "S15", "S18", "S19", "S21"]
    m_in = sum(S[k]["m"] for k in ins) + ely["m_water"]
    m_out = sum(S[k]["m"] for k in outs) + ely["m_o2"] + ely["n_drain"] * pr.MW[3]
    el = {"C": np.array([0, 1, 1, 0, 1, 0]), "H": np.array([2, 0, 0, 2, 4, 0]),
          "O": np.array([0, 2, 1, 1, 1, 0]), "N": np.array([0, 0, 0, 0, 0, 2])}
    elem = {}
    for e, a in el.items():
        i = sum(S[k]["n"] @ a for k in ins) + (ely["n_water"] * {"H": 2, "O": 1}.get(e, 0))
        o = sum(S[k]["n"] @ a for k in outs) + ely["n_o2"] * (2 if e == "O" else 0) + ely["n_drain"] * {"H": 2, "O": 1}.get(e, 0)
        elem[e] = {"in": i, "out": o, "rel": (i - o) / max(i, 1e-30)}
    eps = 100.0 * (m_in - m_out) / max(m_in, 1e-30)
    Hin = sum(S[k]["H"] for k in ins) + ely["n_water"] * ely["h_w"]
    Hout = sum(S[k]["H"] for k in outs) + ely["n_o2"] * ely["h_o2"] + ely["n_drain"] * ely["h_drain"]
    u4 = [u for u in eb["units"] if u["tag"] == "U-400"][0]
    W = sum(u["W"] for u in eb["units"])
    Hin += sum(n * h for _, n, h, _, _ in u4["xin"]); Hout += sum(n * h for _, n, h, _, _ in u4["xout"])
    Q_ext = sum(q for u in eb["units"] for name, q, _ in u["Q"]
                if ("CW" in name or "cooling" in name or "intercooler" in name or "spill" in name))
    E_res = Hin + Q_ext + W - Hout
    return {"m_in": m_in, "m_out": m_out, "eps_p": eps, "elements": elem, "H_in": Hin, "H_out": Hout,
            "Q_ext": Q_ext, "W": W, "E_res": E_res, "E_rel": abs(E_res) / max(abs(W), 1.0)}
