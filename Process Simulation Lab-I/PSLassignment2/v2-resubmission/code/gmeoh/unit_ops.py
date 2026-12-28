"""Unit operations of ENERGY-008 (SI units, no GUI imports).

tp_flash      isothermal flash: Rachford-Rice (Newton with bisection safeguard) + successive substitution on K
ph_flash      isenthalpic flash: Brent's method on T around tp_flash
gas_T_from_h  gas-only temperature from enthalpy (single-phase checks done by the caller)
compressor    single stage, isentropic efficiency, SRK gas
reactor_eq    two-reaction chemical equilibrium (CO2 hydrogenation + reverse water-gas shift) with SRK fugacities
bubble_T/dew_T  water-methanol bubble and dew points (gamma-phi, as the flash)
Every solver returns converged, iterations and residual.
"""
import numpy as np
from scipy.optimize import brentq

from .property_models import H2, CO2, CO, H2O, MEOH, N2, COND, GASES, PropertyRangeError

# stoichiometry: R1 CO2 + 3 H2 = CH3OH + H2O ; R2 CO2 + H2 = CO + H2O
NU = np.array([[-3.0, -1.0, 0.0, 1.0, 1.0, 0.0],
               [-1.0, -1.0, 1.0, 1.0, 0.0, 0.0]])


class SolverError(RuntimeError):
    pass


# ---------------------------------------------------------------------------------------------- Rachford-Rice
def rachford_rice(z, K, tol=1e-14, maxit=100):
    z = np.asarray(z, float); K = np.asarray(K, float)
    m = z > 0
    zk, Kk = z[m], K[m]
    if np.sum(zk * Kk) <= 1.0:
        return 0.0, 0, 0.0          # sub-cooled liquid
    if np.sum(zk / Kk) <= 1.0:
        return 1.0, 0, 0.0          # super-heated vapour
    lo = 1.0 / (1.0 - Kk.max()); hi = 1.0 / (1.0 - Kk.min())
    lo, hi = max(lo, 0.0), min(hi, 1.0)
    f = lambda b: np.sum(zk * (Kk - 1.0) / (1.0 + b * (Kk - 1.0)))
    b = 0.5 * (lo + hi)
    for it in range(1, maxit + 1):
        d = 1.0 + b * (Kk - 1.0)
        fv = np.sum(zk * (Kk - 1.0) / d)
        if fv > 0: lo = b
        else: hi = b
        df = -np.sum(zk * (Kk - 1.0) ** 2 / d ** 2)
        bn = b - fv / df
        if not (lo < bn < hi):
            bn = 0.5 * (lo + hi)
        if abs(bn - b) < tol:
            return bn, it, abs(f(bn))
        b = bn
    return b, maxit, abs(f(b))


def _phase_comp(z, K, beta):
    d = 1.0 + beta * (K - 1.0)
    x = z / d; y = K * x
    return x / x.sum(), y / y.sum()


def tp_flash(pr, T, P, z, K0=None, tol=1e-10, maxit=300):
    """Isothermal flash. Returns beta (vapour mole fraction), x, y, K, converged, iterations, residual.
    Above the validity of the liquid model (T > 480 K, near the methanol critical point 512.6 K) the stream is
    taken as vapour if the water partial pressure is below its vapour pressure (checked), with a note."""
    z = np.asarray(z, float); z = z / z.sum()
    try:
        return _tp_flash(pr, T, P, z, K0, tol, maxit)
    except PropertyRangeError:
        if T < 480.0:
            raise
        lnphi = pr.srk(T, P, z, "V")["lnphi"]
        fw = z[H2O] * np.exp(lnphi[H2O]) * P
        pw = _water_psat(pr, T)
        if fw >= pw:
            raise SolverError("water would condense at %.1f K but the liquid model is out of range" % T)
        return {"beta": 1.0, "x": z.copy(), "y": z.copy(), "K": np.full(pr.n, np.inf), "T": T, "P": P, "z": z,
                "converged": True, "iterations": 0, "residual": 0.0, "history": [0.0],
                "note": "vapour (above liquid-model range; water fugacity %.2f bar < Psat)" % (fw / 1e5)}


def _water_psat(pr, T):
    C1, C2, C3, C4, C5 = [a[0] for a in pr.ps]
    return float(np.exp(C1 + C2 / T + C3 * np.log(T) + C4 * T ** C5))


