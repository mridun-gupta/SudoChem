#!/usr/bin/env python3
"""
ENERGY-025 P22 (Rev B) — second independent recomputation, written in the P22b session from the governing equations
(Equation_Register.csv, CALC-07/09/11 definitions) and INPUT data only: config/*.json, data/tables/t66_src03.csv,
expected_outputs.csv. The MATLAB package code was read for the audit (instruction 1) but no MATLAB code was
translated into this file; numerical routes are chosen to differ where practical:

  Part 1  E-201 (Case A) tube-side rating from the engine's datasheet GEOMETRY only (N, Np, Nt, L, Ds):
          Re, Colebrook-smooth friction (engine: Petukhov), Gnielinski Nu, ΔP = N·Np·(fL/d + 4)·ρv²/2,
          area, and Q = U·A_req·F·LMTD arithmetic consistency of the datasheet.
  Part 2  Alt-1 (Cases B, C) capacity, bed, tank geometry, thermal expansion, bearing pressure (CALC-07 §1).
  Part 3  Alt-1 P-201 discharge circuit: pipe sizing by velocity rule, line friction (Colebrook by brentq,
          Churchill in 2300–4000), 3-K fittings, Ergun bed, distributors, strainer, static terms, pump head/power,
          with the E-201 oil-side ΔP taken from the engine run (stated).
  Part 4  Closure and consistency arithmetic on the engine run folders given on the command line
          (stream-table mass balance, Gouy–Stodola sum, η_rt, LCOH from KPI table).

Run:  python3 -I indep_p22b.py <run_dir_A> <run_dir_B> [<run_dir_C>]
      -> indep_p22b_results.csv next to this file; console log.
"""
import csv, json, math, os, sys, datetime
import numpy as np
from scipy.optimize import brentq
import CoolProp
from CoolProp.CoolProp import PropsSI

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ML = os.path.join(ROOT, "05_matlab")
OUT = os.path.join(HERE, "indep_p22b_results.csv")
g, K0 = 9.80665, 273.15
rows = []
EXP = {r["ID"]: float(r["Expected"]) for r in csv.DictReader(open(os.path.join(ROOT, "06_tests/Benchmark_Cases/expected_outputs.csv")))
       if r["Expected"] not in ("", "—")}


def rec(rid, qty, unit, indep, expected, tol_type, tol, note=""):
    if expected is None:
        status, dev = "INFO", ""
    else:
        dev = (indep - expected) / expected if tol_type == "rel" else indep - expected
        status = "PASS" if abs(dev) <= tol else "FAIL"
    rows.append(dict(ID=rid, Quantity=qty, Unit=unit, Independent=indep, Expected=expected, Tol_type=tol_type, Tol=tol,
                     Deviation=dev, Status=status, Note=note))
    print(f"{rid:<26s} {qty:<52s} indep={indep:<13.6g} exp={expected!s:<13.10s} {status} {note}")


def val(d):
    return d["value"] if isinstance(d, dict) and "value" in d else d


EB = {k: {kk: val(vv) for kk, vv in v.items()} for k, v in json.load(open(os.path.join(ML, "config/equipment_basis.json"))).items() if k != "meta"}
HN = json.load(open(os.path.join(ML, "config/hydraulic_network.json")))

# ------------------------------------------------------------------ T66 table (SRC-03 rows, as data)
T66 = np.array([l.strip().split(",") for l in open(os.path.join(ML, "data/tables/t66_src03.csv")) if l[0].isdigit()], dtype=float)
tT, tR, tCp, tK, tMu, tPv, tH = T66.T


def oil(T):
    """rho, h: linear in T; mu: ln(mu) linear in 1/T (table rule stated in the file header)."""
    rho = np.interp(T, tT, tR); h = np.interp(T, tT, tH)
    mu = math.exp(np.interp(1 / T, (1 / tT)[::-1], np.log(tMu)[::-1]))
    return rho, h, mu


