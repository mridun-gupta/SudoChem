"""Energy and mass balances with closure (statement Section 20 module energy_balance; Sections 7 and 8).

Design day (system = tanks + salt lines + pumps; the receiver absorbed heat and the steam-generator duty cross the
boundary):  sum E_in + W - sum E_out - dE_tanks = 0, with E_in = receiver absorbed heat + pump shaft work + immersion
heat and E_out = steam-generator duty + tank, vent and line losses (+ the receiver-circuit fill/drain energy).
Mass: each tank dM/dt = sum m_in - sum m_out; salt is conserved (make-up and purge are annual quantities).
The closure of a balance whose terms come from the same time integration is a bookkeeping check; the independent
checks are the hand calculation (verification/) and the cyclic periodicity (state after 24 h = state at 0 h).
Design point: stream table S1-S15 and the energy balance of every unit at peak charge + full discharge.
"""
import math

G = 9.80665


def build(P, day, dp):
    c, s = P["c"], P["salt"]
    I = day["I"]
    two = day["concept"] == "two-tank"
    E_in = {"Receiver absorbed heat": I["E_rec"], "P-101 shaft work": I["W_sh_c"], "P-201 shaft work": I["W_sh_h"],
            "Immersion heaters": I["Q_heat_h"] + I["Q_heat_c"]}
    E_out = {"Steam-generator duty": I["E_sgs"], "Hot-tank loss" if two else "Thermocline-tank loss": I["Q_loss_h"],
             "Cold-tank loss": I["Q_loss_c"], "Vent air (both tanks)": I["Q_vent_h"] + I["Q_vent_c"],
             "Riser line loss": I["Q_pipe_riser"], "Downcomer line loss": I["Q_pipe_down"],
             "Hot line loss": I["Q_pipe_hot"], "Return line loss": I["Q_pipe_ret"],
             "Receiver-circuit fill/drain (net)": I["E_circ"]}
    if not two:
        E_out.pop("Cold-tank loss")
    sin, sout = sum(E_in.values()), sum(E_out.values())
    res = sin - sout - I["dE_tanks"]
    closure_E = res / sin
    # mass balance (day): tank by tank
    mass = []
    if two:
        dMh = I["m_rec"] - I["m_sgs"]
        mass.append(("T-201 hot tank", I["m_rec"], I["m_sgs"], 0.0))
        mass.append(("T-101 cold tank", I["m_sgs"] + I["m_drain"], I["m_rec"] + I["m_fill"], 0.0))
    else:
        mass.append(("TK-301 thermocline tank", I["m_rec"] + I["m_sgs"], I["m_rec"] + I["m_sgs"], 0.0))
    mass.append(("Receiver circuit (fill/drain)", I["m_fill"], I["m_drain"], 0.0))
    mass.append(("Hot-tank vent (air)", I["air_in_h"], I["air_out_h"], I["air_in_h"] - I["air_out_h"]))
    mass.append(("Cold-tank vent (air)", I["air_in_c"], I["air_out_c"], I["air_in_c"] - I["air_out_c"]))
    mass_rows = []
    worst = 0.0
    for name, mi, mo, dM in mass:
        cl = (mi - mo - dM) / max(mi, 1e-9)
        if "air" not in name:
            worst = max(worst, abs(cl))
        mass_rows.append({"name": name, "in": mi, "out": mo, "dM": dM, "closure": cl})
    # whole-system salt mass (cyclic: inventory returns to its start value)
    x0 = day["x0"]
    streams = stream_table(P, dp)
    units = unit_balances(P, dp)
    return {"E_in": E_in, "E_out": E_out, "dE_tanks": I["dE_tanks"], "residual": res,
            "closure": {"energy": closure_E, "mass": worst, "units_max": max(abs(u["rel"]) for u in units)},
            "mass_rows": mass_rows, "streams": streams, "units": units}


