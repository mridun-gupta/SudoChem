"""Phase equilibrium: hybrid gamma-phi (NRTL liquid + SRK vapour) and the alternative formulations.

Models (the statement asks to benchmark alternative property formulations):
  RAOULT     M1  K = Psat/P                                    (ideal liquid, ideal gas)
  MRAOULT    M2  K = gamma Psat/P                              (NRTL, ideal gas)
  GPHI_V     M3  K = gamma Psat / (phi_V P)                    (NRTL, SRK vapour)
  GPHI_FULL  M4  K = gamma Psat phi_sat Poy / (phi_V P)        (NRTL, SRK vapour, saturated-fugacity and Poynting) DEFAULT
  SRK_EOS    M5  K = phi_L / phi_V                              (SRK both phases, kij = 0: phi-phi)
Every solver returns converged / iterations / residual history; nothing unconverged is reported as a result.
"""
import numpy as np
from scipy.optimize import brentq

from . import nrtl, srk

MODELS = {
    "RAOULT": "M1 Raoult (ideal liquid + ideal gas)",
    "MRAOULT": "M2 NRTL + ideal gas (modified Raoult)",
    "GPHI_V": "M3 NRTL + SRK vapour fugacity",
    "GPHI_FULL": "M4 NRTL-SRK full gamma-phi (phi_sat + Poynting)",
    "SRK_EOS": "M5 SRK equation of state, both phases (phi-phi, kij = 0)",
}
TOL_K = 1e-10        # max |delta ln K| between successive substitutions
TOL_RR = 1e-13       # Rachford-Rice residual
MAX_SS = 2000


class EquilibriumError(RuntimeError):
    pass


