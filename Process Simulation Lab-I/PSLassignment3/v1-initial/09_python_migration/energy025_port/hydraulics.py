"""ENERGY-025 — Python port of the MATLAB package +hydraulics (P25 migration demonstration).

Ported functions (one-to-one with 05_matlab/src/+hydraulics/*.m):
    friction(Re, rr)          <- friction.m   laminar 64/Re | Churchill (2300-4000, flagged) | Colebrook (Newton)
    kfit(fittings, Re, D, HN) <- kfit.m       Darby 3-K + fixed K
    pipe_dims(HN, nps)        <- pipe_dims.m  Sch 40 ID/OD [m]
    eval_rule(rule, z, const) <- eval_rule.m
    seg_dp(H, s, mdot, T)     <- seg_dp.m     Darcy-Weisbach friction, minor, static
    circuit_base_p201(H, fc)  <- circuit.m    case 'Base|P-201' only
    pump_power(dp, Qv, eta)   <- pump_power.m

Scope: water service only (Base configuration). The T66 oil branch of fluid.m, the Ergun bed (Alt-1)
and the tube register (Alt-2) are NOT ported here; see Migration_Note.md §6.

Units: SI throughout (Pa, m, kg/s, K, Pa·s), exactly as the MATLAB engine. Pressures returned in Pa.
These are LINE pressure losses, not vessel pressure (SR-4).

Dependencies: NumPy only (plus the standard library). No CoolProp at run time: water properties come
from the same pre-generated table 05_matlab/data/tables/water_liquid.csv the MATLAB engine reads.
"""
from __future__ import annotations

import csv
import json
import math
import re
from pathlib import Path

import numpy as np

G = 9.80665  # m/s², as seg_dp.m / circuit.m


# ----------------------------------------------------------------------------- properties
class WaterTable:
    """Compressed-liquid water table, bilinear in (T, dP = p - psat(T)) — mirrors property_models.m water_state."""

    def __init__(self, path: Path):
        rows = []
        with open(path, newline="") as fh:
            lines = [ln for ln in fh if not ln.startswith("#")]
        rd = csv.reader(lines)
        header = next(rd)
        next(rd)  # units row
        for r in rd:
            if r:
                rows.append([float(x) for x in r])
        D = np.array(rows)
        if header[:3] != ["T_K", "dP_Pa", "P_Pa"]:
            raise ValueError("water_liquid.csv: unexpected header %s" % header)
        Tg = np.unique(D[:, 0]); dPg = np.unique(D[:, 1])
        nT, nP = len(Tg), len(dPg)
        if nT * nP != D.shape[0]:
            raise ValueError("water_liquid.csv is not a full rectangular grid")
        # MATLAB reshape(col, nT, nP) is column-major: file is sorted with T varying fastest
        shp = lambda c: D[:, c].reshape((nP, nT)).T
        self.T, self.dP = Tg, dPg
        self.rho, self.mu = shp(3), shp(7)
        self.psat = D[:nT, 2] - D[:nT, 1]
        self.x0 = Tg[0]; self.dx = (Tg[-1] - Tg[0]) / (nT - 1)
        if np.max(np.abs(np.diff(Tg) - self.dx)) > 1e-9 * max(1.0, self.dx):
            raise ValueError("water_liquid T grid is not uniform")

    def _lin1(self, col, T):
        u = (T - self.x0) / self.dx; i = math.floor(u)
        if i < 0 or u > len(self.T) - 1 or T != T:
            raise ValueError("water: T = %.6g K outside the table" % T)
        if i >= len(self.T) - 1:
            i = len(self.T) - 2
        f = u - i
        return col[i] * (1 - f) + col[i + 1] * f

    def rho_mu(self, T, p):
        ps = self._lin1(self.psat, T); d = p - ps
        if d < self.dP[0] - 1e-6 or d > self.dP[-1]:
            raise ValueError("water: p - psat = %.4g Pa outside the table" % d)
        j = int(np.nonzero(self.dP <= d)[0][-1]) if np.any(self.dP <= d) else 0
        j = min(j, len(self.dP) - 2)
        g = (d - self.dP[j]) / (self.dP[j + 1] - self.dP[j])
        u = (T - self.x0) / self.dx; i = min(math.floor(u), len(self.T) - 2); f = u - i
        a = lambda M: (M[i, j] * (1 - f) + M[i + 1, j] * f) * (1 - g) + (M[i, j + 1] * (1 - f) + M[i + 1, j + 1] * f) * g
        return a(self.rho), a(self.mu)


def fluid(H, name, T):
    """fluid.m — water branch only. T [K] -> (rho [kg/m³], mu [Pa·s])."""
    if name != "water":
        raise NotImplementedError("Only the water branch of fluid.m is ported (T66 oil: see Migration_Note §6).")
    rho, mu = H["water"].rho_mu(T, H["hy"]["p_ref_water"])
    return rho, mu


