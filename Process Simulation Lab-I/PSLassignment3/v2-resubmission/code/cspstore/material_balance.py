"""Material balance and the design-day storage cycle (statement Section 20 module material_balance; Sections 6 and 7).

Two-tank direct storage. Salt circulates between T-101 (cold) and T-201 (hot); nothing leaves except the yearly
make-up purge; the tank ullage breathes air through the vents (air out when the level rises, air in when it falls).

Design-day cycle (time step dt = 60 s, explicit, exact discrete conservation):
  hot tank    dM_h/dt = m_rec - m_sgs                       dE_h/dt = m_rec e_in,h - m_sgs e_out,h - Q_loss,h - Q_vent,h + Q_heat,h
  cold tank   dM_c/dt = m_sgs - m_rec (+/- receiver fill/drain)  dE_c/dt = ...
  E = M h_T(T) + M g L/2 (sensible + potential energy of the contents);  e_out = h_T(T) + g L (bottom nozzle);
  e_in = h_T(T_in) + g z_nozzle (roof nozzle). Pump work, friction, PV-102 throttling and line losses are carried in the
  stream enthalpies (incompressible liquid with flow work, see property_models).
  Receiver flow: m_rec = Q_rec / [h(T_hot,set, P_out) - h(T_in, P_in)] (outlet held at T_hot by TIC-101).
  Steam generator: m_sgs = Q_sgs / [h(T_sgs,in, P_in) - h(T_cold,set, P_out)] (outlet held at T_cold).
  Dispatch limits: the receiver is defocused when the hot tank is full; the steam generator is starved when the hot
  tank reaches its heel (unmet demand is recorded, never hidden).
Cyclic steady state: x = (M_h, T_h, T_c) at midnight must equal the state 24 h later. Solved by Wegstein-accelerated
successive substitution, tolerance 1e-9 (relative), every iterate logged.
"""
import math

import numpy as np

G = 9.80665


def clock_profile(c, t):
    """Available receiver absorbed power (W) at clock time t (s from midnight) for the design day."""
    sr, ss = c["site.t_sunrise"], c["site.t_sunset"]
    peak = c["plant.SM"] * c["plant.Q_sgs"]
    if t < sr or t > ss:
        return 0.0
    q = peak * math.sin(math.pi * (t - sr) / (ss - sr))
    if c["site.cloudy"] > 0.5:
        h = t / 3600.0
        f = 0.65
        if 10.0 <= h < 10.75:
            f = 0.10
        elif 12.5 <= h < 13.5:
            f = 0.25
        elif 15.0 <= h < 15.5:
            f = 0.15
        q *= f
    return q if q >= c["site.rec_min"] * peak else 0.0


def dispatch(c, t):
    """Steam-generator demand (W) at clock time t."""
    rel = (t - c["site.t_on"]) % 86400.0
    return c["plant.Q_sgs"] * c["plant.load"] if rel < c["site.t_run"] - 1e-9 else 0.0


class Cycle:
    """Precomputed coefficients for the two-tank day simulation (built by model.build_plant)."""

    def __init__(self, P):
        self.P = P
        s = P["salt"]; c = P["c"]
        self.s, self.c = s, c
        self.A = P["tanks"]["hot"]["A"]
        self.zn = P["tanks"]["hot"]["H_shell"] + 1.0
        self.Mtot = P["M_tot"]
        self.Mcirc = P["M_circ"]
        self.Mh_min = s.rho(c["salt.T_hot"]) * self.A * c["tanks.h_heel"]
        self.Mh_max_level = c["tanks.H_liq"]
        self.Mc_min_level = c["tanks.h_heel"]
        self.eta_p, self.eta_m = c["pumps.eta_p"], c["pumps.eta_m"]

    # --- helpers
    def level(self, M, T):
        return M / (self.s.rho(T) * self.A)

    def E_of(self, M, T):
        return M * self.s.hT(T) + M * G * self.level(M, T) / 2.0

    def T_of(self, M, E, T_guess):
        """Invert E = M hT(T) + M g L(T)/2 by Newton (two terms, smooth)."""
        s = self.s; T = T_guess
        for _ in range(40):
            L = self.level(M, T)
            f = M * s.hT(T) + M * G * L / 2.0 - E
            dLdT = -L * s.rho_c[1] / s.rho(T)
            df = M * s.cp(T) + M * G * dLdT / 2.0
            dT = f / df
            T -= dT
            if abs(dT) < 1e-11:
                return T
        raise RuntimeError("tank temperature inversion did not converge")


