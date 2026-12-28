"""Thermodynamic property model of ENERGY-008 (SI units, no GUI imports).

Components (fixed order): H2, CO2, CO, H2O, CH3OH, N2.

Ideal gas   NASA 7-coefficient polynomials (GRI-Mech 3.0): cp, h (includes enthalpy of formation), s0 at 1 bar.
Gas phase   SRK equation of state (Soave 1972), kij = 0: Z, ln phi_i, residual enthalpy and entropy.
Liquid      condensables H2O, CH3OH: f_i = x_i gamma_i(NRTL) phi_i^sat P_i^sat PF_i (gamma-phi, as in CPS-22);
            dissolved gases H2, CO2, CO, N2: f_j = x_j H_j(T) (Henry's law in water, Sander 2015).
            Partial molar Gibbs energy mu_i = g_i^ig(T, 1 bar) + R T ln(f_i / 1 bar); partial molar enthalpy from
            the temperature derivative of ln f_i at constant composition, so h, s and g of every liquid are
            thermodynamically consistent (s = (h - g)/T) and the entropy balance of each unit is meaningful.
Every phase routine returns h (J/mol), s (J/(mol K)) and g (J/mol) on the same basis: elements in their standard
state at 298.15 K and 1 bar (NASA convention), so reaction enthalpies follow from stream enthalpies directly.
"""
import json
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(os.path.dirname(_HERE), "data", "property_database.json")
H2, CO2, CO, H2O, MEOH, N2 = range(6)
COND = (H2O, MEOH)
GASES = (H2, CO2, CO, N2)


class PropertyRangeError(ValueError):
    pass