# ----------------------------------------------------------------------------- friction
def _colebrook(Re, rr):
    x = 1 / math.sqrt(0.25 / math.log10(rr / 3.7 + 5.74 / Re ** 0.9) ** 2)
    for _ in range(50):
        F = x + 2 * math.log10(rr / 3.7 + 2.51 * x / Re)
        dF = 1 + 2 / math.log(10) * (2.51 / Re) / (rr / 3.7 + 2.51 * x / Re)
        xn = x - F / dF
        if abs(xn - x) < 1e-12:
            x = xn
            break
        x = xn
    return 1 / x ** 2


def _haaland(Re, rr):
    return (-1.8 * math.log10((rr / 3.7) ** 1.11 + 6.9 / Re)) ** -2


def _churchill(Re, rr):
    A = (2.457 * math.log(1 / ((7 / Re) ** 0.9 + 0.27 * rr))) ** 16
    B = (37530 / Re) ** 16
    return 8 * ((8 / Re) ** 12 + (A + B) ** -1.5) ** (1 / 12)


def friction(Re, rr):
    """friction.m -> (f, f_check, regime, code)."""
    if Re < 2300:
        f = 64 / Re
        return f, f, "laminar 64/Re", 0
    if Re < 4000:
        return _churchill(Re, rr), _haaland(4000, rr), "TRANSITIONAL - Churchill (flag)", 1
    return _colebrook(Re, rr), _haaland(Re, rr), "turbulent Colebrook (Haaland check)", 2


# ----------------------------------------------------------------------------- network helpers
def pipe_dims(HN, nps):
    for r in HN["pipe"]["rows"]:
        if r[0] == nps:
            return (r[1] - 2 * r[2]) / 1e3, r[1] / 1e3
    raise ValueError("NPS %s not in the pipe table" % nps)


def kfit(fittings, Re, D, HN):
    Din = D / 0.0254; K = 0.0
    k3 = {r[0]: r for r in HN["K3"]["rows"]}; kf = {r[0]: r[1] for r in HN["KFIX"]["rows"]}
    for ft in fittings:
        t, n = ft["type"], ft["n"]
        if t in k3:
            r = k3[t]; K += n * (r[1] / Re + r[2] * (1 + r[3] / Din ** 0.3))
        elif t in kf:
            K += n * kf[t]
        else:
            raise ValueError("Unknown fitting type %s" % t)
    return K


def eval_rule(rule, z, const):
    if rule == "const":
        return const
    toks = re.findall(r"[+-]?[A-Za-z_][A-Za-z0-9_]*", rule.replace(" ", ""))
    if not toks:
        raise ValueError("Cannot parse elevation rule %s" % rule)
    v = 0.0
    for t in toks:
        sg = -1 if t[0] == "-" else 1
        nm = t.lstrip("+-")
        if nm not in z:
            raise ValueError("Elevation %s in rule %s is not defined" % (nm, rule))
        v += sg * z[nm]
    return v


def seg_dp(H, s, mdot, T=None):
    T = s["T"] if T is None else T
    rho, mu = fluid(H, s["fluid"], T)
    D = s["ID"]; A = math.pi * D ** 2 / 4
    m = mdot * s["share"]; v = m / (rho * A); Re = max(rho * v * D / mu, 1e-9)
    f, fh, reg, code = friction(Re, H["hy"]["roughness"] / D)
    dpf = f * s["L"] / D * rho * v ** 2 / 2
    K = kfit(s["fittings"], Re, D, H["HN"])
    dpm = K * rho * v ** 2 / 2
    return dict(v=v, Re=Re, f=f, f_check=fh, regime=reg, regime_code=code, dpf=dpf, dpm=dpm, K=K,
                dps=rho * G * s["dz"], rho=rho, mu=mu, D=D, m=m)


def build_network_base(H):
    """build_network.m for conf 'Base' (line sizing by the first candidate within the velocity limit)."""
    hy = H["hy"]; segs = []
    for s in H["HN"]["network"]["Base"]:
        if H.get("flow_ch") is None and "P-201" not in s["circuit"] and s["tag"] != "R-401":
            continue  # charge circuit not needed for the P-201 test (flow_ch comes from energy_balance)
        q = dict(s); q["T"] = s["T_C"] + 273.15
        q["dz"] = eval_rule(s["dz_rule"], H["z"], s["dz"])
        if q["tag"] == "R-401":
            mmax = H["flow_dis"]
        elif "P-201" in q["circuit"]:
            mmax = H["flow_dis"] * hy["case_max"]
        else:
            mmax = H["flow_ch"] * hy["case_max"]
        vlim = hy["v_suction_max"] if q["service"] == "suction" else hy["v_discharge_max"]
        q["size_ok"] = False
        for nps in q["candidates"]:
            q["ID"], q["OD"] = pipe_dims(H["HN"], nps); q["nps"] = nps
            r = seg_dp(H, q, mmax)
            if r["v"] <= vlim:
                q["v_size"] = r["v"]; q["size_ok"] = True
                break
        if not q["size_ok"]:
            q["v_size"] = r["v"]
        segs.append(q)
    H["segs"] = segs
    return H


