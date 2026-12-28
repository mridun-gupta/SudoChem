#!/usr/bin/env python3
"""P22b equation audit table: every Equation_Register EQ-ID -> implementing file:line (as read in P22b) and verdict.
Manual entries come from reading the code (P22b session); tagged entries are found by grep of 'EQ-<id>' in src.
Line numbers refer to 05_matlab/src as packaged on 2026-11-25 (verify with the SHA-256 list in this folder)."""
import csv, os, re, hashlib
R = os.path.abspath(os.path.dirname(__file__) + "/../.."); SRC = os.path.join(R, "05_matlab/src")
reg = list(csv.DictReader(open(os.path.join(R, "01_registers/Equation_Register.csv"))))
tags = {}
for d, _, fs in os.walk(SRC):
    for f in sorted(fs):
        if f.endswith(".m"):
            p = os.path.join(d, f)
            for i, l in enumerate(open(p, encoding="utf-8", errors="replace"), 1):
                for e in re.findall(r"EQ-[A-Z]+\d+(?:\.\d+)?[ab]?", l):
                    tags.setdefault(e, []).append(f"{os.path.relpath(p, SRC)}:{i}")
C, D, N, X = "CONSISTENT", "DEVIATION", "NOT IMPLEMENTED IN CODE", "NOT APPLICABLE"
M = {  # id: (location, verdict, note)
 "EQ-A5.2b": ("+hx/design.m:41,60", C, "A = NTU·Cmin/U (ε-NTU form, equivalent to Q = UAFΔT_lm)"),
 "EQ-A5.3": ("+hydraulics/pump_power.m:3; +hydraulics/pump_eval.m:23", C, "P_hyd = Δp·Q_v ≡ ρgQ_vH; P_shaft = P_hyd/η_p"),
 "EQ-A5.6a": ("+hx/design.m:60", C, "A_req = NTU·Cmin/U_o"),
 "EQ-S03": ("—", N, "error bound evaluated only in CALC-07 (0.19 %); not in code. Independent X-cpmid 0.193 %"),
 "EQ-S05": ("—", X, "no PCM case"),
 "EQ-V05": ("+vessel/size_storage.m:41", C, "P_bottom = P_design_g + ρ_c g H (design basis, full height, cold density)"),
 "EQ-V06": ("+vessel/size_storage.m:26; equipment_sizing.m:136", D, "p_op = psat(T_hot+ΔT_sub) satisfies EQ-V06 by construction; T_sat_op assigned, not computed (D22-08 confirmed)"),
 "EQ-V09": ("—", N, "no cool-down vacuum check found in src (grep 'vacuum': none); register maps to equipment_sizing.m"),
 "EQ-H02": ("+hydraulics/seg_dp.m:10", C, ""),
 "EQ-H03": ("+hydraulics/friction.m:8", C, "Re < 2300"),
 "EQ-H04": ("+hydraulics/friction.m:10,12-20", C, "Colebrook (Newton on 1/√f, |Δx|<1e-12) for Re ≥ 4000 — matches register; P23 overlay text 'Churchill all-regime' is WRONG (D22-05 reopened as P22b-03)"),
 "EQ-H05": ("+hydraulics/friction.m:10,28", C, "Haaland as check value f_check"),
 "EQ-H06": ("+hydraulics/friction.m:9,32-35", C, "Churchill only 2300–4000, flagged 'TRANSITIONAL'; Alt-2 register helper circuit.m:140 uses Colebrook in 2300–4000 without the flag"),
 "EQ-H07": ("+hydraulics/seg_dp.m:12", C, ""),
 "EQ-H08": ("+hydraulics/kfit.m:10", C, "3-K (Darby) with D in inches; KFIX table for entrance/exit/tee branch"),
 "EQ-H09": ("+hydraulics/seg_dp.m:17; +hydraulics/circuit.m:51,70", C, "lines ρgΔz; vessel column with mean density"),
 "EQ-H10": ("+hydraulics/circuit.m:48,67,93,121", C, "Q²-scaled HX/strainer; Alt-1/2 HX ×(μ/μ_ref)^0.2 (undocumented in register)"),
 "EQ-H11": ("+hydraulics/circuit.m:131-134", C, "Ergun with Re_p = ρud/(μ(1−ε)); validity for bimodal bed not established (OI-28)"),
 "EQ-H12": ("+hydraulics/system_curve.m:9", C, ""),
 "EQ-H13": ("+hydraulics/circuit.m:108; +hydraulics/pump_eval.m:11", C, "H = Δp_loop/(ρ_s g) on closed loop (velocity-head terms cancel)"),
 "EQ-H15": ("+hydraulics/pump_eval.m:24; +hydraulics/circuit.m:53", C, "NPSHa = (p_suction − p_v)/(ρg) + v²/2g; strainer on suction side"),
 "EQ-L02": ("+thermal/surface.m:38", C, "radiation as εσA(Ts⁴−Tsur⁴), Tsur = Ta − ΔT_sky for 'hup'"),
 "EQ-L03": ("+thermal/surface.m:18,37-38", C, "Ts by fzero (TolX 1e-10); wall steel resistance neglected (stated in CALC-08)"),
 "EQ-L05": ("+thermal/h_conv.m:34", C, ""),
 "EQ-L06": ("+thermal/h_conv.m:36", C, ""),
 "EQ-L07": ("+thermal/h_conv.m:21", C, "range flag Ra<1e4 or >1e11"),
 "EQ-L08": ("+thermal/h_conv.m:40", C, "n = 3, assisting"),
 "EQ-L10": ("+thermal/case_loss.m:13", C, "f_tb × body"),
 "EQ-X02": ("+hx/design.m:22,36", C, "F = NTU_cf/NTU_N (ε-NTU route, EQ-X05)"),
 "EQ-X03": ("+hx/effectiveness.m:6", C, ""),
 "EQ-X04": ("+hx/design.m:47", C, "outside-area referenced incl. wall ln term and both fouling factors"),
 "EQ-T02": ("—", N, "Wakao–Kaguei h_v not found; Alt-1 uses a fixed zone approach δ (+cycle/build.m:14)"),
 "EQ-E03": ("+cycle/run_cycle.m (sg_hxd, sg_tank_loss, sg_line_loss accumulators); entropy_exergy.m:72-74", C, "by source; Q_loss booked at T_a (27 °C), dead state 25 °C"),
 "EQ-E04": ("+cycle/run_cycle.m (sg_friction); entropy_exergy.m:73", C, "friction dissipation at tank temperature"),
 "EQ-E07": ("—", X, "∫ form/EOS used instead (entropy_exergy.m:48 Xs from tabulated h, s) — correct per register condition"),
 "EQ-E08": ("entropy_exergy.m:88,98", C, "heat exergy Q(1−T0/Ta); W_el as pure exergy"),
 "EQ-E09": ("entropy_exergy.m:121-122", C, "η_ex,KPI = X_use/(X_ch + W_el)"),
 "EQ-C02": ("—", N, "no capacity scaling in code; correlations C = a + bSⁿ (EQ-C07) used instead"),
 "EQ-C03": ("+cost/crf.m:3", C, "with i → 0 guard"),
 "EQ-C04": ("+cost/compute.m:57-59", C, "denominator E_use_cycle (= delivered 16 MWh, eb.E_use energy_balance.m:95) — D22-03 naming persists in code"),
 "EQ-C05": ("+cost/compute.m:29-45", C, "explicit C(1)…C(18) lines"),
 "EQ-C06": ("+cost/compute.m:46-54", C, "V(1..9) + F(1..6); downtime cost as memo MEMO_DT only (not in OPEX)"),
 "EQ-X05": ("+hx/effectiveness.m:7-12; +hx/design.m:20-23", C, ""),
 "EQ-X06": ("+hx/tube_side.m:6-9", C, "Petukhov f; Gnielinski; ΔP Np(fL/d+4)ρv²/2. Independently re-derived: ΔP within 0.11 % (X22-HX-dP)"),
 "EQ-X07": ("+hx/shell_side.m:6-12", C, "Kern; De constant 0.907 (= exact triangular-pitch derivation; some texts print 0.917); μ_w correction omitted"),
 "EQ-X08": ("equipment_sizing.m:336", C, "Kv = Q√(SG/ΔP)"),
 "EQ-U02": ("utilities_model.m:80", C, ""),
 "EQ-U03": ("utilities_model.m:164", C, ""),
 "EQ-U04": ("utilities_model.m:168", C, "E (MWh) × EF (t/MWh)"),
 "EQ-U05": ("—", N, "flash fraction not found in src (grep x_flash/h_fg: none)"),
 "EQ-C07": ("+cost/compute.m:23", C, ""),
 "EQ-C09": ("+cost/compute.m:30-40", C, ""),
 "EQ-C10": ("+cost/compute.m:58-59", C, "(FCI·CRF + OPEX)/(E_use·N·A·1000); independently re-derived (X22-LCOH)"),
 # tagged-but-deviating
 "EQ-T01": (None, D, "Register: Schumann two-phase PDE. Code: two well-mixed zones with approach δ (+cycle/build.m:2-5,14). Not implemented as registered"),
 "EQ-T03": (None, D, "Register: 1-D multi-node stratified tank. Code: two well-mixed zones (+cycle/build.m:4-5). Not implemented as registered; f_use is an input"),
 "EQ-T04": (None, D, "Register: per-segment two-node HTF↔concrete. Code: zone model with internal approach (entropy_exergy.m:126 note); not verified as registered"),
 "EQ-S06": (None, C, "energy_balance.m:56 E_nom = E_dis/[η(f_use − f_hold)]; E_use_cap = f_use·E_nom; but eb.E_use (l.95) = delivered — D22-03 symbol clash remains in code"),
 "EQ-S02": (None, C, "approximation not used (energy_balance.m:38 header)"),
 "EQ-A5.4": (None, C, "entropy_exergy.m:67 tank CV and :71 overall CV; sign Q into CV (loss enters +Q/Ta)"),
 "EQ-A5.5a": (None, C, "entropy_exergy.m:113; balance-form check :100,115"),
 "EQ-V10": (None, C, "+vessel/size_storage.m:42 UG-27(c)(1) form; head :43 UG-32(d) 2:1 form"),
 "EQ-V03": (None, C, "+vessel/size_storage.m:35 V_gross = (V_hot + ΔV_ext)/(1 − f_ullage)"),
 "EQ-V04": (None, C, "+vessel/size_storage.m:33"),
 "EQ-A7.12": (None, C, "material_balance.m:63,72; Alt-1/2 medium term from flows not inventory state (P22b-08)"),
 "EQ-L09": (None, C, "+thermal/foundation.m:6 S = 2D disk shape factor"),
 "EQ-L11": (None, C, "+thermal/cooldown.m:16 ode45 RelTol 1e-8"),
 "EQ-L04": (None, C, "+thermal/h_conv.m:16"),
 "EQ-L01": (None, C, "+thermal/surface.m:30 (cyl), :32 (plane, heads use one area for conduction and convection — small underestimate)"),
 "EQ-A5.1": ("material_balance.m:48-50,59-63", C, "per-period tank and overall CV with accumulation"),
 "EQ-A5.5b": ("entropy_exergy.m:98-100", C, "overall-CV exergy balance with accumulation"),
 "EQ-A5.6b": ("+vessel/size_storage.m:29-35", C, "V_working check only (CALC-07 CB.4); sizing uses mass route"),
 "EQ-V01": ("material_balance.m:46-47; +cycle/run_cycle.m:236", C, "zone masses updated per step"),
 "EQ-V02": ("+vessel/size_storage.m:32", C, "V = M/ρ(T,p)"),
 "EQ-H01": ("+hydraulics/seg_dp.m:9-10", C, "v = ṁ/(ρA)"),
 "EQ-H14": ("+hydraulics/pump_eval.m:22-25", C, "H_r = 1.10·H_max; P_shaft at (Q_max, H_r); P_in = P_shaft(normal)/η_m; IEC ≥ SF·P_shaft"),
 "EQ-X01": ("+hx/lmtd.m:4-7", C, "temperature-cross error; arithmetic mean if |ΔT1−ΔT2| ≤ 1e-9·max (register: 1e-6 K)"),
 "EQ-E01": ("entropy_exergy.m:67,71", C, "transient form with ΔS of CV"),
 "EQ-E05": ("entropy_exergy.m:128-132", C, "two-parcel adiabatic mixing of the transition-zone mass; reported separately (ex.strat), not in XD_total"),
 "EQ-X10": ("entropy_exergy.m:97-100", C, ""),
 "EQ-C01": ("+cost/compute.m:10", C, "CEPCI ratio × LF × FX"),
 "EQ-C08": ("+cost/compute.m:10,23", C, ""),
 "EQ-A16.17": ("+cost/compute.m:29-45", C, "extended per EQ-C05"),
 "EQ-A17.12": ("+cost/compute.m:46-54", C, "by-product BYP = 0"),
 "EQ-S01": ("energy_balance.m:137; +vessel/size_storage.m:28-29", C, "m[h(T_hot)−h(T_cold)] from EOS table"),
 "EQ-S07": ("energy_balance.m:100", C, "η_st = E_dis/E_ch; η_rt = E_use(delivered)/E_ch"),
}

rows = []
for r in reg:
    e = r["Eq ID"]; t = tags.get(e, [])
    if e in M:
        loc, ver, note = M[e]
        if loc is None: loc = "; ".join(t[:3]) + (" …" if len(t) > 3 else "")
    elif t:
        loc, ver, note = "; ".join(t[:3]) + (" …" if len(t) > 3 else ""), "TAG LOCATED — BODY NOT REVIEWED IN P22b", ""
    else:
        loc, ver, note = "—", "NOT LOCATED", ""
    rows.append({"Eq ID": e, "Register module": r["MATLAB module"], "Implementing location (file:line, src/)": loc, "P22b verdict": ver, "Note": note})
out = os.path.join(R, "06_tests/audit/P22b_Equation_Audit.csv")
with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open(os.path.join(R, "06_tests/audit/P22b_src_sha256.txt"), "w") as fh:
    for d, _, fs in sorted(os.walk(SRC)):
        for f in sorted(fs):
            if f.endswith(".m"):
                p = os.path.join(d, f); fh.write(hashlib.sha256(open(p, "rb").read()).hexdigest() + "  " + os.path.relpath(p, SRC) + "\n")
from collections import Counter
print(Counter(r["P22b verdict"].split(" (")[0] for r in rows)); print(out)