def _tp_flash(pr, T, P, z, K0, tol, maxit):
    if K0 is None:
        K = np.empty(pr.n)
        H = pr.henry(T)
        try:
            ps = pr.psat(T)
        except PropertyRangeError:
            ps = np.array([P * 2, P * 2])
        for j in GASES:
            K[j] = H[j] / P
        K[H2O] = ps[0] / P; K[MEOH] = ps[1] / P
    else:
        K = np.array(K0, float)
    beta, x, y = 0.5, z.copy(), z.copy()
    hist = []
    for it in range(1, maxit + 1):
        beta, _, _ = rachford_rice(z, K)
        x, y = _phase_comp(z, K, beta)
        Kn = pr.K_values(T, P, x, y)
        err = float(np.max(np.abs(np.log(Kn[z > 0]) - np.log(K[z > 0]))))
        hist.append(err)
        K = Kn
        if err < tol:
            beta, _, rr = rachford_rice(z, K)
            x, y = _phase_comp(z, K, beta)
            return {"beta": beta, "x": x, "y": y, "K": K, "T": T, "P": P, "z": z,
                    "converged": True, "iterations": it, "residual": err, "history": hist}
    return {"beta": beta, "x": x, "y": y, "K": K, "T": T, "P": P, "z": z,
            "converged": False, "iterations": maxit, "residual": hist[-1], "history": hist}


def stream_h(pr, fl):
    return pr.state(fl["T"], fl["P"], fl["z"], fl["beta"], fl["x"], fl["y"])


def ph_flash(pr, h_target, P, z, T_lo=300.0, T_hi=700.0, tol=1e-7):
    """Flash at given molar enthalpy (J/mol) and pressure. Brent on T; inner tp_flash."""
    cache = {}

    def f(T):
        fl = tp_flash(pr, T, P, z)
        if not fl["converged"]:
            raise SolverError("tp_flash failed at %.2f K" % T)
        cache[T] = fl
        return stream_h(pr, fl)["h"] - h_target
    a, b = T_lo, T_hi
    fa, fb = f(a), f(b)
    if fa * fb > 0:
        raise SolverError("ph_flash: enthalpy %.1f J/mol not bracketed in %.0f-%.0f K" % (h_target, a, b))
    T, r = brentq(f, a, b, xtol=tol, full_output=True)
    fl = tp_flash(pr, T, P, z)
    fl["ph_iterations"] = r.iterations; fl["ph_converged"] = r.converged
    return fl


def gas_T_from_h(pr, h_target, P, y, T_lo=300.0, T_hi=900.0):
    T = brentq(lambda T: pr.gas(T, P, y)["h"] - h_target, T_lo, T_hi, xtol=1e-9)
    return T


def gas_T_from_s(pr, s_target, P, y, T_lo=300.0, T_hi=900.0):
    return brentq(lambda T: pr.gas(T, P, y)["s"] - s_target, T_lo, T_hi, xtol=1e-9)


# ---------------------------------------------------------------------------------------------- compressor
def compressor(pr, T1, P1, P2, y, eta_s):
    """Single adiabatic stage. Returns T2, specific work w (J/mol), isentropic T2s and inlet/outlet states."""
    g1 = pr.gas(T1, P1, y)
    T2s = gas_T_from_s(pr, g1["s"], P2, y, T1, T1 + 600.0)
    h2s = pr.gas(T2s, P2, y)["h"]
    w = (h2s - g1["h"]) / eta_s
    T2 = gas_T_from_h(pr, g1["h"] + w, P2, y, T1, T1 + 700.0)
    g2 = pr.gas(T2, P2, y)
    return {"T1": T1, "P1": P1, "T2": T2, "P2": P2, "T2s": T2s, "w": w, "h1": g1["h"], "h2": g2["h"],
            "s1": g1["s"], "s2": g2["s"], "Z1": g1["Z"], "Z2": g2["Z"], "v1": g1["v"]}


# ---------------------------------------------------------------------------------------------- reactor equilibrium
def lnK_eq(pr, T):
    """ln K of R1 and R2 from NASA standard Gibbs energies at 1 bar."""
    g0 = pr.g0_ig(T)
    return -(NU @ g0) / (pr.R * T)