# ------------------------------------------------------------------ Part 1: E-201 Case A tube side
print("\n== Part 1: E-201 (Case A) tube-side rating from datasheet geometry")
N_sh, Np, Nt, L, Ds = 3, 4, 184, 3.66, 0.372525                    # datasheet E-201 (run 20261125_111009_A)
DO, wall = EB["hx"]["tube_OD"], EB["hx"]["tube_wall"]; DI = DO - 2 * wall
p_op = PropsSI("P", "T", 220 + K0, "Q", 0, "Water")
dh_w = PropsSI("H", "T", 210 + K0, "P", 23.2e5, "Water") - PropsSI("H", "T", 150 + K0, "P", 23.2e5, "Water")
m_st = 2.0e6 / 0.98 / dh_w
Tm = 180 + K0
rho = PropsSI("D", "T", Tm, "P", 23.2e5, "Water"); mu = PropsSI("V", "T", Tm, "P", 23.2e5, "Water")
k_w = PropsSI("L", "T", Tm, "P", 23.2e5, "Water"); Pr = PropsSI("Prandtl", "T", Tm, "P", 23.2e5, "Water")
v = m_st / (rho * math.pi * DI ** 2 / 4 * Nt / Np); Re = rho * v * DI / mu
rec("X22-HX-Re", "E-201 tube Re (storage side)", "-", Re, 89648.3, "rel", 0.01, "datasheet value")
f_s = 1 / brentq(lambda x: x + 2 * math.log10(2.51 * x / Re), 1, 50) ** 2      # Colebrook, smooth
f_p = (0.790 * math.log(Re) - 1.64) ** -2
rec("X22-HX-f", "Smooth-tube friction: Colebrook vs Petukhov", "-", f_s, f_p, "rel", 0.03, "two smooth-tube laws")
dP = N_sh * Np * (f_s * L / DI + 4.0) * rho * v ** 2 / 2
rec("X22-HX-dP", "E-201 storage-side ΔP (tube, 3 shells × 4 passes)", "Pa", dP, 41412.5, "rel", 0.03,
    "independent route; engine value is the Case A hydraulic input (closes P22a gap)")
Nu = (f_s / 8) * (Re - 1000) * Pr / (1 + 12.7 * math.sqrt(f_s / 8) * (Pr ** (2 / 3) - 1))
rec("X22-HX-hi", "Tube-side h (Gnielinski)", "W/m2K", Nu * k_w / DI, None, "", "", "info")
A_inst = N_sh * Nt * math.pi * DO * L
rec("X22-HX-A", "Installed area N·Nt·π·DO·L", "m2", A_inst, 120.911, "rel", 0.001, "datasheet")
Q_chk = 1284.03 * (A_inst / 1.16) * 0.841535 * 17.8141
rec("X22-HX-Q", "Q = U·(A_inst/1.16)·F·LMTD from datasheet values", "W", Q_chk, 2.002e6, "rel", 0.01,
    "datasheet margin 16 % (rounded)")

# ------------------------------------------------------------------ Part 2: Alt-1 capacity and tank (Cases B, C)
print("\n== Part 2: Alt-1 capacity, bed and tank (CALC-07 §1 definitions)")
A1 = EB["vessel_alt1"]
Th, Tc = A1["T_hot"] + K0, A1["T_cold"] + K0
f_use, eta_dis, f_loss, t_hold = 0.69, 0.98, 0.02, 16.0
E_nom = 2.0e6 * 8 * 3600 / (eta_dis * (f_use - f_loss * t_hold / 24))
# solid: ∫(a + b·t[°C]) dT  — integrated numerically (Gauss–Legendre), not in closed form
xg, wg = np.polynomial.legendre.leggauss(6)
tc, th = Tc - K0, Th - K0
int_cp_s = sum(w * (A1["cp_s_a"] + A1["cp_s_b"] * (0.5 * (th - tc) * x + 0.5 * (th + tc))) for x, w in zip(xg, wg)) * 0.5 * (th - tc)
rho_oc, h_oc, _ = oil(Tc); rho_oh, h_oh, _ = oil(Th)
e_v = (1 - A1["eps"]) * A1["rho_solid"] * int_cp_s + A1["eps"] * rho_oc * (h_oh - h_oc)
V_bed = E_nom / e_v * (1 + A1["margin"])
for case in ("B", "C"):
    rec(f"{case}-E01", "Nominal stored energy E_nom", "MWh", E_nom / 3.6e9, EXP.get(f"{case}-E01"), "rel", 0.002)
    rec(f"{case}-V-e_v_kWh_m3", "Bed energy density", "kWh/m3", e_v / 3.6e6, EXP.get(f"{case}-V-e_v_kWh_m3"), "rel", 0.003)
    rec(f"{case}-V-V_bed", "Bed volume incl. margin", "m3", V_bed, EXP.get(f"{case}-V-V_bed"), "rel", 0.002)
