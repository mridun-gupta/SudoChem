"""Regression and physics tests for the CPS-22 engine.  python -m pytest -q"""
import json
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from hpsep.properties import Components
from hpsep.equilibrium import Thermo, MODELS, EquilibriumError
from hpsep.process import run_case, load_case, set_val, summary, InputError
from hpsep import nrtl, srk

C = Components()
Z = np.array([0.005, 0.28, 0.715])


@pytest.fixture(scope="module")
def base():
    return run_case()


def test_default_case_regression(base):
    s = summary(base)
    assert s["T_flash_C"] == pytest.approx(162.1919, abs=2e-3)
    assert s["beta"] == pytest.approx(0.56393, abs=1e-4)
    assert s["rec_EtOH"] == pytest.approx(0.80, abs=1e-8)
    assert s["Q_E101_kW"] == pytest.approx(4409.4, rel=1e-3)


def test_balances_close(base):
    b = base["balances"]
    assert max(abs(v) for v in b["component_closure"]) < 1e-12
    assert abs(b["mass_closure"]) < 1e-12
    assert abs(b["energy_closure_flash_train"]) < 1e-10
    assert abs(b["energy_closure_overall"]) < 1e-10


def test_fugacity_equality_at_solution(base):
    assert base["balances"]["fugacity_residual"] < 1e-9


def test_all_solves_converged(base):
    assert all(c["converged"] for c in base["convergence"])
    assert base["convergence"][0]["residual"] < 1e-10


def test_nrtl_gibbs_duhem():
    """sum_i x_i d ln gamma_i / d x_k (constrained) = 0 at constant T, P."""
    x = np.array([0.1, 0.3, 0.6]); T = 420.0; h = 1e-6
    d = np.array([1.0, -1.0, 0.0])
    g1 = nrtl.ln_gamma(x + h * d, T, C.nrtl_b, C.nrtl_alpha)
    g0 = nrtl.ln_gamma(x - h * d, T, C.nrtl_b, C.nrtl_alpha)
    assert abs(np.dot(x, (g1 - g0) / (2 * h))) < 1e-7


def test_nrtl_hE_analytic_vs_numeric():
    x = np.array([0.02, 0.3, 0.68]); T = 430.0; h = 1e-3
    num = -C.R * T ** 2 * (nrtl.gE_RT(x, T + h, C.nrtl_b, C.nrtl_alpha) - nrtl.gE_RT(x, T - h, C.nrtl_b, C.nrtl_alpha)) / (2 * h)
    assert nrtl.hE(x, T, C.nrtl_b, C.nrtl_alpha, C.R) == pytest.approx(num, rel=1e-6)


def test_gamma_pure_component_limit():
    for i in range(3):
        x = np.zeros(3); x[i] = 1.0
        assert nrtl.gamma(x, 400.0, C.nrtl_b, C.nrtl_alpha)[i] == pytest.approx(1.0, abs=1e-12)


def test_srk_ideal_gas_limit():
    r = srk.mixture(C, 450.0, 10.0, np.array([0.1, 0.4, 0.5]), "V")
    assert r["Z"] == pytest.approx(1.0, abs=1e-5)
    assert np.all(np.abs(r["lnphi"]) < 1e-5)


def test_models_agree_at_low_pressure():
    """At low P every gamma-based formulation tends to modified Raoult (M2)."""
    x = np.array([0.0, 0.3, 0.7]); T = 320.0
    P2 = Thermo(C, "MRAOULT").bubble_P(x, T)[0]
    P4 = Thermo(C, "GPHI_FULL").bubble_P(x, T)[0]
    assert P4 == pytest.approx(P2, rel=5e-3)


def test_rachford_rice_binary_analytic():
    """z = (0.4, 0.6), K = (2, 0.5): 0.4/(1+b) = 0.3/(1-0.5b)  ->  b = 0.2 exactly."""
    z = np.array([0.4, 0.6]); K = np.array([2.0, 0.5])
    beta, its, res, state = Thermo.rachford_rice(z, K)
    assert state == "two-phase"
    assert beta == pytest.approx(0.2, abs=1e-13)


def test_bubble_dew_bracket_flash():
    th = Thermo(C)
    Tb, _ = th.bubble_T(Z, 10e5); Td, _ = th.dew_T(Z, 10e5)
    assert Tb < Td
    assert th.flash_TP(Z, Tb - 1.0, 10e5)["state"] == "liquid"
    assert th.flash_TP(Z, Td + 1.0, 10e5)["state"] == "vapour"
    r = th.flash_TP(Z, 0.5 * (Tb + Td), 10e5)
    assert r["state"] == "two-phase" and 0 < r["beta"] < 1


def test_input_validation_rejects_bad_composition():
    c = set_val(load_case(), "feed", "z", [0.5, 0.5, 0.5])
    with pytest.raises(InputError):
        run_case(c)


def test_input_validation_rejects_negative_flow():
    with pytest.raises(InputError):
        run_case(set_val(load_case(), "feed", "F", -10.0))


def test_infeasible_temperature_is_flagged():
    c = set_val(load_case(), "flash", "spec", "T")
    c = set_val(c, "flash", "T", 120.0)           # subcooled at 10 bar
    with pytest.raises(EquilibriumError):
        run_case(c)


def test_hand_calculation_agreement(base):
    sys.path.insert(0, os.path.join(ROOT, "verification"))
    from manual_vs_software import compare
    from hpsep.report_data import jsonable
    rows = compare(jsonable(base))
    assert len(rows) >= 40
    assert all(r["rel_dev"] <= 1e-4 for r in rows)


def test_validation_against_measured_vle():
    from hpsep.validation import v1_cristino
    v = v1_cristino(C)
    assert v["models"]["GPHI_FULL"]["AARD_P_pct"] < 3.0
    assert v["models"]["GPHI_FULL"]["AAD_y"] < 0.03


def test_tolerance_refinement():
    """Tightening the flash tolerance by 100x changes beta by less than 1e-9."""
    import hpsep.equilibrium as E
    th = Thermo(C)
    r1 = th.flash_TP(Z, 435.0, 10e5)
    old = E.TOL_K; E.TOL_K = old / 100
    try:
        r2 = th.flash_TP(Z, 435.0, 10e5)
    finally:
        E.TOL_K = old
    assert abs(r1["beta"] - r2["beta"]) < 1e-9