def _diffuser(H, rho, mdot, nps):
    ID, _ = pipe_dims(H["HN"], nps)
    v = mdot / (rho * math.pi * ID ** 2 / 4)
    return H["hy"]["K_diffuser"] * rho * v ** 2 / 2


def circuit_base_p201(H, flowcase="normal"):
    """circuit.m, case 'Base|P-201'. Returns Pa values: fric, equip, static, dp_pump, eq list, p_suction."""
    hy = H["hy"]; mn = H["flow_dis"]
    fc = {"min": hy["case_min"], "normal": 1.0, "max": hy["case_max"]}[flowcase] if isinstance(flowcase, str) else float(flowcase)
    m = mn * fc; r2 = (m / mn) ** 2
    rows = [(s, seg_dp(H, s, m)) for s in H["segs"] if "P-201" in s["circuit"]]
    fr = sum(r["dpf"] + r["dpm"] for _, r in rows); st = sum(r["dps"] for _, r in rows)
    B = H["vessel_base"]
    rh, _ = fluid(H, "water", B["T_hot"]); rc, _ = fluid(H, "water", B["T_cold"]); rv = 0.5 * (rh + rc)
    d1 = _diffuser(H, rh, m / H["N"], hy["diffuser_nps_base"]); d2 = _diffuser(H, rc, m / H["N"], hy["diffuser_nps_base"])
    hx = H["dp_hx_n"] * r2; stn = hy["dp_strainer"] * r2
    eq = [d1, d2, hx, stn]
    static_vessel = rv * G * (H["z"]["z_top_b"] - H["z"]["z_bot_b"])
    su = [(s, r) for s, r in rows if s["tag"] in ("L-201", "L-202")]
    p_suction = H["p_op"] - sum(r["dps"] for _, r in su) - sum(r["dpf"] + r["dpm"] for _, r in su) - d1 - hx - stn
    static = st + static_vessel
    return dict(m=m, rows=rows, fric=fr, eq=eq, equip=sum(eq), static_lines=st, static_vessel=static_vessel,
                static=static, dp_pump=fr + sum(eq) + static, p_suction=p_suction,
                vmax_s=max([r["v"] for s, r in rows if s["service"] == "suction"] or [0]),
                vmax_d=max([r["v"] for s, r in rows if s["service"] == "discharge"] or [0]))


def pump_power(dp, Qv, eta):
    P_hyd = np.asarray(dp) * np.asarray(Qv)
    return P_hyd, P_hyd / eta


# ----------------------------------------------------------------------------- loader
def _val(x):
    return x["value"] if isinstance(x, dict) and "value" in x else x


def load_base(matlab_root: Path, run_inputs: dict):
    """Assemble H for the Base configuration from the MATLAB config files.

    run_inputs carries the five upstream quantities this module receives from other engine modules
    (energy_balance / equipment_sizing) in MATLAB: flow_dis [kg/s], optional flow_ch [kg/s], dp_hx_n [Pa],
    p_op [Pa], N [-], z_top_b [m]. They are passed in, not recomputed, so the port tests this module alone.
    """
    cfg = matlab_root / "config"
    HN = json.loads((cfg / "hydraulic_network.json").read_text())
    EB = json.loads((cfg / "equipment_basis.json").read_text())
    h = {k: _val(v) for k, v in EB["hydraulics"].items()}
    h["p_ref_water"] = h["p_ref_water"] * 1e5          # bar a -> Pa
    h["dp_strainer"] = h["dp_strainer"] * 1e5          # bar -> Pa
    vb = {k: _val(v) for k, v in EB["vessel_base"].items()}
    H = dict(HN=HN, hy=h, water=WaterTable(matlab_root / "data" / "tables" / "water_liquid.csv"),
             vessel_base=dict(T_hot=vb["T_hot"] + 273.15, T_cold=vb["T_cold"] + 273.15))
    H.update(flow_dis=run_inputs["flow_dis"], flow_ch=run_inputs.get("flow_ch"), dp_hx_n=run_inputs["dp_hx_n"],
             p_op=run_inputs["p_op"], N=run_inputs["N"])
    H["z"] = dict(z_pump=h["z_pump"], z_hx=h["z_hx"], z_top_b=run_inputs["z_top_b"], z_bot_b=h["z_bot_base"])
    return build_network_base(H)