def reactor_eq(pr, n_in, T, P, tol=1e-11, maxit=100):
    """Equilibrium outlet flows (same units as n_in) at T, P for R1 and R2 with SRK fugacity coefficients."""
    n_in = np.asarray(n_in, float)
    lnK = lnK_eq(pr, T)
    ntot0 = n_in.sum()

    def resid(xi):
        n = n_in + NU.T @ xi
        if np.any(n < -1e-300):
            return None, None
        n = np.maximum(n, 1e-300)
        y = n / n.sum()
        lnphi = pr.srk(T, P, y, "V")["lnphi"]
        lna = lnphi + np.log(y) + np.log(P / pr.P0)
        return NU @ lna - lnK, n
    # start: 20 % of the CO2-limited extent for R1, small for R2
    xi = np.array([0.2 * min(n_in[CO2], n_in[H2] / 3.0), 0.01 * min(n_in[CO2], n_in[H2])])
    hist = []
    r, n = resid(xi)
    for it in range(1, maxit + 1):
        J = np.empty((2, 2))
        for k in range(2):
            h = 1e-7 * max(abs(xi[k]), 1e-6 * ntot0)
            xp = xi.copy(); xp[k] += h
            rp, _ = resid(xp)
            if rp is None:
                xp[k] -= 2 * h; rp, _ = resid(xp); J[:, k] = (r - rp) / h
            else:
                J[:, k] = (rp - r) / h
        dx = -np.linalg.solve(J, r)
        lam = 1.0
        while True:
            xn = xi + lam * dx
            rn, nn = resid(xn)
            if rn is not None and np.all(np.isfinite(rn)) and (np.linalg.norm(rn) < np.linalg.norm(r) or lam < 1e-4):
                break
            lam *= 0.5
            if lam < 1e-10:
                raise SolverError("reactor_eq: line search failed")
        xi, r, n = xn, rn, nn
        err = float(np.max(np.abs(r)))
        hist.append(err)
        if err < tol:
            y = n / n.sum()
            return {"n": n, "xi": xi, "y": y, "T": T, "P": P, "lnK": lnK, "converged": True,
                    "iterations": it, "residual": err, "history": hist}
    return {"n": n, "xi": xi, "y": n / n.sum(), "T": T, "P": P, "lnK": lnK, "converged": False,
            "iterations": maxit, "residual": hist[-1], "history": hist}


def graaf_lnK(T):
    """Graaf et al. (1986) equilibrium constants, converted to ln K (bar basis). log10 K1 = 3066/T - 10.592 (R1, CO2 route)
    is obtained as K_CO * K_RWGS... here the CO2 hydrogenation K1 = K_CO,methanol * K_RWGS with
    log10 K_CO = 5139/T - 12.621 and log10 K_RWGS = -2073/T + 2.029 (ASSUMED, from memory)."""
    lk_co = 5139.0 / T - 12.621
    lk_rw = -2073.0 / T + 2.029
    return np.array([(lk_co + lk_rw) * np.log(10.0), lk_rw * np.log(10.0)])


# ---------------------------------------------------------------------------------------------- water-methanol VLE
def _zb(pr, xm):
    z = np.zeros(pr.n); z[MEOH] = xm; z[H2O] = 1.0 - xm
    return z


def _bracket(P):
    """Temperature bracket for water-methanol at P: from below pure-methanol boiling to above pure-water boiling."""
    import math
    lo = 3800.0 / (math.log(1.0e10) - math.log(P)) - 25.0      # rough Clausius-Clapeyron
    return max(lo, 290.0), min(4900.0 / (math.log(1.6e10) - math.log(P)) + 25.0, 470.0)


def bubble_T(pr, xm, P, T0=350.0, tol=1e-11):
    """Bubble point of water-methanol (methanol mole fraction xm) at P. Brent on T, inner substitution on y.
    Returns T, y_methanol, iterations."""
    x = _zb(pr, xm)
    st = {"y": x.copy(), "it": 0}

    def f(T):
        y = st["y"]
        for _ in range(50):
            K = pr.K_values(T, P, x, y)
            yn = x * K; S = yn.sum(); yn = yn / S
            if np.max(np.abs(yn - y)) < 1e-14:
                break
            y = yn
        st["y"] = yn; st["it"] += 1
        return np.log(S)
    lo, hi = _bracket(P)
    T = brentq(f, lo, hi, xtol=1e-10)
    f(T)
    return T, float(st["y"][MEOH]), st["it"]


def dew_T(pr, ym, P, T0=350.0, tol=1e-11):
    """Dew point of water-methanol vapour (methanol mole fraction ym). Returns T, x_methanol, iterations."""
    y = _zb(pr, ym)
    st = {"x": y.copy(), "it": 0}

    def f(T):
        x = st["x"]
        for _ in range(50):
            K = pr.K_values(T, P, x, y)
            xn = y / K; S = xn.sum(); xn = xn / S
            if np.max(np.abs(xn - x)) < 1e-14:
                break
            x = xn
        st["x"] = xn; st["it"] += 1
        return -np.log(S)
    lo, hi = _bracket(P)
    T = brentq(f, lo, hi, xtol=1e-10)
    f(T)
    return T, float(st["x"][MEOH]), st["it"]
