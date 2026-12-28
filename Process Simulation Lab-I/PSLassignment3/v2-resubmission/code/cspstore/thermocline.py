"""Alternative A: single-tank thermocline storage with a quartzite-rock filler bed (statement Section 2: alternatives).

1-D two-phase (Schumann) model of the packed bed, N cells from the top (i = 0) to the bottom:
  fluid   eps rho_f cp_f (dT_f/dt + u_i dT_f/dz) = h_v (T_s - T_f) - q_wall
  solid   (1 - eps) rho_s cp_s dT_s/dt           = h_v (T_f - T_s)
  h_v = 6 (1 - eps) h_p / d_p ;  Wakao-Kaguei  Nu_p = 2 + 1.1 Re_p^0.6 Pr^(1/3)
Numerics (energy conserved exactly): first-order upwind advection of the fluid enthalpy h_T(T_f) with CFL <= 0.9
(sub-steps), then exact exponential relaxation of the fluid-solid temperature difference, energy given back to the
solid so that the cell energy is unchanged. Net flow w = m_rec - m_sgs: downward when charging. The steam generator
draws from the top (or directly from the receiver stream when w > 0); the receiver draws from the bottom.
Cut-offs (CHOSEN): the steam generator stops when the top outlet falls more than dT_cut below T_hot; the receiver is
defocused when the bottom outlet rises more than dT_cut above T_cold. These cut-offs set the usable fraction.
Sizing: the tank diameter is the smallest that meets the design-day dispatch with no unmet demand (bisection on D).
Not modelled: plenum mixing, axial conduction, wall heat capacity, thermal ratcheting of the shell (Flueckiger et al.
2011): a design check that a real thermocline project must do.
"""
import math

import numpy as np

from . import equipment_sizing as es
from . import hydraulics as hy
from .material_balance import clock_profile, dispatch

G = 9.80665
DT_CUT = 25.0          # K, CHOSEN
N_CELLS = 80
PLENUM = 0.5           # m of free salt above and below the bed (distributors), CHOSEN


def bed_props(P, D):
    c, s, db = P["c"], P["salt"], P["db"]
    f = db["filler"]
    eps = f["porosity"]["value"]; rs = f["rho"]["value"]; cps = f["cp"]["value"]; dp = f["d_p"]["value"]
    H_bed = c["tanks.H_liq"] - 2 * PLENUM
    A = math.pi * D * D / 4.0
    Tm = 0.5 * (c["salt.T_hot"] + c["salt.T_cold"])
    rho_f = s.rho(Tm)
    dz = H_bed / N_CELLS
    m_f = eps * rho_f * A * dz
    m_s = (1 - eps) * rs * A * dz
    return {"eps": eps, "rho_s": rs, "cp_s": cps, "d_p": dp, "H_bed": H_bed, "A": A, "D": D, "dz": dz, "m_f": m_f,
            "m_s": m_s, "rho_f": rho_f, "Tm": Tm}


def h_vol(P, bp, mdot):
    """Volumetric fluid-solid coefficient (W/m3 K) at net flow mdot (Wakao-Kaguei; Nu -> 2 at rest)."""
    s = P["salt"]; Tm = bp["Tm"]
    us = abs(mdot) / (bp["rho_f"] * bp["A"])
    Re = bp["rho_f"] * us * bp["d_p"] / s.mu(Tm)
    Nu = 2.0 + 1.1 * Re ** 0.6 * s.Pr(Tm) ** (1 / 3)
    hp = Nu * s.k(Tm) / bp["d_p"]
    return 6 * (1 - bp["eps"]) * hp / bp["d_p"]


def ergun_dp(P, bp, mdot):
    s = P["salt"]; Tm = bp["Tm"]; e = bp["eps"]; d = bp["d_p"]
    us = abs(mdot) / (bp["rho_f"] * bp["A"])
    mu = s.mu(Tm)
    return bp["H_bed"] * (150 * mu * (1 - e) ** 2 * us / (e ** 3 * d * d) + 1.75 * bp["rho_f"] * (1 - e) * us * us / (e ** 3 * d))