class Thermo:
    """Property package: components + model choice + model options."""

    def __init__(self, comp, model="GPHI_FULL", b_scale=1.0, alpha_scale=1.0, kij=None):
        if model not in MODELS:
            raise ValueError("unknown model %s" % model)
        self.c = comp
        self.model = model
        self.b_scale = b_scale
        self.alpha = comp.nrtl_alpha * alpha_scale
        self.kij = comp.kij if kij is None else np.asarray(kij, float)

    # ---------- building blocks ----------
    def gamma(self, x, T):
        if self.model == "RAOULT":
            return np.ones(self.c.n)
        return nrtl.gamma(x, T, self.c.nrtl_b, self.alpha, self.b_scale)

    def phi_v(self, y, T, P):
        if self.model in ("RAOULT", "MRAOULT"):
            return np.ones(self.c.n)
        return np.exp(srk.mixture(self.c, T, P, y, "V", self.kij)["lnphi"])

    def sat_corr(self, T, P, psat):
        """phi_sat * Poynting (M4 only), and the two factors separately."""
        n = self.c.n
        if self.model != "GPHI_FULL":
            return np.ones(n), np.ones(n), np.ones(n)
        lnphis, _ = srk.pure_lnphi_sat(self.c, T, psat)
        vl = self.c.v_liq(T)
        poy = np.exp(vl * (P - psat) / (self.c.R * T))
        phis = np.exp(lnphis)
        return phis * poy, phis, poy

    def K(self, x, y, T, P):
        """Equilibrium ratios K_i = y_i/x_i for the chosen model."""
        if self.model == "SRK_EOS":
            lnL = srk.mixture(self.c, T, P, x, "L", self.kij)["lnphi"]
            lnV = srk.mixture(self.c, T, P, y, "V", self.kij)["lnphi"]
            return np.exp(lnL - lnV)
        psat = self.c.psat(T)
        corr, _, _ = self.sat_corr(T, P, psat)
        return self.gamma(x, T) * psat * corr / (self.phi_v(y, T, P) * P)

    def K_detail(self, x, y, T, P):
        """All factors of K at a state (used by the report, GUI and hand-calculation comparison)."""
        psat = self.c.psat(T)
        g = self.gamma(x, T)
        corr, phis, poy = self.sat_corr(T, P, psat)
        v = srk.mixture(self.c, T, P, y, "V", self.kij)
        phiv = self.phi_v(y, T, P)
        return {"psat": psat, "gamma": g, "phi_sat": phis, "poynting": poy, "phi_v": phiv,
                "Z_v": v["Z"], "A_v": v["A"], "B_v": v["B"], "K": self.K(x, y, T, P)}

    # ---------- enthalpy (J/mol, ideal gas at 298.15 K reference) ----------
    def h_vap(self, y, T, P):
        c = self.c
        h = float(np.dot(y, c.h_ig(T)))
        if self.model not in ("RAOULT", "MRAOULT"):
            h += srk.mixture(c, T, P, y, "V", self.kij)["HR"]
        return h

    def h_liq(self, x, T, P):
        c = self.c
        if self.model == "SRK_EOS":
            return float(np.dot(x, c.h_ig(T))) + srk.mixture(c, T, P, x, "L", self.kij)["HR"]
        psat = c.psat(T)
        if self.model in ("RAOULT", "MRAOULT"):
            hr_sat = np.zeros(c.n)
        else:
            _, hr_sat = srk.pure_lnphi_sat(c, T, psat)
        hi = c.h_ig(T) + hr_sat - c.hvap(T) + c.v_liq(T) * (P - psat)
        h = float(np.dot(x, hi))
        if self.model != "RAOULT":
            h += nrtl.hE(x, T, c.nrtl_b, self.alpha, c.R, self.b_scale)
        return h

    # ---------- Rachford-Rice ----------
    @staticmethod
    def rachford_rice(z, K):
        """Newton with bisection safeguard on the bracket (1/(1-Kmax), 1/(1-Kmin)) cut to [0, 1].
        Returns beta, iterations, residual, state ('two-phase', 'liquid', 'vapour')."""
        z = np.asarray(z, float); K = np.asarray(K, float)
        f = lambda b: float(np.sum(z * (K - 1.0) / (1.0 + b * (K - 1.0))))
        df = lambda b: float(-np.sum(z * (K - 1.0) ** 2 / (1.0 + b * (K - 1.0)) ** 2))
        f0, f1 = f(0.0), f(1.0)
        if f0 <= 0.0:
            return 0.0, 0, f0, "liquid"
        if f1 >= 0.0:
            return 1.0, 0, f1, "vapour"
        lo, hi = 0.0, 1.0
        b = 0.5
        for it in range(1, 200):
            fb = f(b)
            if abs(fb) < TOL_RR:
                return b, it, fb, "two-phase"
            if fb > 0:
                lo = b
            else:
                hi = b
            bn = b - fb / df(b)
            if not (lo < bn < hi):
                bn = 0.5 * (lo + hi)           # bisection safeguard
            if hi - lo < 1e-15:
                return bn, it, f(bn), "two-phase"
            b = bn
        raise EquilibriumError("Rachford-Rice did not converge")

    # ---------- TP flash ----------
    def flash_TP(self, z, T, P):
        """TP flash. Step 1: bubble and dew pressure at T decide the phase state (a pressure-explicit
        stability test that never asks the cubic for a vapour root where none exists).
        Step 2 (two-phase only): successive substitution on ln K, started by interpolating ln K between the
        bubble and dew points, with dominant-eigenvalue acceleration, Rachford-Rice solved each pass."""
        z = np.asarray(z, float)
        c = self.c
        Pb, yb, nb = self.bubble_P(z, T)
        Pd, xd, nd = self.dew_P(z, T)
        if P >= Pb:
            Kb = yb / np.where(z > 0, z, 1.0)
            return {"T": T, "P": P, "beta": 0.0, "x": z.copy(), "y": yb, "K": Kb, "state": "liquid", "converged": True,
                    "iterations": nb + nd, "rr_iterations": 0, "residual": 0.0, "history": [], "accelerations": 0,
                    "rr_residual": 0.0, "fugacity_residual": 0.0, "model": self.model, "P_bubble": Pb, "P_dew": Pd}
        if P <= Pd:
            Kd = np.where(xd > 0, z / np.where(xd > 0, xd, 1.0), 1.0)
            return {"T": T, "P": P, "beta": 1.0, "x": xd, "y": z.copy(), "K": Kd, "state": "vapour", "converged": True,
                    "iterations": nb + nd, "rr_iterations": 0, "residual": 0.0, "history": [], "accelerations": 0,
                    "rr_residual": 0.0, "fugacity_residual": 0.0, "model": self.model, "P_bubble": Pb, "P_dew": Pd}
        zz = np.where(z > 0, z, 1e-300)
        lnKb = np.log(np.maximum(yb, 1e-300) / zz)
        lnKd = np.log(zz / np.maximum(xd, 1e-300))
        w = (np.log(P) - np.log(Pb)) / (np.log(Pd) - np.log(Pb))
        K = np.exp(lnKb + w * (lnKd - lnKb))
        hist = []
        rr_its = 0
        state = None
        d_prev = None
        n_accel = 0
        for it in range(1, MAX_SS + 1):
            beta, nrr, res, state = self.rachford_rice(z, K)
            rr_its += nrr
            if state == "two-phase":
                x = z / (1.0 + beta * (K - 1.0)); x /= x.sum()
                y = K * x; y /= y.sum()
            elif state == "liquid":
                x = z.copy(); y = K * z; y /= y.sum()
            else:
                y = z.copy(); x = z / K; x /= x.sum()
            Kn = self.K(x, y, T, P)
            d = np.log(Kn) - np.log(K)
            err = float(np.max(np.abs(d)))
            hist.append(err)
            lnK = np.log(Kn)
            # dominant-eigenvalue acceleration (Michelsen & Mollerup 2007, ch. 10) every 5th step
            if d_prev is not None and it % 5 == 0 and err > TOL_K:
                lam = float(np.dot(d, d) / np.dot(d_prev, d))
                if 0.0 < lam < 0.99:
                    lnK = lnK + d * lam / (1.0 - lam)
                    n_accel += 1
            d_prev = d
            K = np.exp(lnK)
            if err < TOL_K:
                break
        else:
            raise EquilibriumError("TP flash: successive substitution did not converge in %d iterations" % MAX_SS)
        beta, nrr, res, state = self.rachford_rice(z, K)
        if state == "two-phase":
            x = z / (1.0 + beta * (K - 1.0)); y = K * x
        elif state == "liquid":
            x = z.copy(); y = K * z / np.sum(K * z)
        else:
            y = z.copy(); x = (z / K) / np.sum(z / K)
        # fugacity equality at the solution: recompute K from the final x, y (f_i^L = f_i^V <=> K_i x_i / y_i = 1)
        fug = float(np.max(np.abs(np.log(self.K(x, y, T, P) * x / y)))) if state == "two-phase" else 0.0
        return {"T": T, "P": P, "beta": float(beta), "x": x, "y": y, "K": K, "state": state,
                "converged": True, "iterations": it, "rr_iterations": rr_its, "residual": hist[-1],
                "history": hist, "accelerations": n_accel, "rr_residual": float(res), "fugacity_residual": fug,
                "model": self.model, "P_bubble": Pb, "P_dew": Pd}

    # ---------- bubble / dew ----------
    def bubble_P(self, x, T, tol=1e-12):
        x = np.asarray(x, float)
        c = self.c
        if self.model == "SRK_EOS":
            P = float(np.dot(x, c.psat(T)))
            y = x * c.psat(T) / P
            for it in range(200):
                K = self.K(x, y, T, P)
                s = float(np.dot(K, x)); Pn = P * s
                y = K * x / s
                if abs(Pn / P - 1) < tol:
                    return Pn, y, it + 1
                P = Pn
            raise EquilibriumError("bubble P (SRK) did not converge")
        psat = c.psat(T)
        g = self.gamma(x, T)
        P = float(np.dot(x, g * psat)); y = x * g * psat / P
        for it in range(200):
            corr, _, _ = self.sat_corr(T, P, psat)
            phiv = self.phi_v(y, T, P)
            p_i = x * g * psat * corr / phiv
            Pn = float(p_i.sum()); y = p_i / Pn
            if abs(Pn / P - 1) < tol:
                return Pn, y, it + 1
            P = Pn
        raise EquilibriumError("bubble P did not converge")

    def dew_P(self, y, T, tol=1e-12):
        y = np.asarray(y, float)
        c = self.c
        psat = c.psat(T)
        x = y.copy()
        P = 1.0 / float(np.sum(y / psat))
        for it in range(300):
            K = self.K(x, y, T, P)
            s = float(np.sum(y / K))
            Pn = P / s
            x = (y / K) / s
            if abs(Pn / P - 1) < tol:
                return Pn, x, it + 1
            P = Pn
        raise EquilibriumError("dew P did not converge")

    def _bracket_T(self, P):
        ts = [self.c.tsat(P, i) for i in range(self.c.n)]
        T_lim = 0.95 * float(np.min(self.c.Tc)) - 0.01      # liquid-density / sub-critical gamma-phi limit
        return min(ts) - 40.0, min(max(ts) + 5.0, T_lim)

    def bubble_T(self, x, P):
        lo, hi = self._bracket_T(P)
        f = lambda T: np.log(self.bubble_P(x, T)[0] / P)
        T = brentq(f, lo, hi, xtol=1e-10, rtol=1e-14, maxiter=200)
        Pb, y, _ = self.bubble_P(x, T)
        return T, y

    def dew_T(self, y, P):
        lo, hi = self._bracket_T(P)
        f = lambda T: np.log(self.dew_P(y, T)[0] / P)
        T = brentq(f, lo, hi, xtol=1e-10, rtol=1e-14, maxiter=200)
        Pd, x, _ = self.dew_P(y, T)
        return T, x