def stream_table(P, dp):
    """Design-point stream table (peak charge with full discharge)."""
    c, s = P["c"], P["salt"]; Pa = s.P_atm; air = P["air"]
    hc, hd = dp["hc"], dp["hd"]
    mr, ms = dp["m_rec"], dp["m_sgs"]
    Tc, Th, Lc, Lh = dp["Tc"], dp["Th"], dp["Lc"], dp["Lh"]
    zn = P["H_shell"] + 1.0; H = c["hydraulics.H_tower"]; zs = c["hydraulics.z_sgs"]
    w_c, w_h = dp["w_c"], dp["w_h"]
    T2 = s.T_from_h(s.hT(Tc) + G * Lc + w_c, hc["P_dis"], Tc)
    T8 = s.T_from_h(s.hT(Th) + G * Lh + w_h, hd["P_dis"], Th)
    frac_v = H / P["lens"]["down"]
    T5 = s.T_from_h(s.h(c["salt.T_hot"], hc["P_rec_out"]) + G * H - frac_v * dp["q_d"] / mr, hc["P_down_base"], c["salt.T_hot"])
    Tull_h = Th - c["tanks.dT_ullage"]; Tull_c = Tc - c["tanks.dT_ullage"]
    dV = (mr - ms) / s.rho(Th)
    m_air_h = max(dV, 0) * air.rho(Tull_h); m_air_c = max(dV, 0) * air.rho(c["site.T_amb"])
    yr = c["salt.makeup"] * P["M_tot"] / (c["plant.cycles"] * 86400.0)      # average over operating days
    pipes = P["pipes"]

    def vel(m, T, key):
        return m / (s.rho(T) * math.pi * pipes[key]["ID"] ** 2 / 4) if key else float("nan")
    rows = [
        ("S1", "Cold salt, T-101 bottom to P-101 suction", Tc, Pa + s.rho(Tc) * G * Lc, 0.0, mr, "L", None),
        ("S2", "P-101 discharge (grade)", T2, hc["P_dis"], 0.0, mr, "L", "riser"),
        ("S3", "Receiver inlet (tower top)", dp["T_rin"], hc["P_rec_in"], H, mr, "L", "riser"),
        ("S4", "Receiver outlet (TIC-101 set point)", c["salt.T_hot"], hc["P_rec_out"], H, mr, "L", "down"),
        ("S5", "Downcomer base, upstream of PV-102", T5, hc["P_down_base"], 0.0, mr, "L", "down"),
        ("S6", "Hot salt into T-201 (roof nozzle)", dp["T_hin"], Pa, zn, mr, "L", "down"),
        ("S7", "Hot salt, T-201 bottom to P-201 suction", Th, Pa + s.rho(Th) * G * Lh, 0.0, ms, "L", None),
        ("S8", "P-201 discharge (grade)", T8, hd["P_dis"], 0.0, ms, "L", "hot"),
        ("S9", "Steam-generator salt inlet", dp["T_si"], hd["P_sgs_in"], zs, ms, "L", "hot"),
        ("S10", "Steam-generator salt outlet", c["salt.T_cold"], hd["P_sgs_out"], zs, ms, "L", "ret"),
        ("S11", "Cold salt into T-101 (roof nozzle)", dp["T_cin"], Pa, zn, ms, "L", "ret"),
        ("S12", "T-201 vent air out (level rising)", Tull_h, Pa, P["H_shell"] + 3.0, m_air_h, "G", None),
        ("S13", "T-101 vent air in (level falling)", c["site.T_amb"], Pa, P["H_shell"] + 3.0, m_air_c, "G", None),
        ("S14", "Salt make-up (annual average)", 25 + 273.15, Pa, 0.0, yr, "S", None),
        ("S15", "Degraded salt / sludge purge (waste)", Tc, Pa, 0.0, yr, "L", None),
    ]
    out = []
    for tag, desc, T, Pp, z, m, ph, key in rows:
        d = {"tag": tag, "desc": desc, "T": T, "P": Pp, "z": z, "m": m, "phase": ph}
        if ph == "L":
            d.update({"rho": s.rho(T), "mu": s.mu(T), "cp": s.cp(T), "v": vel(m, T, key) if key else float("nan"),
                      "h": s.h(T, Pp) + G * z, "s": s.s(T), "ex": s.ex(T, Pp) + G * z})
        elif ph == "G":
            d.update({"rho": air.rho(T), "mu": air.mu(T), "cp": air.cp(T), "v": float("nan"), "h": float("nan"),
                      "s": float("nan"), "ex": float("nan")})
        else:
            d.update({"rho": 2000.0, "mu": float("nan"), "cp": float("nan"), "v": float("nan"), "h": float("nan"),
                      "s": float("nan"), "ex": float("nan")})
        out.append(d)
    return out


def unit_balances(P, dp):
    """Energy balance of every unit at the design point: in + Q + W - out (W), relative to the throughput energy."""
    c, s = P["c"], P["salt"]
    S = {r["tag"]: r for r in stream_table(P, dp)}
    mr, ms = dp["m_rec"], dp["m_sgs"]
    Lc, Lh = dp["Lc"], dp["Lh"]
    e_tank_c = s.hT(dp["Tc"]) + G * Lc; e_tank_h = s.hT(dp["Th"]) + G * Lh
    fv = c["hydraulics.H_tower"] / P["lens"]["down"]
    rows = [
        ("P-101", "Cold-salt pumps", mr * e_tank_c, 0.0, mr * dp["w_c"], mr * S["S2"]["h"]),
        ("L-1", "Riser (rack + tower)", mr * S["S2"]["h"], -dp["q_r"], 0.0, mr * S["S3"]["h"]),
        ("R-1", "Receiver (salt side)", mr * S["S3"]["h"], dp["Q_rec"], 0.0, mr * S["S4"]["h"]),
        ("L-2", "Downcomer (vertical)", mr * S["S4"]["h"], -fv * dp["q_d"], 0.0, mr * S["S5"]["h"]),
        ("PV-102", "Drag valve + rack to T-201", mr * S["S5"]["h"], -(1 - fv) * dp["q_d"], 0.0, mr * S["S6"]["h"]),
        ("P-201", "Hot-salt pumps", ms * e_tank_h, 0.0, ms * dp["w_h"], ms * S["S8"]["h"]),
        ("L-3", "Hot line to steam generator", ms * S["S8"]["h"], -dp["q_h"], 0.0, ms * S["S9"]["h"]),
        ("E-401", "Steam generator (salt side)", ms * S["S9"]["h"], -dp["Q_sgs"], 0.0, ms * S["S10"]["h"]),
        ("L-4", "Return line to T-101", ms * S["S10"]["h"], -dp["q_t"], 0.0, ms * S["S11"]["h"]),
    ]
    out = []
    for tag, name, ein, Q, W, eout in rows:
        r = ein + Q + W - eout
        out.append({"tag": tag, "name": name, "in": ein, "Q": Q, "W": W, "out": eout, "res": r,
                    "rel": r / max(abs(ein), 1.0)})
    return out