best = None
for D in A1["D_candidates"]:
    Ar = math.pi * D ** 2 / 4; Hb = V_bed / Ar
    M_oil = A1["eps"] * V_bed * rho_oc + 2 * A1["H_plenum"] * Ar * rho_oc
    dV = (M_oil + A1["V_ext"] * rho_oc) * (1 / rho_oh - 1 / rho_oc)
    H_liq = Hb + 2 * A1["H_plenum"] + dV / Ar
    q = ((1 - A1["eps"]) * A1["rho_solid"] * Hb + A1["eps"] * rho_oc * Hb + 2 * A1["H_plenum"] * rho_oc) * g / 1e3 + A1["q_allow_steel"]
    ok = q <= A1["q_bearing_max"] and D <= A1["D_max"] and A1["HD_min"] <= Hb / D <= A1["HD_max"]
    if ok and (best is None or abs(Hb / D - 1) < abs(best["Hb"] / best["D"] - 1)):
        best = dict(D=D, Hb=Hb, H_liq=H_liq, H_shell=H_liq + A1["ullage"], q=q, M_oil=M_oil, dV=dV, Ar=Ar)
for case in ("B", "C"):
    rec(f"{case}-V-D", "Tank diameter (H/D closest to 1 within limits)", "m", best["D"], EXP.get(f"{case}-V-D"), "abs", 0)
    rec(f"{case}-V-H_bed", "Bed height", "m", best["Hb"], EXP.get(f"{case}-V-H_bed"), "rel", 0.002)
    rec(f"{case}-V-H_shell", "Shell height", "m", best["H_shell"], EXP.get(f"{case}-V-H_shell"), "rel", 0.002)
    rec(f"{case}-V-filler_t", "Filler mass", "t", (1 - A1["eps"]) * A1["rho_solid"] * V_bed / 1e3, EXP.get(f"{case}-V-filler_t"), "rel", 0.003)
    rec(f"{case}-V-oil_t", "Oil in tank (bed + plenums, cold)", "t", best["M_oil"] / 1e3, EXP.get(f"{case}-V-oil_t"), "rel", 0.003)
    rec(f"{case}-V-dV_oil", "Oil thermal expansion", "m3", best["dV"], EXP.get(f"{case}-V-dV_oil"), "rel", 0.01)
    rec(f"{case}-V-bearing_kPa", "Foundation bearing pressure", "kPa", best["q"], EXP.get(f"{case}-V-bearing_kPa"), "rel", 0.005)

# ------------------------------------------------------------------ Part 3: Alt-1 P-201 circuit (Case B)
print("\n== Part 3: Alt-1 P-201 discharge circuit (Case B)")
HY = EB["hydraulics"]
pipe = {r[0]: ((r[1] - 2 * r[2]) / 1e3) for r in HN["pipe"]["rows"]}
K3 = {r[0]: r[1:] for r in HN["K3"]["rows"]}; KF = {r[0]: r[1] for r in HN["KFIX"]["rows"]}
m_n = 2.0e6 / eta_dis / (h_oh - h_oc)
rec("X22-B-mdot", "Alt-1 discharge oil flow", "kg/s", m_n, None, "", "", "info")


