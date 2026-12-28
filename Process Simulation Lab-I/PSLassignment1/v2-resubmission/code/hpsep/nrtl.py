"""NRTL activity-coefficient model (Renon & Prausnitz 1968), tau_ij = b_ij / T.

ln g_i = sum_j x_j tau_ji G_ji / S_i + sum_j x_j G_ij / S_j (tau_ij - C_j / S_j)
with S_i = sum_k x_k G_ki and C_i = sum_j x_j tau_ji G_ji.
Excess enthalpy from the analytic temperature derivative of gE/RT.
"""
import numpy as np


def _tau_G(T, b, alpha, b_scale=1.0):
    tau = b_scale * b / T
    G = np.exp(-alpha * tau)
    return tau, G


def ln_gamma(x, T, b, alpha, b_scale=1.0):
    x = np.asarray(x, float)
    tau, G = _tau_G(T, b, alpha, b_scale)
    S = x @ G                      # S_i = sum_k x_k G_ki
    C = x @ (tau * G)              # C_i = sum_j x_j tau_ji G_ji
    term2 = (G * (tau - (C / S)[None, :])) @ (x / S)   # sum_j x_j G_ij / S_j (tau_ij - C_j/S_j)
    return C / S + term2


def gamma(x, T, b, alpha, b_scale=1.0):
    return np.exp(ln_gamma(x, T, b, alpha, b_scale))


def gE_RT(x, T, b, alpha, b_scale=1.0):
    x = np.asarray(x, float)
    tau, G = _tau_G(T, b, alpha, b_scale)
    S = x @ G
    C = x @ (tau * G)
    return float(np.dot(x, C / S))


def hE(x, T, b, alpha, R, b_scale=1.0):
    """Excess molar enthalpy, J/mol: hE = -R T^2 d(gE/RT)/dT (analytic)."""
    x = np.asarray(x, float)
    tau, G = _tau_G(T, b, alpha, b_scale)
    dtau = -tau / T
    dG = -alpha * dtau * G
    S = x @ G
    C = x @ (tau * G)
    dS = x @ dG
    dC = x @ (dtau * G + tau * dG)
    dg = float(np.dot(x, (dC * S - C * dS) / S ** 2))
    return -R * T ** 2 * dg