def loss_profile_tables(P, D):
    """Wall loss per metre, roof and floor loss of the thermocline tank against temperature."""
    c, db, air = P["c"], P["db"], P["air"]
    tk = {"D": D, "A": math.pi * D * D / 4, "t_ins": c["tanks.t_ins_hot"], "t_ins_roof": c["tanks.t_roof_hot"],
          "H_shell": c["tanks.H_liq"] + c["tanks.freeboard"]}
    R = D; hd = R - math.sqrt(R * R - (D / 2) ** 2); tk["A_roof"] = 2 * math.pi * R * hd
    Tg = list(np.linspace(c["salt.T_cold"] - 40, c["salt.T_hot"] + 20, 12))
    qw, Qr, Qf = [], [], []
    for T in Tg:
        L = es.tank_loss_model(db, air, c, tk, T, tk["H_shell"])
        qw.append(L["q_wet"]); Qr.append(L["Q_roof"]); Qf.append(L["Q_floor"])
    return {"T": Tg, "qw": qw, "Qr": Qr, "Qf": Qf}


def simulate_day_tc(P, D, Tf, Ts, store=False, dt=60.0):
    """One design day of the thermocline tank. Tank energy E = sum m_f h_T(T_f) + m_s cp_s (T_s - T0) changes exactly
    by the nozzle energy flows minus the losses (potential energy of falling salt and plenum mixing are deposited in
    the cell where the salt enters)."""
    c, s = P["c"], P["salt"]
    bp = bed_props(P, D)
    if P.get("_tc_lt", (None,))[0] != D:
        P["_tc_lt"] = (D, loss_profile_tables(P, D))
    lt = P["_tc_lt"][1]
    hyd = P["hyd_tab"]; pl = P["pipe_loss"]; Lr = P["lens"]
    Th_set, Tc_set = c["salt.T_hot"], c["salt.T_cold"]
    H = c["hydraulics.H_tower"]; zs = c["hydraulics.z_sgs"]; Pa = s.P_atm
    zn = c["tanks.H_liq"] + c["tanks.freeboard"] + 1.0
    eta_p, eta_m = c["pumps.eta_p"], c["pumps.eta_m"]
    T0 = s.T0
    Tf = np.array(Tf, float); Ts = np.array(Ts, float)
    m_f, m_s, cps, dz = bp["m_f"], bp["m_s"], bp["cp_s"], bp["dz"]
    Lev = c["tanks.H_liq"]
    hTv = s.hT; sv = s.s_vec; cpv = s.cp
    hTf = hTv(Tf)

    def Ebed(hTf_, Ts_):
        return float(np.sum(m_f * hTf_ + m_s * cps * (Ts_ - T0)))

    def Sbed(Tf_, Ts_):
        return float(np.sum(m_f * sv(Tf_) + m_s * cps * np.log(Ts_ / T0)))
    E0, S0 = Ebed(hTf, Ts), Sbed(Tf, Ts)
    n = int(round(86400.0 / dt))
    keys = ("E_rec", "E_rec_avail", "E_curt", "E_sgs", "E_dem", "E_unmet", "Q_loss_h", "Q_loss_c", "Q_vent_h", "Q_vent_c",
            "Q_pipe_riser", "Q_pipe_down", "Q_pipe_hot", "Q_pipe_ret", "Q_heat_h", "Q_heat_c", "W_sh_c", "W_sh_h", "W_el_c",
            "W_el_h", "E_trace", "m_rec", "m_sgs", "air_out_h", "air_in_h", "air_out_c", "air_in_c", "m_fill", "m_drain",
            "S_rec", "S_riser", "S_down", "S_hot", "S_ret", "S_tank_h", "S_tank_c", "S_motor", "S_heat", "Ex_rec_in",
            "Ex_prod", "W_pv", "t_rec_on", "t_sgs_on", "E_circ", "Ex_circ", "dp_bed_max", "E_nozzle")
    I = {k: 0.0 for k in keys}
    ser = {k: [] for k in ("t", "Q_av", "Q_rec", "Q_sgs", "m_rec", "m_sgs", "L_h", "L_c", "T_h", "T_c", "T_rin", "T_hin",
                           "T_si", "Q_loss", "Q_heat", "W_el", "SOC", "H_c", "H_h")} if store else None
    prof = {} if store else None
    E_cap = (m_f * (s.hT(Th_set) - s.hT(Tc_set)) + m_s * cps * (Th_set - Tc_set)) * N_CELLS
    Tcin_prev = Tc_set
    h_out = s.h(Th_set, c["hydraulics.P_rec_out"])
    for k in range(n):
        t = k * dt
        Ttop, Tbot = Tf[0], Tf[-1]
        Qav = clock_profile(c, t); Qd = dispatch(c, t)
        mr = ms = 0.0; Qr = Qs = 0.0; wsc = wsh = 0.0; q_r = q_d = q_h = q_t = 0.0
        Trin = Tbot; Thin = Th_set; Tsi = Ttop; Tcin = Tc_set; Psi = Pso = Pa
        Tsr = Tbot; Tss = Ttop; e_rs = e_ss = 0.0
        ms_g = Qd / (s.hT(Th_set) - s.hT(Tc_set)) if Qd > 0 else 0.0
        # ---- receiver: source = bottom plenum (direct steam-generator return + bed bottom)
        if Qav > 0.0 and Tbot <= Tc_set + DT_CUT:
            q_r = pl["riser"](Tbot) * Lr["riser"]; q_d = pl["down"](Th_set) * Lr["down"]
            mr = Qav / (s.hT(Th_set) - s.hT(Tbot))
            for _ in range(6):
                fr = min(ms_g, mr) / mr
                h_src = fr * s.hT(Tcin_prev) + (1 - fr) * s.hT(Tbot)
                Prin = np.interp(mr, hyd["m_c"], hyd["Prin"])
                wsc = G * (np.interp(mr, hyd["m_c"], hyd["Hg_c"]) - Lev) / eta_p
                hrin = h_src + G * Lev + wsc - G * H - q_r / mr
                mr = Qav / (h_out - hrin)
            fr = min(ms_g, mr) / mr
            h_src = fr * s.hT(Tcin_prev) + (1 - fr) * s.hT(Tbot)
            wsc = G * (np.interp(mr, hyd["m_c"], hyd["Hg_c"]) - Lev) / eta_p
            hrin = h_src + G * Lev + wsc - G * H - q_r / mr
            Prin = np.interp(mr, hyd["m_c"], hyd["Prin"])
            Tsr = s.T_from_hT(h_src, Tbot); e_rs = h_src + G * Lev
            Trin = s.T_from_h(hrin, Prin, Tsr)
            Qr = mr * (h_out - hrin)
            Thin = s.T_from_hT(h_out + G * H - q_d / mr - G * zn, Th_set)
        # ---- steam generator: source = top plenum (receiver stream + bed top)
        if Qd > 0.0:
            q_h = pl["hot"](Ttop) * Lr["hot"]; q_t = pl["ret"](Tc_set) * Lr["ret"]
            ms = ms_g
            for _ in range(6):
                fr = min(mr, ms) / ms
                h_src = fr * s.hT(Thin) + (1 - fr) * s.hT(Ttop)
                Psi = np.interp(ms, hyd["m_d"], hyd["Psi"]); Pso = np.interp(ms, hyd["m_d"], hyd["Pso"])
                wsh = G * (np.interp(ms, hyd["m_d"], hyd["Hg_d"]) - Lev) / eta_p
                hsi = h_src + G * Lev + wsh - G * zs - q_h / ms
                ms = Qd / (hsi - s.h(Tc_set, Pso))
            fr = min(mr, ms) / ms
            h_src = fr * s.hT(Thin) + (1 - fr) * s.hT(Ttop)
            Psi = np.interp(ms, hyd["m_d"], hyd["Psi"]); Pso = np.interp(ms, hyd["m_d"], hyd["Pso"])
            wsh = G * (np.interp(ms, hyd["m_d"], hyd["Hg_d"]) - Lev) / eta_p
            hsi = h_src + G * Lev + wsh - G * zs - q_h / ms
            Tss = s.T_from_hT(h_src, Ttop)
            Tsi = s.T_from_h(hsi, Psi, Tss)
            if Tsi < Th_set - DT_CUT:                      # too cold for the steam generator: unmet demand
                ms = 0.0; wsh = 0.0; q_h = q_t = 0.0; Tsi = Ttop
            else:
                e_ss = h_src + G * Lev
                Qs = ms * (hsi - s.h(Tc_set, Pso))
                Tcin = s.T_from_hT(s.h(Tc_set, Pso) + G * zs - q_t / ms - G * zn, Tc_set)
                Tcin_prev = Tcin
        # ---- tank: nozzle energy flows, advection, exact correction, relaxation, losses
        nozzle = mr * (s.hT(Thin) + G * zn) + ms * (s.hT(Tcin) + G * zn) - mr * e_rs - ms * e_ss
        E_old = Ebed(hTf, Ts)
        w = mr - ms
        if abs(w) > 0:
            mflux = abs(w) * dt
            nsub = max(1, int(math.ceil(mflux / (0.9 * m_f))))
            frac = mflux / nsub / m_f
            hin = s.hT(Thin) if w > 0 else s.hT(Tcin)
            for _ in range(nsub):
                up = np.concatenate(([hin], hTf[:-1])) if w > 0 else np.concatenate((hTf[1:], [hin]))
                hTf = hTf + frac * (up - hTf)
        corr = E_old + nozzle * dt - Ebed(hTf, Ts)
        hTf[0 if w >= 0 else -1] += corr / m_f
        Tf = s.T_from_hT_vec(hTf, Tf)
        cpf = cpv(Tf)
        lam = h_vol(P, bp, w) * bp["A"] * dz * (1.0 / (m_f * cpf) + 1.0 / (m_s * cps))
        Tf_new = Tf - (Tf - Ts) * (1 - np.exp(-lam * dt)) * (m_s * cps) / (m_s * cps + m_f * cpf)
        hT_new = hTv(Tf_new)
        Ts = Ts - m_f * (hT_new - hTf) / (m_s * cps)
        hTf = hT_new
        qcell = np.interp(Tf_new, lt["T"], lt["qw"]) * dz
        qcell[0] += float(np.interp(Tf_new[0], lt["T"], lt["Qr"])) + float(np.interp(Tf_new[0], lt["T"], lt["qw"])) * (PLENUM + c["tanks.freeboard"])
        qcell[-1] += float(np.interp(Tf_new[-1], lt["T"], lt["Qf"])) + float(np.interp(Tf_new[-1], lt["T"], lt["qw"])) * PLENUM
        Qloss = float(np.sum(qcell))
        hTf = hTf - qcell * dt / m_f
        Tf = s.T_from_hT_vec(hTf, Tf_new)
        Wsc, Wsh = mr * wsc, ms * wsh
        I["dp_bed_max"] = max(I["dp_bed_max"], ergun_dp(P, bp, w))
        if store:
            ser["t"].append(t); ser["Q_av"].append(Qav); ser["Q_rec"].append(Qr); ser["Q_sgs"].append(Qs)
            ser["m_rec"].append(mr); ser["m_sgs"].append(ms); ser["L_h"].append(Lev); ser["L_c"].append(Lev)
            ser["T_h"].append(Tf[0]); ser["T_c"].append(Tf[-1]); ser["T_rin"].append(Trin if mr > 0 else float("nan"))
            ser["T_hin"].append(Thin if mr > 0 else float("nan")); ser["T_si"].append(Tsi if ms > 0 else float("nan"))
            ser["Q_loss"].append(Qloss + q_r + q_d + q_h + q_t); ser["Q_heat"].append(0.0)
            ser["W_el"].append((Wsc + Wsh) / eta_m)
            ser["SOC"].append(float(np.sum(m_f * (hTf - s.hT(Tc_set)) + m_s * cps * (Ts - Tc_set))) / E_cap)
            ser["H_c"].append(np.interp(mr, hyd["m_c"], hyd["Hg_c"]) - Lev if mr > 0 else float("nan"))
            ser["H_h"].append(np.interp(ms, hyd["m_d"], hyd["Hg_d"]) - Lev if ms > 0 else float("nan"))
            hr = t / 3600.0
            if abs(hr - round(hr)) < 1e-9 and int(round(hr)) % 3 == 0:
                prof["%02d:00" % int(round(hr))] = [float(x) for x in Tf]
        I["E_nozzle"] += nozzle * dt
        I["E_rec"] += Qr * dt; I["E_rec_avail"] += Qav * dt; I["E_sgs"] += Qs * dt; I["E_dem"] += Qd * dt
        I["E_unmet"] += max(Qd - Qs, 0.0) * dt
        I["Q_loss_h"] += Qloss * dt
        I["Q_pipe_riser"] += q_r * dt; I["Q_pipe_down"] += q_d * dt; I["Q_pipe_hot"] += q_h * dt; I["Q_pipe_ret"] += q_t * dt
        if mr > 0:
            I["t_rec_on"] += dt
        else:
            I["E_trace"] += (P["trace"]["riser"]["q_hold"] * Lr["riser"] + P["trace"]["down"]["q_hold"] * Lr["down"]) * dt
        if ms > 0:
            I["t_sgs_on"] += dt
        else:
            I["E_trace"] += (P["trace"]["hot"]["q_hold"] * Lr["hot"] + P["trace"]["ret"]["q_hold"] * Lr["ret"]) * dt
        I["W_sh_c"] += Wsc * dt; I["W_sh_h"] += Wsh * dt
        I["W_el_c"] += Wsc / eta_m * dt; I["W_el_h"] += Wsh / eta_m * dt
        I["m_rec"] += mr * dt; I["m_sgs"] += ms * dt
        if mr > 0:
            Tlm = (Th_set - Trin) / math.log(Th_set / Trin); Tabs = Tlm + c["hydraulics.dT_abs"]
            I["S_rec"] += (mr * (s.s(Th_set) - s.s(Trin)) - Qr / Tabs) * dt
            I["Ex_rec_in"] += Qr * (1 - T0 / Tabs) * dt
            I["S_riser"] += (mr * (s.s(Trin) - s.s(Tsr)) + q_r / T0) * dt
            I["S_down"] += (mr * (s.s(Thin) - s.s(Th_set)) + q_d / T0) * dt
            I["W_pv"] += mr * np.interp(mr, hyd["m_c"], hyd["dp_pv"]) / s.rho(Th_set) * dt
        if ms > 0:
            I["S_hot"] += (ms * (s.s(Tsi) - s.s(Tss)) + q_h / T0) * dt
            I["S_ret"] += (ms * (s.s(Tcin) - s.s(Tc_set)) + q_t / T0) * dt
            I["Ex_prod"] += ms * (s.ex(Tsi, Psi) - s.ex(Tc_set, Pso)) * dt
        I["S_tank_h"] += (-mr * s.s(Thin) - ms * s.s(Tcin) + mr * s.s(Tsr) + ms * s.s(Tss) + Qloss / T0) * dt
        I["S_motor"] += ((Wsc + Wsh) / eta_m - Wsc - Wsh) / T0 * dt
    E1, S1 = Ebed(hTf, Ts), Sbed(Tf, Ts)
    I["S_tank_h"] += S1 - S0
    I["dE_tanks"] = E1 - E0
    I["dEx_tanks"] = (E1 - E0) - T0 * (S1 - S0)
    I["E_cap_bed"] = E_cap
    return Tf, Ts, I, ser, prof, bp


