"""Regression and physics tests for the cspstore engine (python -m pytest -q)."""
import math
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from cspstore.input_validation import load_case, to_si, set_value, InputError   # noqa: E402
from cspstore.model import run_case, scenario_case                              # noqa: E402
from cspstore.property_models import Salt, f_colebrook, f_churchill, C2K        # noqa: E402
from cspstore import equipment_sizing as es                                      # noqa: E402
from cspstore import hydraulics as hy                                            # noqa: E402
from cspstore import control_logic as cl                                         # noqa: E402
from cspstore import economics as ec                                             # noqa: E402


@pytest.fixture(scope="module")
def case():
    return load_case()


@pytest.fixture(scope="module")
def base(case):
    r = run_case(case, dynamics=False)
    assert r["status"] == "OK", r.get("reason")
    return r


def rel(a, b):
    return abs(a - b) / max(abs(b), 1e-30)


# ---------------------------------------------------------------- regression (base, alternatives, turndown, disturbance)
def test_base_regression(base):
    k = base["kpi"]
    assert rel(k["E_use_MWh"], 960.0) < 1e-9                    # 120 MW x 8 h
    assert rel(k["E_sgs_MWh"], 2100.0) < 1e-6                   # 120 MW x 17.5 h delivered, nothing unmet
    assert k["E_unmet_MWh"] < 1e-6
    assert 9500 < k["M_salt_t"] < 11000
    assert 0.5 < k["loss_pct_day"] < 1.2                        # published two-tank plants: about 1 %/d
    assert 150 < k["H101_m"] < 230                              # tower 140 m + receiver + friction
    assert 1.3 < k["lcos"] < 1.8
    assert not base["warnings"]


def test_alt_b_hitec_regression(case):
    r = run_case(scenario_case(case, "Alt B"), dynamics=False)
    assert r["status"] == "OK"
    assert r["kpi"]["M_salt_t"] > 1.2 * 10252                  # smaller delta T -> more salt
    assert r["kpi"]["lcos"] > 1.8


def test_turndown_and_disturbance(case):
    t = run_case(scenario_case(case, "Turndown 30 %"), dynamics=False)
    assert t["status"] == "OK" and rel(t["kpi"]["E_sgs_MWh"], 0.3 * 2100.0) < 1e-6
    assert t["kpi"]["E_curt_MWh"] > 1000.0                     # storage fills, field defocused
    w = run_case(scenario_case(case, "Winter cloudy day"), dynamics=False)
    assert w["status"] == "OK"
    assert w["kpi"]["E_unmet_MWh"] > 100.0                     # winter cloudy day cannot meet demand: reported, not hidden
    assert any("demand met" in x for x in w["warnings"])


# ---------------------------------------------------------------- closure and second law
def test_balance_closure(base):
    cl_ = base["eb"]["closure"]
    assert abs(cl_["energy"]) < 1e-9 and abs(cl_["mass"]) < 1e-9 and abs(cl_["units_max"]) < 1e-9
    for u in base["eb"]["units"]:
        assert abs(u["rel"]) < 1e-9, u["tag"]


def test_exergy_second_law(base):
    xa = base["xa"]
    assert abs(xa["closure"]) < 1e-9
    assert not xa["negative_S_gen"]
    for r in xa["rows"]:
        assert r["S_gen"] >= 0.0, r["tag"]
    assert abs(sum(r["share"] for r in xa["rows"]) - 1.0) < 1e-9
    assert 0.9 < xa["eta_ex"] < base["kpi"]["eta_th"]          # exergy efficiency below energy efficiency


def test_cyclic_steady_state(base):
    cv = base["day"]["conv"]
    assert cv["converged"] and cv["residual"] < 1e-9


# ---------------------------------------------------------------- properties and correlations
def test_salt_properties_zavoico():
    s = Salt("solar_salt")
    T = 400.0 + C2K
    assert rel(s.rho(T), 2090.0 - 0.636 * 400.0) < 1e-12
    assert rel(s.cp(T), 1443.0 + 0.172 * 400.0) < 1e-12
    # enthalpy is the integral of cp: check by quadrature
    Ts = np.linspace(290 + C2K, 565 + C2K, 2001)
    dh = np.trapezoid([s.cp(t) for t in Ts], Ts)
    assert rel(s.hT(565 + C2K) - s.hT(290 + C2K), dh) < 1e-6
    # entropy: ds = cp dT / T
    ds = np.trapezoid([s.cp(t) / t for t in Ts], Ts)
    assert rel(s.s(565 + C2K) - s.s(290 + C2K), ds) < 1e-6


def test_enthalpy_inversion():
    s = Salt("solar_salt")
    for t in (300.0, 450.0, 560.0):
        T = t + C2K
        for P in (1.0e5, 30e5):
            assert abs(s.T_from_h(s.h(T, P), P, 700.0) - T) < 1e-8


def test_colebrook_limits():
    f, it = f_colebrook(1000.0, 1e-4)
    assert rel(f, 64.0 / 1000.0) < 1e-12                        # laminar limit
    for Re in (1e4, 1e5, 1e6, 1e7):
        for e in (1e-5, 1e-4, 1e-3):
            f, _ = f_colebrook(Re, e)
            rhs = -2.0 * math.log10(e / 3.7 + 2.51 / (Re * math.sqrt(f)))
            assert abs(1.0 / math.sqrt(f) - rhs) < 1e-9        # satisfies the implicit equation
            assert rel(f, f_churchill(Re, e)) < 0.03


