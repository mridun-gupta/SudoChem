"""Property models (statement Section 20 module property_models). SI units in and out (T in K, P in Pa).

Salt      molten nitrate salt: rho, cp, mu, k as published polynomials in degC (Zavoico 2001 for solar salt), with exact
          integrals for enthalpy and entropy (incompressible liquid with a flow-work term):
              h(T, P) = int_T0^T cp dT + (P - P_atm)/rho(T)          s(T) = int_T0^T cp/T dT
              ex(T, P) = h - T0 s     (physical exergy relative to the dead state T0, P_atm)
Air       ideal gas, Sutherland viscosity and conductivity, constant cp (film properties for convection).
Heat transfer correlations: Churchill-Bernstein (cylinder in cross-flow), Churchill-Chu (vertical surface, natural),
          McAdams (hot horizontal surface facing up), flat-plate forced convection, radiation.
Friction:  Colebrook-White (solved by Brent), Churchill 1977 and Haaland (checks), 64/Re laminar.
Insulation: mineral-wool k(Tm) quadratic in the mean temperature.
"""
import math

from scipy.optimize import brentq

from .input_validation import load_db

C2K = 273.15


class Salt:
    def __init__(self, name="solar_salt", db=None, T0=298.15, P_atm=101325.0):
        db = db or load_db()
        self.key = name
        d = db["salts"][name]
        self.name = d["name"]
        self.T0, self.P_atm = T0, P_atm
        self.rho_c = d["rho"]["value"]
        cp = list(d["cp"]["value"]) + [0.0] * (3 - len(d["cp"]["value"]))
        self.a, self.b, self.c = cp[0], cp[1], cp[2]
        self.mu_poly = d["mu"]["value"] if "mu" in d else None
        self.mu_pow = d["mu_pow"]["value"] if "mu_pow" in d else None
        self.k_c = d["k"]["value"]
        self.T_freeze = d["T_freeze"]["value"] + C2K
        self.T_max = d["T_max"]["value"] + C2K
        self.h_fus = d["h_fus"]["value"]
        self.cp_solid = d["cp_solid"]["value"]
        self.price_usd = d["price"]["value"]
        self.range = [x + C2K for x in d["rho"]["range"]]
        # cp as A + B T + C T^2 with T in K (for the entropy integral)
        t = C2K
        self.A = self.a - self.b * t + self.c * t * t
        self.B = self.b - 2.0 * self.c * t
        self.C = self.c

    # ---- correlations (T in K)
    def rho(self, T):
        t = T - C2K
        return self.rho_c[0] + self.rho_c[1] * t

    def cp(self, T):
        t = T - C2K
        return self.a + self.b * t + self.c * t * t

    def mu(self, T):
        t = T - C2K
        if self.mu_poly is not None:
            p = self.mu_poly
            return 1e-3 * (p[0] + p[1] * t + p[2] * t * t + p[3] * t ** 3)
        return self.mu_pow[0] * t ** self.mu_pow[1]          # Pa s (Kearney 2003 fit, T in degC)

    def k(self, T):
        t = T - C2K
        return self.k_c[0] + self.k_c[1] * t

    def Pr(self, T):
        return self.cp(T) * self.mu(T) / self.k(T)

    # ---- caloric functions (exact integrals of the cp polynomial)
    def hT(self, T):
        """Sensible enthalpy int_T0^T cp dT  [J/kg]."""
        t, t0 = T - C2K, self.T0 - C2K
        return self.a * (t - t0) + self.b / 2.0 * (t * t - t0 * t0) + self.c / 3.0 * (t ** 3 - t0 ** 3)

    def h(self, T, P=None):
        """Stream enthalpy including flow work (P - P_atm)/rho  [J/kg]."""
        P = self.P_atm if P is None else P
        return self.hT(T) + (P - self.P_atm) / self.rho(T)

    def s(self, T):
        """Entropy int_T0^T cp/T dT  [J/(kg K)] (incompressible liquid: no pressure term)."""
        T0 = self.T0
        return self.A * math.log(T / T0) + self.B * (T - T0) + self.C / 2.0 * (T * T - T0 * T0)

    def ex(self, T, P=None):
        """Physical flow exergy relative to (T0, P_atm)  [J/kg]."""
        return self.h(T, P) - self.T0 * self.s(T)

    def T_from_hT(self, hT, T_guess=700.0):
        """Inverse of hT by Newton (cp > 0 everywhere in range)."""
        T = T_guess
        for _ in range(50):
            f = self.hT(T) - hT
            dT = f / self.cp(T)
            T -= dT
            if abs(dT) < 1e-10:
                return T
        raise RuntimeError("T_from_hT did not converge")

    def T_from_hT_vec(self, hT, T_guess):
        """Vectorised Newton inverse of hT for numpy arrays."""
        import numpy as np
        T = np.array(T_guess, float, copy=True)
        for _ in range(50):
            d = (self.hT(T) - hT) / self.cp(T)
            T = T - d
            if np.max(np.abs(d)) < 1e-10:
                return T
        raise RuntimeError("T_from_hT_vec did not converge")

    def s_vec(self, T):
        import numpy as np
        T0 = self.T0
        return self.A * np.log(T / T0) + self.B * (T - T0) + self.C / 2.0 * (T * T - T0 * T0)

    def T_from_h(self, h, P, T_guess=700.0):
        """Inverse of h(T, P) = hT(T) + (P - P_atm)/rho(T) by Newton."""
        T = T_guess
        dP = P - self.P_atm
        for _ in range(50):
            r = self.rho(T)
            f = self.hT(T) + dP / r - h
            df = self.cp(T) - dP * self.rho_c[1] / (r * r)
            d = f / df
            T -= d
            if abs(d) < 1e-10:
                return T
        raise RuntimeError("T_from_h did not converge")

    def cp_mean(self, T1, T2):
        return (self.hT(T2) - self.hT(T1)) / (T2 - T1)

    def check_range(self, T, what=""):
        lo = self.T_freeze
        if T < lo or T > self.T_max + 1e-9:
            return "%s %.1f degC outside the liquid range %.0f-%.0f degC" % (what, T - C2K, lo - C2K, self.T_max - C2K)
        return ""


