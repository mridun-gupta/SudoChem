"""Soave-Redlich-Kwong equation of state (Soave 1972), van der Waals one-fluid mixing.

Z^3 - Z^2 + (A - B - B^2) Z - A B = 0
ln phi_i = (b_i/b)(Z-1) - ln(Z-B) - (A/B)(2 sum_j y_j a_ij / a - b_i/b) ln(1 + B/Z)
H^R = R T (Z-1) + (T da/dT - a)/b ln(1 + B/Z)
"""
import numpy as np


def pure_params(comp, T):
    R = comp.R
    m0, m1, m2 = comp.m_coef
    m = m0 + m1 * comp.omega + m2 * comp.omega ** 2
    ac = comp.Oa * R ** 2 * comp.Tc ** 2 / comp.Pc
    sq = 1.0 + m * (1.0 - np.sqrt(T / comp.Tc))
    a = ac * sq ** 2
    da = -ac * m * sq / np.sqrt(T * comp.Tc)        # da_i/dT
    b = comp.Ob * R * comp.Tc / comp.Pc
    return a, da, b


def cubic_roots(A, B):
    """Real roots of the SRK cubic, sorted ascending, each > B."""
    r = np.roots([1.0, -1.0, A - B - B * B, -A * B])
    real = np.sort(r[np.abs(r.imag) < 1e-10].real)
    real = real[real > B]
    # polish with Newton
    out = []
    for z in real:
        for _ in range(20):
            f = z ** 3 - z ** 2 + (A - B - B * B) * z - A * B
            df = 3 * z ** 2 - 2 * z + (A - B - B * B)
            dz = f / df
            z -= dz
            if abs(dz) < 1e-15:
                break
        out.append(z)
    return np.array(out)


def mixture(comp, T, P, y, phase="V", kij=None):
    """Return dict with Z, ln phi, H^R (J/mol) and the root used for phase 'V' (largest) or 'L' (smallest)."""
    y = np.asarray(y, float)
    kij = comp.kij if kij is None else kij
    R = comp.R
    a, da, b = pure_params(comp, T)
    sa = np.sqrt(a)
    aij = (1.0 - kij) * np.outer(sa, sa)
    # d a_ij / dT = (1-kij) (a_i' a_j + a_i a_j') / (2 sqrt(a_i a_j))
    daij = (1.0 - kij) * (np.outer(da, a) + np.outer(a, da)) / (2.0 * np.outer(sa, sa))
    am = y @ aij @ y
    dam = y @ daij @ y
    bm = float(np.dot(y, b))
    A = am * P / (R * T) ** 2
    B = bm * P / (R * T)
    roots = cubic_roots(A, B)
    if roots.size == 0:
        raise ValueError("SRK: no physical root")
    Z = roots[-1] if phase == "V" else roots[0]
    sumya = aij @ y
    lnphi = b / bm * (Z - 1.0) - np.log(Z - B) - A / B * (2.0 * sumya / am - b / bm) * np.log(1.0 + B / Z)
    HR = R * T * (Z - 1.0) + (T * dam - am) / bm * np.log(1.0 + B / Z)
    return {"Z": float(Z), "lnphi": lnphi, "HR": float(HR), "A": float(A), "B": float(B),
            "nroots": int(roots.size), "v": float(Z * R * T / P)}


def pure_lnphi_sat(comp, T, Psat):
    """ln phi of each pure component as saturated vapour at (T, Psat_i), and its H^R (J/mol)."""
    n = comp.n
    lnphi = np.zeros(n); HR = np.zeros(n)
    for i in range(n):
        y = np.zeros(n); y[i] = 1.0
        r = mixture(comp, T, Psat[i], y, "V")
        lnphi[i] = r["lnphi"][i]; HR[i] = r["HR"]
    return lnphi, HR