def test_fully_rough_limit():
    e = 1e-3
    f, _ = f_colebrook(1e10, e)
    f_vk = (-2.0 * math.log10(e / 3.7)) ** -2                    # von Karman fully rough
    assert rel(f, f_vk) < 1e-3


# ---------------------------------------------------------------- equipment
def test_api650_one_foot_hand(base):
    tk = base["sz"]["tanks"]["hot"]
    c1 = tk["courses"][0]
    D, G, H = tk["D"], tk["G"], c1["H_above"]
    td = 4.9 * D * (H - 0.3) * G / (tk["S_d"] / 1e6) + tk["CA"]  # API 650 5.6.3.2 (SI)
    assert rel(c1["t_design"], td) < 1e-9
    assert c1["t"] >= c1["t_design"] and c1["t"] >= es.t_min_api(D)


def test_hoop_stress_below_allowable(base):
    for tk in base["sz"]["tanks"].values():
        assert tk["hoop_stress_bottom"] <= tk["S_d"] * 1.0001


def test_pump_power_definition():
    Psh, Pel = hy.pump_power(100.0, 50.0, 0.8, 0.95)
    assert rel(Psh, 100.0 * 9.80665 * 50.0 / 0.8) < 1e-12 and rel(Pel, Psh / 0.95) < 1e-12


def test_drag_valve_identity(base):
    """PV-102 drop = downcomer-base pressure - (atmosphere + lift to the T-201 roof nozzle + downstream friction)."""
    P, hc = base["P"], base["dp"]["hc"]
    s, c = P["salt"], base["c"]
    seg = {g["seg"]: g for g in hc["segments"]}
    Th = seg["down_vert"]["T"]
    after = s.P_atm + s.rho(Th) * 9.80665 * (P["H_shell"] + 1.0) + seg["down_rack"]["dp_f"] + seg["hot_in"]["dp_f"]
    assert rel(hc["dp_pv"], hc["P_down_base"] - after) < 1e-12
    base_p = c["hydraulics.P_rec_out"] + s.rho(Th) * 9.80665 * c["hydraulics.H_tower"] - seg["down_vert"]["dp_f"]
    assert rel(hc["P_down_base"], base_p) < 1e-12
    assert hc["dp_pv"] > 20e5                                    # 140 m of hot salt minus friction and the nozzle lift


def test_npsh_and_velocity_constraints(base):
    chk = base["checks"]
    for k in ("NPSH", "pipe velocity", "receiver tube velocity", "drag valve", "freeze margin", "salt stability"):
        assert chk[k]["ok"], k


# ---------------------------------------------------------------- inputs and robustness
def test_input_range_rejected(case):
    with pytest.raises(InputError):
        to_si(set_value(case, "salt", "T_hot", 900.0))
    with pytest.raises(InputError):
        to_si(set_value(set_value(case, "salt", "T_cold", 560.0), "salt", "T_hot", 550.0))


def test_infeasible_is_reported_not_substituted(case):
    r = run_case(set_value(case, "salt", "T_hot", 2000.0), dynamics=False)
    assert r["status"] == "INFEASIBLE" and "reason" in r and "kpi" not in r


# ---------------------------------------------------------------- automation
def test_dynamic_scenarios_safe(base):
    for sc, _ in cl.SCENARIOS:
        d = cl.simulate(base["P"], base["dp"], sc)
        assert d["kpi"]["safe"], sc
    s = cl.sequence_log()
    assert s["ok"] and s["path"][0] == s["path"][-1]


def test_cause_effect_complete():
    for cause, eff in cl.CAUSE_EFFECT.items():
        assert eff and all(e in cl.EFFECTS for e in eff), cause
    tags = {a[0] for a in cl.ALARMS}
    assert {"TAH-101", "EA-PWR", "XA-COMM"} <= tags


# ---------------------------------------------------------------- economics
def test_crf_and_lcos(base):
    c = base["c"]
    i, n = c["economics.interest"], c["economics.life"]
    assert rel(ec.crf(i, n), i * (1 + i) ** n / ((1 + i) ** n - 1)) < 1e-12
    op, cap = base["opex"], base["capex"]
    assert rel(op["lcos"], (op["CRF"] * cap["total"] + op["total"]) / op["E_cycled_kWh"]) < 1e-12


def test_monte_carlo_reproducible(base):
    a = ec.monte_carlo(base, n=200, seed=3); b = ec.monte_carlo(base, n=200, seed=3)
    assert a["lcos"] == b["lcos"] and a["p10"] < a["p50"] < a["p90"]


def test_crane_fittings_K():
    """Crane TP-410: f_T of clean steel NPS 20 STD is about 0.012 (Crane table A-27); K = n f_T."""
    from cspstore.input_validation import load_db
    db = load_db()
    ft = hy.f_turbulent(0.48894, 45e-6)
    assert abs(ft - 0.012) < 0.0005
    assert hy.k_fitting(db, "gate_valve", 0.48894, 45e-6) == pytest.approx(8 * ft, rel=1e-12)
    assert hy.k_fitting(db, "exit", 0.48894, 45e-6) == 1.0


def test_hitec_xl_kearney_table2():
    """Hitec XL correlations reproduce Kearney et al. 2003, Table 2 at 300 degC."""
    from cspstore.input_validation import load_db
    hx = Salt("hitec_xl", load_db()); T = 300.0 + C2K
    assert hx.rho(T) == pytest.approx(1992.0, rel=5e-3)
    assert hx.cp(T) == pytest.approx(1447.0, rel=5e-3)
    assert hx.mu(T) * 1e3 == pytest.approx(6.37, rel=2e-2)