class Air:
    def __init__(self, db=None):
        db = db or load_db()
        a = db["air"]
        self.mu0, self.Tm0, self.Sm = a["mu_sutherland"]["value"]
        self.k0, self.Tk0, self.Sk = a["k_sutherland"]["value"]
        self.cp_c = a["cp"]["value"]
        c = db["constants"]
        self.R = c["R"]["value"] / c["M_air"]["value"]

    def rho(self, T, P=101325.0):
        return P / (self.R * T)

    def mu(self, T):
        return self.mu0 * (T / self.Tm0) ** 1.5 * (self.Tm0 + self.Sm) / (T + self.Sm)

    def k(self, T):
        return self.k0 * (T / self.Tk0) ** 1.5 * (self.Tk0 + self.Sk) / (T + self.Sk)

    def cp(self, T):
        return self.cp_c

    def nu(self, T, P=101325.0):
        return self.mu(T) / self.rho(T, P)

    def Pr(self, T):
        return self.cp(T) * self.mu(T) / self.k(T)


# --------------------------------------------------------------------------------- heat-transfer correlations
def h_cyl_crossflow(air, D, U, Tf):
    """Churchill-Bernstein (1977) average h for a cylinder in cross-flow; valid Re Pr > 0.2."""
    Re = U * D / air.nu(Tf)
    Pr = air.Pr(Tf)
    Nu = 0.3 + 0.62 * Re ** 0.5 * Pr ** (1 / 3) / (1 + (0.4 / Pr) ** (2 / 3)) ** 0.25 * (1 + (Re / 282000.0) ** 0.625) ** 0.8
    return Nu * air.k(Tf) / D, Re


def h_vertical_natural(air, H, Ts, Ta, g=9.80665):
    """Churchill-Chu (1975) natural convection, vertical surface of height H."""
    Tf = 0.5 * (Ts + Ta)
    beta = 1.0 / Tf
    nu = air.nu(Tf); alpha = air.k(Tf) / (air.rho(Tf) * air.cp(Tf))
    Ra = g * beta * abs(Ts - Ta) * H ** 3 / (nu * alpha)
    Pr = air.Pr(Tf)
    Nu = (0.825 + 0.387 * Ra ** (1 / 6) / (1 + (0.492 / Pr) ** (9 / 16)) ** (8 / 27)) ** 2
    return Nu * air.k(Tf) / H