def fric_factor(Re, rr):
    if Re < 2300:
        return 64 / Re
    if Re < 4000:                                                  # Churchill (1977), flagged transitional
        A = (2.457 * math.log(1 / ((7 / Re) ** 0.9 + 0.27 * rr))) ** 16; B = (37530 / Re) ** 16
        return 8 * ((8 / Re) ** 12 + (A + B) ** -1.5) ** (1 / 12)
    return 1 / brentq(lambda x: x + 2 * math.log10(rr / 3.7 + 2.51 * x / Re), 1, 50) ** 2


def Ksum(fits, Re, D):
    s = 0.0
    for f in fits:
        if f["type"] in K3:
            K1, Ki, Kd = K3[f["type"]]; s += f["n"] * (K1 / Re + Ki * (1 + Kd / (D / 0.0254) ** 0.3))
        else:
            s += f["n"] * KF[f["type"]]
    return s


H_bed = best["Hb"]
z = dict(z_hx=HY["z_hx"], z_pump=HY["z_pump"], z_botd1=HY["z_alt1_bot"],
         z_topd1=HY["z_alt1_floor"] + A1["H_plenum"] + H_bed + HY["z_alt1_dist_offset"], z_surf1=HY["z_alt1_floor"] + best["H_liq"])
dz = {"L-201": z["z_hx"] - z["z_topd1"], "L-202": z["z_pump"] - z["z_hx"], "L-203": z["z_botd1"] - z["z_pump"]}
segs = [s for s in HN["network"]["Alt-1"] if "P-201" in s["circuit"]]


def circuit(scale, Tover=None):
    m = m_n * scale; fr = st = 0.0; vs = vd = 0.0; out = {}
    for s in segs:
        r_d, _, _ = oil(s["T_C"] + K0)                              # sizing at the line design temperature
        for nps in s["candidates"]:                                 # first size meeting the velocity limit at 1.25×
            D = pipe[nps]; vlim = HY["v_suction_max"] if s["service"] == "suction" else HY["v_discharge_max"]
            if m_n * HY["case_max"] / r_d / (math.pi * D ** 2 / 4) <= vlim: break
        T = (Tover or (s["T_C"] + K0)); r_, _, mu_ = oil(T)
        v = m / r_ / (math.pi * D ** 2 / 4); Re = r_ * v * D / mu_
        fr += (fric_factor(Re, HY["roughness"] / D) * s["L"] / D + Ksum(s["fittings"], Re, D)) * r_ * v ** 2 / 2
        st += r_ * g * dz[s["tag"]]
        if s["service"] == "suction": vs = max(vs, v)
        else: vd = max(vd, v)
        out[s["tag"]] = nps
    return m, fr, st, vs, vd, out


rho_h, _, _ = oil(Th); rho_c, _, _ = oil(Tc); rho_v = 0.5 * (rho_h + rho_c)
rho_b, _, mu_b = oil(HY["bed_T"] + K0)


def ergun(m):
    At = math.pi * best["D"] ** 2 / 4; u = m / (rho_b * At); e = A1["eps"]; dpp = HY["dp_ergun"]
    return (150 * mu_b * (1 - e) ** 2 * u / (e ** 3 * dpp ** 2) + 1.75 * rho_b * (1 - e) * u ** 2 / (e ** 3 * dpp)) * H_bed


def distributor(rho_, m):
    D = pipe[HY["diffuser_nps_alt1"]]; v = m / (rho_ * math.pi * D ** 2 / 4); return HY["K_diffuser"] * rho_ * v ** 2 / 2