def simulate_day(cy, x0, store=False, dt=60.0):
    """One design day from state x0 = (M_h, T_h, T_c) at midnight. Returns (x_end, integrals, series)."""
    P, s, c = cy.P, cy.s, cy.c
    hyd = P["hyd_tab"]; lt = P["loss_tab"]; pl = P["pipe_loss"]
    Th_set, Tc_set = c["salt.T_hot"], c["salt.T_cold"]
    H = c["hydraulics.H_tower"]; zs = c["hydraulics.z_sgs"]; Pa = s.P_atm
    Tamb = c["site.T_amb"]
    Mh, Th, Tc = x0
    Mc = cy.Mtot - Mh
    Eh, Ec = cy.E_of(Mh, Th), cy.E_of(Mc, Tc)
    E0 = Eh + Ec
    n = int(round(86400.0 / dt))
    I = {k: 0.0 for k in ("E_rec", "E_rec_avail", "E_curt", "E_sgs", "E_dem", "E_unmet", "Q_loss_h", "Q_loss_c",
                          "Q_vent_h", "Q_vent_c", "Q_pipe_riser", "Q_pipe_down", "Q_pipe_hot", "Q_pipe_ret", "Q_heat_h",
                          "Q_heat_c", "W_sh_c", "W_sh_h", "W_el_c", "W_el_h", "E_trace", "m_rec", "m_sgs",
                          "air_out_h", "air_in_h", "air_out_c", "air_in_c", "m_fill", "m_drain",
                          "S_rec", "S_riser", "S_down", "S_hot", "S_ret", "S_tank_h", "S_tank_c", "S_motor", "S_heat",
                          "Ex_rec_in", "Ex_prod", "W_pv", "t_rec_on", "t_sgs_on", "E_circ", "Ex_circ", "_m_s_last")}
    ser = {k: [] for k in ("t", "Q_av", "Q_rec", "Q_sgs", "m_rec", "m_sgs", "L_h", "L_c", "T_h", "T_c", "T_rin", "T_hin",
                           "T_si", "Q_loss", "Q_heat", "W_el", "SOC", "H_c", "H_h")} if store else None
    rec_on_prev = False
    Sh0, Sc0 = Mh * s.s(Th), Mc * s.s(Tc)
    T0 = s.T0
    Tabs_dT = c["hydraulics.dT_abs"]
    rho_h_set = s.rho(Th_set)
    for k in range(n):
        t = k * dt
        Lh, Lc = cy.level(Mh, Th), cy.level(Mc, Tc)
        # ---------------- receiver (charge)
        Qav = clock_profile(c, t)
        rec_on = Qav > 0.0
        m_fill = 0.0
        if rec_on and not rec_on_prev:                      # receiver and riser fill from the cold tank
            m_fill = cy.Mcirc
        if rec_on_prev and not rec_on:                      # drain back to the cold tank at its temperature
            m_fill = -cy.Mcirc
        mr = 0.0; Qr = 0.0; Trin = Tc; Thin = Th_set; wsc = 0.0; q_r = q_d = 0.0; dpv = 0.0
        Lr = P["lens"]
        if rec_on:
            h_out = s.h(Th_set, c["hydraulics.P_rec_out"])
            q_r = pl["riser"](Tc) * Lr["riser"]; q_d = pl["down"](Th_set) * Lr["down"]

            def charge(m):
                Prin_ = np.interp(m, hyd["m_c"], hyd["Prin"])
                w_ = G * (np.interp(m, hyd["m_c"], hyd["Hg_c"]) - Lc) / cy.eta_p
                hrin_ = s.hT(Tc) + G * Lc + w_ - G * H - q_r / m            # h(T_rin, P_rin), flow work included
                return w_, hrin_, Prin_
            mr = Qav / (s.hT(Th_set) - s.hT(Tc))
            for _ in range(5):                               # pump heating depends on the flow: fixed point
                wsc, hrin, Prin = charge(mr)
                mr = Qav / (h_out - hrin)
            # hot tank full: defocus (curtailment) so that the hot tank stays at or below H_liq
            Mh_max = s.rho(Th) * cy.A * cy.Mh_max_level
            m_s_guess = I["_m_s_last"]
            if Mh + (mr - m_s_guess) * dt > Mh_max:
                mr = max(0.0, (Mh_max - Mh) / dt + m_s_guess)
            # cold tank at its heel (storage full): defocus so that the cold-salt pumps keep their submergence
            Mc_min = s.rho(Tc) * cy.A * c["tanks.h_heel"]
            if Mc - m_fill - (mr - m_s_guess) * dt < Mc_min:
                mr = max(0.0, (Mc - m_fill - Mc_min) / dt + m_s_guess)
            if mr > 1e-6:
                wsc, hrin, Prin = charge(mr)
                Trin = s.T_from_h(hrin, Prin, Tc)
                Qr = mr * (h_out - hrin)
                hhin = h_out + G * H - q_d / mr - G * cy.zn
                Thin = s.T_from_hT(hhin, Th_set)
                dpv = np.interp(mr, hyd["m_c"], hyd["dp_pv"])
            else:
                mr = 0.0; wsc = 0.0; q_r = q_d = 0.0
        # ---------------- steam generator (discharge)
        Qd = dispatch(c, t)
        ms = 0.0; Qs = 0.0; Tsi = Th; wsh = 0.0; q_h = q_t = 0.0; Tcin = Tc_set; Psi = Pso = Pa
        if Qd > 0.0:
            q_h = pl["hot"](Th) * Lr["hot"]; q_t = pl["ret"](Tc_set) * Lr["ret"]

            def disch(m):
                Psi_ = np.interp(m, hyd["m_d"], hyd["Psi"]); Pso_ = np.interp(m, hyd["m_d"], hyd["Pso"])
                w_ = G * (np.interp(m, hyd["m_d"], hyd["Hg_d"]) - Lh) / cy.eta_p
                hsi_ = s.hT(Th) + G * Lh + w_ - G * zs - q_h / m             # h(T_si, P_si)
                return w_, hsi_, Psi_, Pso_
            ms = Qd / (s.hT(Th) - s.hT(Tc_set))
            for _ in range(5):
                wsh, hsi, Psi, Pso = disch(ms)
                ms = Qd / (hsi - s.h(Tc_set, Pso))
            Mh_min = s.rho(Th) * cy.A * c["tanks.h_heel"]
            if Mh - (ms - mr) * dt < Mh_min:                # hot tank at heel: steam generator starved
                ms = max(0.0, (Mh - Mh_min) / dt + mr)
            if ms > 1e-6:
                wsh, hsi, Psi, Pso = disch(ms)
                Tsi = s.T_from_h(hsi, Psi, Th)
                Qs = ms * (hsi - s.h(Tc_set, Pso))
                hcin = s.h(Tc_set, Pso) + G * zs - q_t / ms - G * cy.zn
                Tcin = s.T_from_hT(hcin, Tc_set)
            else:
                ms = 0.0; wsh = 0.0; q_h = q_t = 0.0
        I["_m_s_last"] = ms
        # ---------------- tank losses, vents, heaters
        Qlh = np.interp(Th, lt["hot"]["T"], lt["hot"]["a"]) * Lh + np.interp(Th, lt["hot"]["T"], lt["hot"]["b"])
        Qlc = np.interp(Tc, lt["cold"]["T"], lt["cold"]["a"]) * Lc + np.interp(Tc, lt["cold"]["T"], lt["cold"]["b"])
        dVh = (mr - ms) / s.rho(Th); dVc = (ms - mr) / s.rho(Tc) + m_fill * (-1.0) / s.rho(Tc) / dt
        Tull_h, Tull_c = Th - c["tanks.dT_ullage"], Tc - c["tanks.dT_ullage"]
        rho_a_h, rho_a_c = P["air"].rho(Tull_h), P["air"].rho(Tull_c)
        Qvh = max(dVh, 0.0) * rho_a_h * 1007.0 * (Tull_h - Tamb)
        Qvc = max(dVc, 0.0) * rho_a_c * 1007.0 * (Tull_c - Tamb)
        Qhh = 0.0; Qhc = 0.0
        Tset = c["salt.T_heat_set"]
        if Tc < Tset:
            Qhc = min(P["heater_cap"]["cold"], Qlc + Mc * s.cp(Tc) * (Tset - Tc) / dt)
        if Th < Tset:
            Qhh = min(P["heater_cap"]["hot"], Qlh + Mh * s.cp(Th) * (Tset - Th) / dt)
        # ---------------- energy and mass update (explicit Euler; exact discrete conservation)
        eout_c = s.hT(Tc) + G * Lc; eout_h = s.hT(Th) + G * Lh
        ein_h = s.hT(Thin) + G * cy.zn; ein_c = s.hT(Tcin) + G * cy.zn
        dEh = (mr * ein_h - ms * eout_h - Qlh - Qvh + Qhh) * dt
        dEc = (ms * ein_c - mr * eout_c - Qlc - Qvc + Qhc) * dt - m_fill * s.hT(Tc)
        dMh = (mr - ms) * dt
        dMc = (ms - mr) * dt - m_fill
        # entropy bookkeeping (S_gen of tanks needs the entropy change of the contents)
        Mh_new, Mc_new = Mh + dMh, Mc + dMc
        Eh_new, Ec_new = Eh + dEh, Ec + dEc
        Th_new = cy.T_of(Mh_new, Eh_new, Th); Tc_new = cy.T_of(Mc_new, Ec_new, Tc)
        Wsc, Wsh = mr * wsc, ms * wsh
        Welc, Welh = Wsc / cy.eta_m, Wsh / cy.eta_m
        if store:
            ser["t"].append(t); ser["Q_av"].append(Qav); ser["Q_rec"].append(Qr); ser["Q_sgs"].append(Qs)
            ser["m_rec"].append(mr); ser["m_sgs"].append(ms); ser["L_h"].append(Lh); ser["L_c"].append(Lc)
            ser["T_h"].append(Th); ser["T_c"].append(Tc); ser["T_rin"].append(Trin if mr > 0 else float("nan"))
            ser["T_hin"].append(Thin if mr > 0 else float("nan")); ser["T_si"].append(Tsi if ms > 0 else float("nan"))
            ser["Q_loss"].append(Qlh + Qlc + Qvh + Qvc + q_r + q_d + q_h + q_t)
            ser["Q_heat"].append(Qhh + Qhc); ser["W_el"].append(Welc + Welh)
            ser["SOC"].append((Mh - cy.Mh_min) / max(P["M_use"], 1.0))
            ser["H_c"].append(np.interp(mr, hyd["m_c"], hyd["Hg_c"]) - Lc if mr > 0 else float("nan"))
            ser["H_h"].append(np.interp(ms, hyd["m_d"], hyd["Hg_d"]) - Lh if ms > 0 else float("nan"))
        I["E_rec"] += Qr * dt; I["E_rec_avail"] += Qav * dt; I["E_sgs"] += Qs * dt; I["E_dem"] += Qd * dt
        I["E_unmet"] += max(Qd - Qs, 0.0) * dt
        I["Q_loss_h"] += Qlh * dt; I["Q_loss_c"] += Qlc * dt; I["Q_vent_h"] += Qvh * dt; I["Q_vent_c"] += Qvc * dt
        if mr > 0:
            I["Q_pipe_riser"] += q_r * dt; I["Q_pipe_down"] += q_d * dt
            I["t_rec_on"] += dt
        else:
            I["E_trace"] += (P["trace"]["riser"]["q_hold"] * Lr["riser"] + P["trace"]["down"]["q_hold"] * Lr["down"]) * dt
        if ms > 0:
            I["Q_pipe_hot"] += q_h * dt; I["Q_pipe_ret"] += q_t * dt
            I["t_sgs_on"] += dt
        else:
            I["E_trace"] += (P["trace"]["hot"]["q_hold"] * Lr["hot"] + P["trace"]["ret"]["q_hold"] * Lr["ret"]) * dt
        I["Q_heat_h"] += Qhh * dt; I["Q_heat_c"] += Qhc * dt
        I["W_sh_c"] += Wsc * dt; I["W_sh_h"] += Wsh * dt; I["W_el_c"] += Welc * dt; I["W_el_h"] += Welh * dt
        I["m_rec"] += mr * dt; I["m_sgs"] += ms * dt
        I["air_out_h"] += max(dVh, 0) * rho_a_h * dt; I["air_in_h"] += max(-dVh, 0) * P["air"].rho(Tamb) * dt
        I["air_out_c"] += max(dVc, 0) * rho_a_c * dt; I["air_in_c"] += max(-dVc, 0) * P["air"].rho(Tamb) * dt
        I["E_circ"] += m_fill * s.hT(Tc)
        I["Ex_circ"] += m_fill * (s.hT(Tc) - T0 * s.s(Tc))
        if m_fill > 0: I["m_fill"] += m_fill
        if m_fill < 0: I["m_drain"] -= m_fill
        I["W_pv"] += (mr * dpv / s.rho(Th_set)) * dt
        # entropy generation by unit (heat losses leave at T0; electric heat and work carry no entropy)
        if mr > 0:
            Tlm = (Th_set - Trin) / math.log(Th_set / Trin)
            Tabs = Tlm + Tabs_dT
            I["S_rec"] += (mr * (s.s(Th_set) - s.s(Trin)) - Qr / Tabs) * dt
            I["Ex_rec_in"] += Qr * (1.0 - T0 / Tabs) * dt
            I["S_riser"] += (mr * (s.s(Trin) - s.s(Tc)) + q_r / T0) * dt
            I["S_down"] += (mr * (s.s(Thin) - s.s(Th_set)) + q_d / T0) * dt
        if ms > 0:
            I["S_hot"] += (ms * (s.s(Tsi) - s.s(Th)) + q_h / T0) * dt
            I["S_ret"] += (ms * (s.s(Tcin) - s.s(Tc_set)) + q_t / T0) * dt
            I["Ex_prod"] += ms * (s.ex(Tsi, Psi) - s.ex(Tc_set, Pso)) * dt
        I["S_tank_h"] += (-mr * s.s(Thin) + ms * s.s(Th) + (Qlh + Qvh) / T0) * dt
        I["S_tank_c"] += (-ms * s.s(Tcin) + mr * s.s(Tc) + (Qlc + Qvc) / T0) * dt - (-m_fill) * s.s(Tc)
        I["S_motor"] += ((Welc - Wsc) + (Welh - Wsh)) / T0 * dt
        Mh, Mc, Eh, Ec, Th, Tc = Mh_new, Mc_new, Eh_new, Ec_new, Th_new, Tc_new
        rec_on_prev = rec_on
    # receiver still filled at midnight is impossible (sunset < 24 h); tank entropy change closes the tank S_gen
    I["S_tank_h"] += Mh * s.s(Th) - Sh0
    I["S_tank_c"] += Mc * s.s(Tc) - Sc0
    I["dE_tanks"] = (Eh + Ec) - E0
    I["dEx_tanks"] = (Eh - cy.E_of(x0[0], x0[1]) - T0 * (Mh * s.s(Th) - Sh0)) + (Ec - cy.E_of(cy.Mtot - x0[0], x0[2]) - T0 * (Mc * s.s(Tc) - Sc0))
    I.pop("_m_s_last", None)
    return (Mh, Th, Tc), I, ser