def periodic(P, D, Tf=None, Ts=None, tol=0.3, maxdays=60):
    c = P["c"]
    if Tf is None:
        z = np.linspace(0, 1, N_CELLS)
        Tf = c["salt.T_cold"] + (c["salt.T_hot"] - c["salt.T_cold"]) * (z < 0.35)
        Ts = Tf.copy()
    hist = []
    E_prev = None
    for d in range(1, maxdays + 1):
        Tf1, Ts1, I, _, _, _ = simulate_day_tc(P, D, Tf, Ts)
        r = float(np.max(np.abs(Tf1 - Tf)))
        hist.append(r)
        Tf, Ts = Tf1, Ts1
        dE = abs(I["E_sgs"] - E_prev) / I["E_sgs"] if E_prev else 1.0
        E_prev = I["E_sgs"]
        # periodic within 0.3 K per day and daily delivery within 0.1 %: the cut-off logic leaves a small limit cycle
        if r < tol and dE <= 1e-3:
            return Tf, Ts, I, {"days": d, "residual_K": r, "history": hist, "converged": True}
    return Tf, Ts, I, {"days": maxdays, "residual_K": hist[-1], "history": hist, "converged": False}


def thermocline_case(P):
    """Size the thermocline tank (bisection on D) and return the design-day result in the two-tank format."""
    c, s, db = P["c"], P["salt"], P["db"]
    E_dem = c["plant.Q_sgs"] * c["plant.load"] * c["site.t_run"]          # J per day (t_run is in s)
    D_two = P["tanks"]["hot"]["D"]
    lo, hi = 0.95 * D_two, 1.7 * D_two
    Tf = Ts = None
    log = []
    for it in range(1, 30):
        D = 0.5 * (lo + hi)
        Tf, Ts, I, pc = periodic(P, D, Tf, Ts)
        # the cut-offs leave a two-day limit cycle: require both days of the cycle to meet demand
        _, _, I_next, _, _, _ = simulate_day_tc(P, D, Tf, Ts)
        unmet = max(I["E_unmet"], I_next["E_unmet"]) / max(E_dem, 1.0)
        log.append({"D": D, "unmet_frac": unmet, "days": pc["days"]})
        if unmet > 1e-3:
            lo = D
        else:
            hi = D
        if hi - lo < 0.05:
            break
    D = hi
    Tf, Ts, I, pc = periodic(P, D, Tf, Ts)
    Tf2, Ts2, I2, ser, prof, bp = simulate_day_tc(P, D, Tf, Ts, store=True)
    A = bp["A"]
    salt_mass = bp["eps"] * bp["rho_f"] * A * bp["H_bed"] + A * PLENUM * (s.rho(c["salt.T_hot"]) + s.rho(c["salt.T_cold"]))
    filler_mass = (1 - bp["eps"]) * bp["rho_s"] * A * bp["H_bed"]
    return {"concept": "thermocline", "D": D, "bp": bp, "I": I2, "ser": ser, "profiles": prof, "Tf": list(Tf2),
            "Ts": list(Ts2), "sizing_log": log, "conv": {"method": "periodic day iteration + bisection on D",
                                                       "iterations": pc["days"], "residual": pc["residual_K"],
                                                       "history": pc["history"], "converged": pc["converged"]},
            "M_salt": salt_mass, "M_filler": filler_mass, "level": c["tanks.H_liq"],
            "T_top_mean": float(np.mean(ser["T_h"])), "T_bottom_mean": float(np.mean(ser["T_c"])),
            "dp_bed_max": I2["dp_bed_max"], "E_cap_bed": I2["E_cap_bed"],
            "x0": [D]}