m, fr, st_l, vs, vd, sizes = circuit(1.0)
rec("B-H-P201-fric", "Line friction + fittings (normal)", "kPa", fr / 1e3, EXP["B-H-P201-fric"], "rel", 0.005, f"NPS {sizes}")
st_v = rho_v * g * (z["z_surf1"] - z["z_botd1"]) + rho_h * g * (z["z_topd1"] - z["z_surf1"])
rec("B-H-P201-st", "Static: lines + vessel column (normal)", "kPa", (st_l + st_v) / 1e3, EXP["B-H-P201-st"], "abs", 0.05)
bed = ergun(m_n); dist = distributor(rho_c, m_n) + distributor(rho_h, m_n); stn = HY["dp_strainer"] * 1e5
eq_known = bed + dist + stn
rec("X22-B-bed", "Ergun bed ΔP at normal flow (230 °C)", "kPa", bed / 1e3, None, "", "", "Ergun outside validated range for bimodal bed (OI-28)")
hx_B = EXP["B-H-P201-eq"] * 1e3 - eq_known                         # implied E-201 oil-side ΔP
rec("X22-B-hx-implied", "Implied E-201 oil-side ΔP = eq − (bed+distributors+strainer)", "kPa", hx_B / 1e3, None, "", "",
    "compare with engine E201_dp_storage_kPa (Part 4)")
dp_n = fr + st_l + st_v + EXP["B-H-P201-eq"] * 1e3
rec("B-H-P201-dp-N", "Circuit Δp normal (eq term from benchmark)", "kPa", dp_n / 1e3, EXP["B-H-P201-dp-N"], "rel", 0.005)
m_x, fr_x, st_x, vs_x, vd_x, _ = circuit(HY["case_max"])
rec("B-H-P201-vs", "Max suction velocity at 1.25×", "m/s", vs_x, EXP["B-H-P201-vs"], "rel", 0.005)
rec("B-H-P201-vd", "Max discharge velocity at 1.25×", "m/s", vd_x, EXP["B-H-P201-vd"], "rel", 0.005)
eq_x = ergun(m_x) + distributor(rho_c, m_x) + distributor(rho_h, m_x) + stn * HY["case_max"] ** 2 + hx_B * HY["case_max"] ** 2
dp_x = fr_x + st_x + st_v + eq_x
rec("B-H-P201-dp-Mx", "Circuit Δp max (E-201 ΔP scaled Q²)", "kPa", dp_x / 1e3, EXP["B-H-P201-dp-Mx"], "rel", 0.01,
    "Ergun recomputed at 1.25× (not Q²)")
H_n = dp_n / (rho_c * g); H_r = HY["head_margin"] * dp_x / (rho_c * g)
rec("B-H-P201-H", "Head normal", "m", H_n, EXP["B-H-P201-H"], "rel", 0.005)
rec("B-H-P201-Hr", "Rated head 1.10·H(max)", "m", H_r, EXP["B-H-P201-Hr"], "rel", 0.01)
Ps = m_x / rho_c * rho_c * g * H_r / HY["eta_pump"]
rec("B-H-P201-Ps", "Shaft power at rated point", "kW", Ps / 1e3, EXP["B-H-P201-Ps"], "rel", 0.01)
rec("B-H-P201-mot-rule", "Min IEC motor ≥ SF·P_shaft", "kW", next(x for x in HY["IEC"] if x >= HY["SF"] * Ps / 1e3),
    EXP["B-H-P201-mot-rule"], "abs", 0)
# trend: Ergun ΔP vs flow exponent between Darcy (1) and Forchheimer (2) regimes
s1 = math.log(ergun(1.25 * m_n) / ergun(0.3 * m_n)) / math.log(1.25 / 0.3)
rec("TR22-ERG", "Ergun ΔP ∝ Qⁿ, n in [1, 2]", "-", s1, 1.5, "abs", 0.5)