def cyclic_steady_state(cy, x0, tol=1e-9, maxit=60):
    """Wegstein-accelerated fixed point on the midnight state (M_h, T_h, T_c)."""
    x = np.array(x0, float)
    scale = np.array([cy.Mtot, 1.0, 1.0])
    hist = []
    gx_prev = x_prev = None
    for it in range(1, maxit + 1):
        gx, I, _ = simulate_day(cy, tuple(x))
        gx = np.array(gx)
        r = float(np.max(np.abs(gx - x) / np.maximum(np.abs(x), scale * 1e-12) * np.array([1.0, 1.0, 1.0])))
        r = float(np.max(np.abs(gx - x) / np.array([cy.Mtot, x[1], x[2]])))
        hist.append(r)
        if r < tol:
            return x, I, {"method": "Wegstein-accelerated successive substitution (midnight state)", "iterations": it,
                          "residual": r, "history": hist, "converged": True}
        if gx_prev is None:
            xn = gx
        else:
            with np.errstate(divide="ignore", invalid="ignore"):
                s_ = (gx - gx_prev) / (x - x_prev)
            s_ = np.where(np.isfinite(s_), s_, 0.0)
            q = np.clip(s_ / (s_ - 1.0), -5.0, 0.0)
            q = np.where(np.isfinite(q), q, 0.0)
            xn = q * x + (1 - q) * gx
        x_prev, gx_prev = x.copy(), gx.copy()
        x = xn
    return x, I, {"method": "Wegstein-accelerated successive substitution (midnight state)", "iterations": maxit,
                  "residual": hist[-1], "history": hist, "converged": False}