def h_horizontal_up(air, L, Ts, Ta, g=9.80665):
    """McAdams: hot surface facing up, Nu = 0.15 Ra^(1/3) (turbulent, Ra 1e7-1e11), L = area/perimeter."""
    Tf = 0.5 * (Ts + Ta)
    beta = 1.0 / Tf
    nu = air.nu(Tf); alpha = air.k(Tf) / (air.rho(Tf) * air.cp(Tf))
    Ra = g * beta * abs(Ts - Ta) * L ** 3 / (nu * alpha)
    Nu = 0.54 * Ra ** 0.25 if Ra < 1e7 else 0.15 * Ra ** (1 / 3)
    return Nu * air.k(Tf) / L


def h_flat_plate_forced(air, L, U, Tf):
    """Average h over a plate of length L, mixed laminar-turbulent boundary layer (Re_crit 5e5)."""
    Re = U * L / air.nu(Tf)
    Pr = air.Pr(Tf)
    if Re < 5e5:
        Nu = 0.664 * Re ** 0.5 * Pr ** (1 / 3)
    else:
        Nu = (0.037 * Re ** 0.8 - 871.0) * Pr ** (1 / 3)
    return Nu * air.k(Tf) / L


def h_mixed(h_forced, h_nat):
    """Combined forced + natural convection (assisting), n = 3 (Churchill)."""
    return (h_forced ** 3 + h_nat ** 3) ** (1 / 3)


def h_rad(eps, Ts, Tsky, sigma=5.670374419e-8):
    """Linearised radiation coefficient referred to (Ts - Tsky)."""
    if abs(Ts - Tsky) < 1e-9:
        return 4 * eps * sigma * Ts ** 3
    return eps * sigma * (Ts ** 4 - Tsky ** 4) / (Ts - Tsky)


def k_mineral_wool(db, Tm):
    a, b, c = db["insulation"]["mineral_wool_k"]["value"]
    t = Tm - C2K
    return a + b * t + c * t * t


def k_mw_integral_mean(db, T1, T2):
    """Exact mean conductivity over [T1, T2] for the quadratic k(t): (1/dT) int k dT (Kirchhoff transform)."""
    a, b, c = db["insulation"]["mineral_wool_k"]["value"]
    t1, t2 = T1 - C2K, T2 - C2K
    if abs(t2 - t1) < 1e-9:
        return a + b * t1 + c * t1 * t1
    F = lambda t: a * t + b * t * t / 2 + c * t ** 3 / 3
    return (F(t2) - F(t1)) / (t2 - t1)


# --------------------------------------------------------------------------------- friction factors
def f_colebrook(Re, rel_rough):
    """Darcy friction factor. Laminar 64/Re below Re 2300; Colebrook-White solved by Brent on 1/sqrt(f) above 4000;
    linear blend in the transition region (stated approximation). Returns (f, iterations)."""
    if Re <= 0:
        raise ValueError("Reynolds number must be positive")
    if Re < 2300.0:
        return 64.0 / Re, 0

    def cb(Re_):
        g = lambda x: x + 2.0 * math.log10(rel_rough / 3.7 + 2.51 * x / Re_)
        x, r = brentq(g, 1.0, 30.0, xtol=1e-14, rtol=1e-14, full_output=True)
        return 1.0 / (x * x), r.iterations
    if Re < 4000.0:
        f4, it = cb(4000.0)
        w = (Re - 2300.0) / 1700.0
        return (1 - w) * 64.0 / 2300.0 + w * f4, it
    return cb(Re)


def f_churchill(Re, rel_rough):
    """Churchill (1977) explicit friction factor, all regimes (Darcy)."""
    A = (2.457 * math.log(1.0 / ((7.0 / Re) ** 0.9 + 0.27 * rel_rough))) ** 16
    Bc = (37530.0 / Re) ** 16
    return 8.0 * ((8.0 / Re) ** 12 + 1.0 / (A + Bc) ** 1.5) ** (1 / 12)


def f_haaland(Re, rel_rough):
    return (-1.8 * math.log10((rel_rough / 3.7) ** 1.11 + 6.9 / Re)) ** -2