# ------------------------------------------------------------------ Part 4: closures on engine run folders
print("\n== Part 4: closure/consistency arithmetic on engine outputs")
for rd in sys.argv[1:]:
    if not os.path.isdir(rd):
        print("missing run dir", rd); continue
    cs = os.path.basename(rd).split("_")[2]
    st = {r["stream"]: r for r in csv.DictReader(open(os.path.join(rd, "tables/stream_table.csv")))}
    mm = lambda k: float(st[k]["mass_per_cycle"]) if k in st and st[k]["mass_per_cycle"] not in ("", "-", "kg/cycle") else 0.0
    m_in = mm("S-103") + mm("S-202") + mm("M-704") + mm("U-601"); m_out = mm("S-104") + mm("S-201") + mm("V-702") + mm("W-703")
    rec(f"{cs}-X22-mass", "Storage CV: (Σin − Σout)/Σin over a cyclic-steady cycle", "%", 100 * (m_in - m_out) / m_in, 0.0, "abs", 0.01,
        "from stream_table.csv (dM = 0 at CSS assumed)")
    xs = [r for r in csv.DictReader(open(os.path.join(rd, "tables/exergy_by_source.csv")))][1:]
    tot = [float(r["X_destroyed"]) for r in xs if r["source"].startswith("TOTAL")][0]
    srcs = sum(float(r["X_destroyed"]) for r in xs if not r["source"].startswith(("TOTAL", "eta")))
    rec(f"{cs}-X22-XDsum", "Σ Ė_D by source = total (Gouy–Stodola table)", "MWh", srcs, tot, "rel", 1e-6)
    rec(f"{cs}-X22-XDsign", "Every Ė_D source ≥ 0", "bool",
        float(all(float(r["X_destroyed"]) >= 0 for r in xs if not r["source"].startswith(("TOTAL", "eta")))), 1.0, "abs", 0)
    eb = {r["term"]: r for r in csv.DictReader(open(os.path.join(rd, "tables/energy_balance.csv")))}
    E = lambda k: float(eb[k]["value"])
    rec(f"{cs}-X22-eta_rt", "η_rt = E_use/E_ch (arithmetic)", "-", E("E_use") / E("E_ch"), E("eta_rt"), "rel", 1e-6)
    rec(f"{cs}-E06", "η_rt vs frozen benchmark", "-", E("eta_rt"), EXP.get(f"{cs}-E06"), "abs", 0.002)
    rec(f"{cs}-X22-closure", "Engine energy closure (max rel.)", "-", E("closure_max_rel"), 0.0, "abs", 1e-3)
    kpi = json.load(open(os.path.join(rd, "results.json")))["kpi"]
    CRF = 0.1 * 1.1 ** 25 / (1.1 ** 25 - 1)
    lcoh = (kpi["FCI_towler_crore"] * 1e7 * CRF + kpi["OPEX_towler_lakh"] * 1e5) / (kpi["E_use_MWh"] * 300 * 0.95 * 1e3)
    rec(f"{cs}-X22-LCOH", "LCOH = (FCI·CRF + OPEX)/(E_del·N·A)", "INR/kWh", lcoh, kpi["LCOH_towler"], "rel", 1e-4)
    if cs == "B":
        rec("B-X22-E201dp", "Implied E-201 oil-side ΔP (Part 3) vs engine KPI", "kPa", hx_B / 1e3, kpi["E201_dp_storage_kPa"], "rel", 0.005,
            "closes the circuit: independent bed/distributors/strainer + engine E-201 = benchmark equipment term")
    else:
        rec(f"{cs}-X22-E201dp", "E-201 storage-side ΔP (engine KPI)", "kPa", kpi["E201_dp_storage_kPa"], None, "", "", "info")

with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
n_p = sum(r["Status"] == "PASS" for r in rows); n_f = sum(r["Status"] == "FAIL" for r in rows)
print(f"\nRun {datetime.datetime.now().isoformat(timespec='seconds')} | Python {sys.version.split()[0]} | CoolProp {CoolProp.__version__} | numpy {np.__version__}")
print(f"SUMMARY: {len(rows)} checks, {n_p} PASS, {n_f} FAIL, {len(rows) - n_p - n_f} INFO -> {OUT}")
