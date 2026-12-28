"""CALC-10 property layer (shared by calc10_engine.py and the independent check).
All properties are referenced to the dead state T0 = 298.15 K, P0 = 101.325 kPa (DBP-31).
Sources: water/steam IAPWS-95 via CoolProp (PR-W*); Therminol 66 manufacturer table SRC-03
(cp, rho, p_v rows, PR-T*); quartzite cp SRC-28 fit + A-041 bridge; concrete cp SRC-13 linear
(extrapolated below 200 C, U-10r); steel cp 500 J/kg K (A-070); N2 via CoolProp.
Liquids are treated as incompressible for the oil (EQ-E02 beta-term neglected, checked in CALC-10).
"""
import math
import numpy as np
import CoolProp.CoolProp as CP

T0, P0 = 298.15, 101325.0
RU = 8.314462618

# ---------------------------------------------------------------- water tables at fixed p
class WaterP:
    """IAPWS-95 liquid tables at fixed pressure p: h(T), s(T), rho(T); inverse T(h)."""
    def __init__(self, p, Tmax):
        self.p = p
        self.T = np.arange(274.0, Tmax, 0.02)
        self.h = CP.PropsSI("H", "T", self.T, "P", p, "Water")
        self.s = CP.PropsSI("S", "T", self.T, "P", p, "Water")
        self.d = CP.PropsSI("D", "T", self.T, "P", p, "Water")
    def H(self, T): return float(np.interp(T, self.T, self.h))
    def S(self, T): return float(np.interp(T, self.T, self.s))
    def rho(self, T): return float(np.interp(T, self.T, self.d))
    def T_of_h(self, h): return float(np.interp(h, self.h, self.T))
    def cp(self, T): return (self.H(T + 0.05) - self.H(T - 0.05)) / 0.1

H_W0 = CP.PropsSI("H", "T", T0, "P", P0, "Water")
S_W0 = CP.PropsSI("S", "T", T0, "P", P0, "Water")

class SatVap:
    """Saturated water vapour (Q = 1) as function of T; p_sat(T)."""
    def __init__(self):
        self.T = np.arange(373.15, 500.0, 0.05)
        self.h = CP.PropsSI("H", "T", self.T, "Q", 1, "Water")
        self.s = CP.PropsSI("S", "T", self.T, "Q", 1, "Water")
        self.d = CP.PropsSI("D", "T", self.T, "Q", 1, "Water")
        self.p = CP.PropsSI("P", "T", self.T, "Q", 1, "Water")
    def H(self, T): return float(np.interp(T, self.T, self.h))
    def S(self, T): return float(np.interp(T, self.T, self.s))
    def rho(self, T): return float(np.interp(T, self.T, self.d))
    def psat(self, T): return float(np.interp(T, self.T, self.p))

# ---------------------------------------------------------------- Therminol 66 (SRC-03)
T66_CP = [(300.15, 1580), (422.15, 2010), (433.15, 2050), (477.15, 2210), (500.15, 2290),
          (511.15, 2330), (566.15, 2540), (577.15, 2590), (618.15, 2740), (633.15, 2810)]
T66_RHO = [(300.15, 1003), (422.15, 921), (433.15, 914), (477.15, 882), (500.15, 866),
           (511.15, 857), (566.15, 814), (577.15, 805), (618.15, 772), (633.15, 757)]
T66_PV = [(422.15, 380), (433.15, 580), (477.15, 2550), (500.15, 4910), (511.15, 6680),
          (566.15, 26500), (577.15, 33900), (618.15, 75400), (633.15, 103000)]
M_T66 = 0.252                      # kg/mol (SRC-03)
TB_T66 = 632.15                    # K normal boiling point (SRC-03)
DHVAP_T66 = 88.0 * TB_T66 / M_T66  # J/kg — Trouton's rule (~88 J/mol K) estimate, labelled A-112

def _pl(tab, T):
    xs = [a for a, _ in tab]; ys = [b for _, b in tab]
    if T <= xs[0]:   # linear extrapolation with first segment (flagged: only 298.15 -> 300.15 K)
        return ys[0] + (ys[1] - ys[0]) / (xs[1] - xs[0]) * (T - xs[0])
    return float(np.interp(T, xs, ys))

class Solidlike:
    """Incompressible material with cp(T): h(T) = int_T0^T cp dT, s(T) = int_T0^T cp/T dT."""
    def __init__(self, cpfun, Tlo=290.0, Thi=640.0, dT=0.02):
        self.T = np.arange(Tlo, Thi, dT)
        cp = np.array([cpfun(t) for t in self.T])
        h = np.concatenate([[0], np.cumsum(0.5 * (cp[1:] + cp[:-1]) * np.diff(self.T))])
        g = cp / self.T
        s = np.concatenate([[0], np.cumsum(0.5 * (g[1:] + g[:-1]) * np.diff(self.T))])
        self.h = h - np.interp(T0, self.T, h); self.s = s - np.interp(T0, self.T, s)
        self.cpf = cpfun
    def H(self, T): return float(np.interp(T, self.T, self.h))
    def S(self, T): return float(np.interp(T, self.T, self.s))
    def T_of_h(self, h): return float(np.interp(h, self.h, self.T))
    def cp(self, T): return self.cpf(T)

OIL = Solidlike(lambda T: _pl(T66_CP, T))
def rho_oil(T): return _pl(T66_RHO, T)
def pv_oil(T):
    """ln p vs 1/T interpolation between SRC-03 rows (PR-T05)."""
    xs = [1 / a for a, _ in T66_PV][::-1]; ys = [math.log(b) for _, b in T66_PV][::-1]
    return math.exp(float(np.interp(1 / T, xs, ys)))

def cp_quartzite(T):
    Tc = T - 273.15
    return (0.55 * Tc + 830.0) if Tc >= 125 else (830.0 + 0.6875 * (Tc - 25.0))   # SRC-28 / A-041
def cp_concrete(T): return 1026.0 + 0.775 * (T - 273.15 - 200.0)                    # SRC-13 linear (U-10r)
CP_STEEL = 500.0                                                                     # A-070

QTZ = Solidlike(cp_quartzite)
CONC = Solidlike(cp_concrete)
STEEL = Solidlike(lambda T: CP_STEEL)

class Composite:
    """Mass-weighted composite (storage material): h_m = sum w_i h_i(T), s_m likewise."""
    def __init__(self, parts):          # parts: list of (mass_kg, Solidlike)
        self.M = sum(m for m, _ in parts)
        self.w = [(m / self.M, mat) for m, mat in parts]
        self.T = OIL.T
        self.h = sum(w * mat.h for w, mat in self.w); self.s = sum(w * mat.s for w, mat in self.w)
    def H(self, T): return float(np.interp(T, self.T, self.h))
    def S(self, T): return float(np.interp(T, self.T, self.s))
    def T_of_h(self, h): return float(np.interp(h, self.h, self.T))
    def cp(self, T): return (self.H(T + 0.05) - self.H(T - 0.05)) / 0.1

# ---------------------------------------------------------------- nitrogen
class N2Gas:
    def H(self, T, p): return CP.PropsSI("H", "T", T, "P", p, "Nitrogen")
    def S(self, T, p): return CP.PropsSI("S", "T", T, "P", p, "Nitrogen")
    def rho(self, T, p): return CP.PropsSI("D", "T", T, "P", p, "Nitrogen")
N2 = N2Gas()
H_N2_0 = N2.H(T0, P0); S_N2_0 = N2.S(T0, P0)