class Props:
    def __init__(self, path=DB_PATH, henry_scale=1.0):
        d = json.load(open(path, encoding="utf-8"))
        self.db = d
        self.names = d["components"]
        self.n = len(self.names)
        self.R = d["R"]["value"]
        self.P0 = d["P_ref"]["value"]
        self.MW = np.array(d["MW"]["value"]) / 1000.0
        self.Tc = np.array(d["Tc"]["value"]); self.Pc = np.array(d["Pc"]["value"]); self.omega = np.array(d["omega"]["value"])
        s = d["srk"]
        self.Oa, self.Ob, self.m_coef = s["Omega_a"], s["Omega_b"], s["m"]
        self.kij = np.array(s["kij"], float)
        self.nasa = d["nasa7"]["value"]
        p = d["psat"]
        self.ps = [np.array(p[k], float) for k in ("C1", "C2", "C3", "C4", "C5")]
        self.ps_Tmin, self.ps_Tmax = np.array(p["Tmin"]), np.array(p["Tmax"])
        hv = d["hvap_dippr"]
        self.hv_Tc = np.array(hv["Tc_corr"]); self.hv = [np.array(hv[k]) for k in ("C1", "C2", "C3", "C4")]
        self.rl = d["rho_liq"]
        nr = d["nrtl"]
        self.b_WM, self.b_MW, self.alpha = nr["b_W_M"], nr["b_M_W"], nr["alpha"]
        hw = d["henry_water"]
        self.henry_scale = henry_scale
        self.hcp298 = np.array([hw["Hcp298"].get(c, 0.0) for c in self.names])
        self.hC = np.array([hw["C"].get(c, 0.0) for c in self.names])
        self.c_w = hw["c_w"]

    # ------------------------------------------------------------------ ideal gas (NASA 7)
    def _coef(self, i, T):
        c = self.nasa[i]
        if T < c["Tmin"] - 10.0 or T > c["Tmax"] + 1e-9:      # 10 K extrapolation below Tmin (N2: 300 K -> T0 = 298.15 K)
            raise PropertyRangeError("T = %.1f K outside the NASA range of %s" % (T, self.names[i]))
        return c["low"] if T <= c["Tmid"] else c["high"]

    def cp_ig(self, T):
        out = np.empty(self.n)
        for i in range(self.n):
            a = self._coef(i, T)
            out[i] = self.R * (a[0] + a[1] * T + a[2] * T ** 2 + a[3] * T ** 3 + a[4] * T ** 4)
        return out

    def h_ig(self, T):
        """Ideal-gas molar enthalpy incl. enthalpy of formation, J/mol."""
        out = np.empty(self.n)
        for i in range(self.n):
            a = self._coef(i, T)
            out[i] = self.R * T * (a[0] + a[1] * T / 2 + a[2] * T ** 2 / 3 + a[3] * T ** 3 / 4 + a[4] * T ** 4 / 5 + a[5] / T)
        return out

    def s0_ig(self, T):
        """Ideal-gas standard entropy at 1 bar, J/(mol K)."""
        out = np.empty(self.n)
        for i in range(self.n):
            a = self._coef(i, T)
            out[i] = self.R * (a[0] * np.log(T) + a[1] * T + a[2] * T ** 2 / 2 + a[3] * T ** 3 / 3 + a[4] * T ** 4 / 4 + a[6])
        return out

    def g0_ig(self, T):
        return self.h_ig(T) - T * self.s0_ig(T)

    # ------------------------------------------------------------------ SRK gas phase
    def _srk_pure(self, T):
        m0, m1, m2 = self.m_coef
        m = m0 + m1 * self.omega + m2 * self.omega ** 2
        ac = self.Oa * self.R ** 2 * self.Tc ** 2 / self.Pc
        sq = 1.0 + m * (1.0 - np.sqrt(T / self.Tc))
        a = ac * sq ** 2
        da = -ac * m * sq / np.sqrt(T * self.Tc)
        b = self.Ob * self.R * self.Tc / self.Pc
        return a, da, b

    @staticmethod
    def _roots(A, B):
        r = np.roots([1.0, -1.0, A - B - B * B, -A * B])
        real = np.sort(r[np.abs(r.imag) < 1e-9].real)
        real = real[real > B]
        out = []
        for z in real:
            for _ in range(30):
                f = z ** 3 - z ** 2 + (A - B - B * B) * z - A * B
                df = 3 * z ** 2 - 2 * z + (A - B - B * B)
                dz = f / df; z -= dz
                if abs(dz) < 1e-15:
                    break
            out.append(z)
        return np.array(out)

    def srk(self, T, P, y, root="V"):
        """SRK mixture: Z, ln phi_i, H^R (J/mol), S^R (J/(mol K)) and molar volume (m3/mol)."""
        y = np.asarray(y, float); y = y / y.sum()
        R = self.R
        a, da, b = self._srk_pure(T)
        sa = np.sqrt(a)
        aij = (1.0 - self.kij) * np.outer(sa, sa)
        daij = (1.0 - self.kij) * (np.outer(da, a) + np.outer(a, da)) / (2.0 * np.outer(sa, sa))
        am, dam, bm = y @ aij @ y, y @ daij @ y, float(y @ b)
        A = am * P / (R * T) ** 2; B = bm * P / (R * T)
        roots = self._roots(A, B)
        if roots.size == 0:
            raise PropertyRangeError("SRK: no physical root at %.1f K, %.2f bar" % (T, P / 1e5))
        Z = roots[-1] if root == "V" else roots[0]
        L = np.log(1.0 + B / Z)
        lnphi = b / bm * (Z - 1.0) - np.log(Z - B) - A / B * (2.0 * (aij @ y) / am - b / bm) * L
        HR = R * T * (Z - 1.0) + (T * dam - am) / bm * L
        GR = R * T * (Z - 1.0 - np.log(Z - B) - A / B * L)
        return {"Z": float(Z), "lnphi": lnphi, "HR": float(HR), "SR": float((HR - GR) / T), "GR": float(GR),
                "v": float(Z * R * T / P), "nroots": int(roots.size)}

    # ------------------------------------------------------------------ condensables: Psat, Poynting, liquid volume
    def psat(self, T):
        C1, C2, C3, C4, C5 = self.ps
        if np.any(T < self.ps_Tmin) or np.any(T > self.ps_Tmax):
            raise PropertyRangeError("T = %.1f K outside the DIPPR-101 range" % T)
        return np.exp(C1 + C2 / T + C3 * np.log(T) + C4 * T ** C5)        # [H2O, CH3OH]

    def v_liq(self, T):
        """Saturated liquid molar volumes [H2O, CH3OH], m3/mol."""
        rl = self.rl
        tau = 1.0 - T / rl["water_Tc"]
        if tau <= 0.05:
            raise PropertyRangeError("water liquid density outside range")
        rw = rl["water_rho_c"] * (1.0 + sum(bk * tau ** e for bk, e in zip(rl["water_b"], rl["water_e"])))
        m = rl["methanol"]
        if T > 0.95 * m["C3"]:
            raise PropertyRangeError("methanol liquid density outside range")
        rho_m = m["C1"] / m["C2"] ** (1.0 + (1.0 - T / m["C3"]) ** m["C4"])
        return np.array([self.MW[H2O] / rw, 1.0 / rho_m])

    def tsat_water(self, P):
        T = 373.15
        for _ in range(80):
            f = np.log(self.psat(T)[0] / P)
            h = 1e-3
            df = (np.log(self.psat(T + h)[0] / P) - f) / h
            dT = f / df; T -= dT
            if abs(dT) < 1e-10:
                return T
        raise PropertyRangeError("water Tsat did not converge")

    def _f_pure(self, T, P):
        """Pure-liquid fugacity of H2O and CH3OH: phi_sat Psat exp[vL (P - Psat)/RT]."""
        ps = self.psat(T); vl = self.v_liq(T)
        out = np.empty(2)
        for k, i in enumerate(COND):
            y = np.zeros(self.n); y[i] = 1.0
            phis = self.srk(T, ps[k], y, "V")["lnphi"][i]
            out[k] = np.exp(phis) * ps[k] * np.exp(vl[k] * (P - ps[k]) / (self.R * T))
        return out

    # ------------------------------------------------------------------ NRTL (water-methanol)
    def ln_gamma_solvent(self, xs, T):
        """ln gamma of [H2O, CH3OH] in the binary solvent (salt-free mole fractions xs)."""
        x1, x2 = xs
        t12, t21 = self.b_WM / T, self.b_MW / T
        G12, G21 = np.exp(-self.alpha * t12), np.exp(-self.alpha * t21)
        lg1 = x2 ** 2 * (t21 * (G21 / (x1 + x2 * G21)) ** 2 + t12 * G12 / (x2 + x1 * G12) ** 2)
        lg2 = x1 ** 2 * (t12 * (G12 / (x2 + x1 * G12)) ** 2 + t21 * G21 / (x1 + x2 * G21) ** 2)
        return np.array([lg1, lg2])

    # ------------------------------------------------------------------ Henry (dissolved gases)
    def henry(self, T):
        """Henry volatility H_j = c_w / Hcp_j (Pa) for the gases; 0 for condensables."""
        H = np.zeros(self.n)
        for j in GASES:
            hcp = self.hcp298[j] * np.exp(self.hC[j] * (1.0 / T - 1.0 / 298.15))
            H[j] = self.c_w / hcp / self.henry_scale
        return H

    # ------------------------------------------------------------------ liquid fugacities and K values
    def ln_f_liq_over_x(self, T, P, x):
        """ln(f_i / x_i) for every component in the liquid (Pa)."""
        x = np.asarray(x, float)
        out = np.empty(self.n)
        xs = np.array([x[H2O], x[MEOH]]); xs = xs / xs.sum() if xs.sum() > 0 else np.array([1.0, 0.0])
        lg = self.ln_gamma_solvent(xs, T)
        fp = self._f_pure(T, P)
        out[H2O] = lg[0] + np.log(fp[0]); out[MEOH] = lg[1] + np.log(fp[1])
        H = self.henry(T)
        for j in GASES:
            out[j] = np.log(H[j])
        return out

    def K_values(self, T, P, x, y):
        lnphiV = self.srk(T, P, y, "V")["lnphi"]
        return np.exp(self.ln_f_liq_over_x(T, P, x) - lnphiV - np.log(P))

    # ------------------------------------------------------------------ phase properties h, s, g
    def gas(self, T, P, y):
        y = np.asarray(y, float); y = y / y.sum()
        r = self.srk(T, P, y, "V")
        hig, s0 = self.h_ig(T), self.s0_ig(T)
        yl = np.where(y > 0, y * np.log(np.where(y > 0, y, 1.0)), 0.0)
        h = float(y @ hig) + r["HR"]
        s = float(y @ s0) - self.R * float(yl.sum()) - self.R * np.log(P / self.P0) + r["SR"]
        return {"h": h, "s": s, "g": h - T * s, "Z": r["Z"], "v": r["v"], "rho_molar": 1.0 / r["v"]}

    def gE_RT(self, xs, T):
        x1, x2 = xs
        t12, t21 = self.b_WM / T, self.b_MW / T
        G12, G21 = np.exp(-self.alpha * t12), np.exp(-self.alpha * t21)
        return x1 * x2 * (t21 * G21 / (x1 + x2 * G21) + t12 * G12 / (x2 + x1 * G12))

    def pure_liquid(self, T, P):
        """Pure liquid H2O and CH3OH: h (J/mol), s (J/(mol K)) from the saturated SRK vapour minus the DIPPR-106
        enthalpy of vaporisation (Hvap/T for the entropy), plus the liquid pressure term v (P - Psat) in h."""
        ps = self.psat(T); vl = self.v_liq(T); hv = self.hvap_dippr(T)
        hig, s0 = self.h_ig(T), self.s0_ig(T)
        h = np.empty(2); s = np.empty(2)
        for k, i in enumerate(COND):
            y = np.zeros(self.n); y[i] = 1.0
            r = self.srk(T, ps[k], y, "V")
            hv_sat = hig[i] + r["HR"]
            sv_sat = s0[i] - self.R * np.log(ps[k] / self.P0) + r["SR"]
            h[k] = hv_sat - hv[k] + vl[k] * (P - ps[k])
            s[k] = sv_sat - hv[k] / T
        return h, s

    def liquid(self, T, P, x, dT=1e-3):
        """Liquid mixture h, s, g. Condensables: pure liquid (above) + NRTL excess functions on the solvent;
        dissolved gases: ideal-dilute Henry solutes, h_j = h_ig,j - R C_j, s_j = s0_j - R ln(x_j H_j / P0) - R C_j / T."""
        x = np.asarray(x, float); x = x / x.sum()
        hL, sL = self.pure_liquid(T, P)
        xs_tot = x[H2O] + x[MEOH]
        h = x[H2O] * hL[0] + x[MEOH] * hL[1]
        s = x[H2O] * sL[0] + x[MEOH] * sL[1]
        for i in COND:
            if x[i] > 0:
                s -= self.R * x[i] * np.log(x[i])
        if x[H2O] > 0 and x[MEOH] > 0:
            xs = np.array([x[H2O], x[MEOH]]) / xs_tot
            gE = self.gE_RT(xs, T)
            hE = -self.R * T ** 2 * (self.gE_RT(xs, T + dT) - self.gE_RT(xs, T - dT)) / (2 * dT)
            h += xs_tot * hE
            s += xs_tot * (hE - self.R * T * gE) / T
            # solvent mixing entropy is counted with the total mole fractions above; correct to the solvent basis
        hig, s0 = self.h_ig(T), self.s0_ig(T)
        H = self.henry(T)
        for j in GASES:
            if x[j] > 0:
                h += x[j] * (hig[j] - self.R * self.hC[j])
                s += x[j] * (s0[j] - self.R * np.log(x[j] * H[j] / self.P0) - self.R * self.hC[j] / T)
        v = self.v_mix_liq(T, x)
        return {"h": float(h), "s": float(s), "g": float(h - T * s), "v": v, "rho_molar": 1.0 / v}

    def v_mix_liq(self, T, x):
        """Liquid molar volume: ideal mixing of water and methanol; dissolved gases counted at the solvent volume."""
        vl = self.v_liq(T)
        xs = x[H2O] + x[MEOH]
        if xs <= 0:
            return float(vl[0])
        vs = (x[H2O] * vl[0] + x[MEOH] * vl[1]) / xs
        return float(vs)

    def hvap_model(self, T):
        """Enthalpy of vaporisation of pure H2O and CH3OH implied by the model (pure saturated vapour minus liquid)."""
        ps = self.psat(T)
        out = np.empty(2)
        for k, i in enumerate(COND):
            z = np.zeros(self.n); z[i] = 1.0
            out[k] = self.gas(T, ps[k], z)["h"] - self.liquid(T, ps[k], z)["h"]
        return out

    def hvap_dippr(self, T):
        Tr = T / self.hv_Tc
        C1, C2, C3, C4 = self.hv
        return C1 * (1.0 - Tr) ** (C2 + C3 * Tr + C4 * Tr ** 2)

    # ------------------------------------------------------------------ oxygen (electrolyser by-product), ideal gas
    def o2_gas(self, T, P):
        c = self.db["nasa7_O2"]["value"]
        a = c["low"] if T <= c["Tmid"] else c["high"]
        R = self.R
        h = R * T * (a[0] + a[1] * T / 2 + a[2] * T ** 2 / 3 + a[3] * T ** 3 / 4 + a[4] * T ** 4 / 5 + a[5] / T)
        s = R * (a[0] * np.log(T) + a[1] * T + a[2] * T ** 2 / 2 + a[3] * T ** 3 / 3 + a[4] * T ** 4 / 4 + a[6]) - R * np.log(P / self.P0)
        return {"h": h, "s": s, "g": h - T * s, "MW": self.db["nasa7_O2"]["MW"] / 1000.0}

    # ------------------------------------------------------------------ pure water (steam system)
    def water_sat(self, T):
        """Saturated water at T: P (Pa), h_f, h_g (J/mol), s_f, s_g (J/(mol K)) from the same model as the process."""
        if not (273.16 <= T <= 0.97 * self.hv_Tc[0]):
            raise PropertyRangeError("saturated water at %.1f K is outside 273.16 K - 0.97 Tc (%.1f K): "
                                     "steam drum or utility temperature not physical" % (T, 0.97 * self.hv_Tc[0]))
        C1, C2, C3, C4, C5 = [a[0] for a in self.ps]
        P = float(np.exp(C1 + C2 / T + C3 * np.log(T) + C4 * T ** C5))
        z = np.zeros(self.n); z[H2O] = 1.0
        g = self.gas(T, P, z)
        Tr = T / self.hv_Tc[0]
        C1h, C2h, C3h, C4h = [a[0] for a in self.hv]
        hv = C1h * (1.0 - Tr) ** (C2h + C3h * Tr + C4h * Tr ** 2)
        return {"T": T, "P": P, "hg": g["h"], "sg": g["s"], "hf": g["h"] - hv, "sf": g["s"] - hv / T, "hv": hv}

    def water_tsat(self, P):
        T = 373.15
        for _ in range(100):
            f = np.log(self.water_sat(T)["P"] / P)
            df = (np.log(self.water_sat(T + 1e-3)["P"] / P) - f) / 1e-3
            dT = f / df; T -= dT
            if abs(dT) < 1e-11:
                return T
        raise PropertyRangeError("water Tsat did not converge")

    def water_liquid(self, T, P):
        """Compressed/sub-cooled liquid water: saturated liquid at T plus v (P - Psat) (h) ; s of saturated liquid."""
        w = self.water_sat(T)
        rl = self.rl
        tau = 1.0 - T / rl["water_Tc"]
        rw = rl["water_rho_c"] * (1.0 + sum(bk * tau ** e for bk, e in zip(rl["water_b"], rl["water_e"])))
        v = self.MW[H2O] / rw
        return {"h": w["hf"] + v * (P - w["P"]), "s": w["sf"], "v": v, "rho": rw}

    # ------------------------------------------------------------------ mixtures and streams
    def molar_mass(self, z):
        return float(np.dot(z, self.MW))

    def state(self, T, P, z, beta, x, y):
        """Molar h, s of a (possibly two-phase) stream: beta = vapour fraction with phase compositions x, y."""
        hs = np.zeros(2)
        out = {"h": 0.0, "s": 0.0}
        if beta > 0:
            gv = self.gas(T, P, y); out["h"] += beta * gv["h"]; out["s"] += beta * gv["s"]
        if beta < 1:
            gl = self.liquid(T, P, x); out["h"] += (1 - beta) * gl["h"]; out["s"] += (1 - beta) * gl["s"]
        return out
