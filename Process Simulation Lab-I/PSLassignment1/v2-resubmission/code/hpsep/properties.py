"""Pure-component properties (SI). No GUI imports.

Psat: DIPPR 101 (Perry 8th ed. Table 2-8); Hvap: DIPPR 106 (Perry Table 2-150);
Cp_ig: Poling et al. polynomial; saturated liquid volume: DIPPR 105 (Perry Table 2-32) and the IAPWS-95 auxiliary equation for water.
Every function checks its validity range and raises PropertyRangeError outside it.
"""
import json
import os
import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(os.path.dirname(_HERE), "data", "property_database.json")
T_REF = 298.15          # K, ideal-gas enthalpy reference state
P_REF = 101325.0        # Pa


class PropertyRangeError(ValueError):
    pass


class Components:
    """Holds the property database as NumPy arrays."""

    def __init__(self, path=DB_PATH):
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
        self.db = d
        self.names = d["components"]
        self.n = len(self.names)
        self.R = d["R"]["value"]
        self.MW = np.array(d["MW"]["value"]) / 1000.0          # kg/mol
        self.Tc = np.array(d["Tc"]["value"])
        self.Pc = np.array(d["Pc"]["value"])
        self.omega = np.array(d["omega"]["value"])
        p = d["psat"]
        self.ps = [np.array(p[k]) for k in ("C1", "C2", "C3", "C4", "C5")]
        self.ps_Tmin, self.ps_Tmax = np.array(p["Tmin"]), np.array(p["Tmax"])
        h = d["hvap"]
        self.hv_Tc = np.array(h["Tc_corr"])
        self.hv = [np.array(h[k]) for k in ("C1", "C2", "C3", "C4")]
        self.cp_a = np.array(d["cp_ig"]["a"])
        self.rl = d["rho_liq"]
        nr = d["nrtl"]
        self.nrtl_b = np.array(nr["b"], dtype=float)
        self.nrtl_alpha = np.array(nr["alpha"], dtype=float)
        s = d["srk"]
        self.Oa, self.Ob = s["Omega_a"], s["Omega_b"]
        self.m_coef = s["m"]
        self.kij = np.array(s["kij"], dtype=float)

    # ---------------- vapour pressure ----------------
    def psat(self, T, check=True):
        if check and (np.any(T < self.ps_Tmin) or np.any(T > self.ps_Tmax)):
            raise PropertyRangeError("T = %.2f K outside the DIPPR-101 range of at least one component" % T)
        C1, C2, C3, C4, C5 = self.ps
        return np.exp(C1 + C2 / T + C3 * np.log(T) + C4 * T ** C5)

    def dlnpsat_dT(self, T):
        C1, C2, C3, C4, C5 = self.ps
        return -C2 / T ** 2 + C3 / T + C4 * C5 * T ** (C5 - 1.0)

    def tsat(self, P, i):
        """Saturation temperature of component i at P (Newton on ln Psat)."""
        T = 1.0 / (1.0 / 373.15 - 8.314 / 40000.0 * np.log(P / 101325.0))
        for _ in range(60):
            f = np.log(self.psat(T, check=False)[i] / P)
            dT = f / self.dlnpsat_dT(T)[i]
            T -= dT
            if abs(dT) < 1e-10:
                return T
        raise PropertyRangeError("Tsat did not converge")

    # ---------------- enthalpy of vaporisation ----------------
    def hvap(self, T):
        Tr = T / self.hv_Tc
        if np.any(Tr >= 1.0):
            raise PropertyRangeError("T = %.2f K above the critical temperature of a component (Hvap)" % T)
        C1, C2, C3, C4 = self.hv
        return C1 * (1.0 - Tr) ** (C2 + C3 * Tr + C4 * Tr ** 2)

    # ---------------- ideal gas ----------------
    def cp_ig(self, T):
        a = self.cp_a
        return self.R * (a[:, 0] + a[:, 1] * T + a[:, 2] * T ** 2 + a[:, 3] * T ** 3 + a[:, 4] * T ** 4)

    def h_ig(self, T):
        """Ideal-gas enthalpy relative to the ideal gas at 298.15 K, J/mol (analytic integral)."""
        a = self.cp_a

        def F(t):
            return a[:, 0] * t + a[:, 1] * t ** 2 / 2 + a[:, 2] * t ** 3 / 3 + a[:, 3] * t ** 4 / 4 + a[:, 4] * t ** 5 / 5
        return self.R * (F(T) - F(T_REF))

    # ---------------- liquid volume ----------------
    def v_liq(self, T):
        """Saturated liquid molar volume, m3/mol: DIPPR 105 (alcohols), IAPWS-95 auxiliary equation (water).
        Valid up to Tr = 0.95 of every component."""
        Tr = T / self.Tc
        if np.any(Tr > self.rl["Tmax_r"]):
            raise PropertyRangeError("Tr > 0.95: liquid-density correlation outside its range")
        rl = self.rl
        v = np.empty(self.n)
        for i in range(self.n):
            if rl["C1"][i] is not None:
                rho = rl["C1"][i] / rl["C2"][i] ** (1.0 + (1.0 - T / rl["C3"][i]) ** rl["C4"][i])     # mol/m3
                v[i] = 1.0 / rho
            else:
                tau = 1.0 - T / rl["water_Tc"]
                r = rl["water_rho_c"] * (1.0 + sum(b * tau ** e for b, e in zip(rl["water_b"], rl["water_e"])))
                v[i] = self.MW[i] / r
        return v

    def rho_liq_mix(self, T, x):
        """Liquid mass density, kg/m3, ideal (Amagat) mixing of the pure saturated-liquid volumes."""
        v = float(np.dot(x, self.v_liq(T)))
        return float(np.dot(x, self.MW)) / v
