"""Regression and physics tests for the gmeoh engine (python -m pytest -q)."""
import copy
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from gmeoh.input_validation import load_case, to_si, set_value, InputError   # noqa: E402
from gmeoh.model import run_case, scenario_case, props                       # noqa: E402
from gmeoh import unit_ops as uo                                               # noqa: E402
from gmeoh import control_logic as cl                                          # noqa: E402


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


# ---------------------------------------------------------------- regression (3 cases)
def test_base_regression(base):
    k = base["kpi"]
    assert rel(k["production_t_d"], 100.0) < 1e-6
    assert k["purity_wt"] >= 0.9985
    assert 1.40 < k["CO2_t_t"] < 1.44          # stoichiometric 1.3735 t/t plus losses
    assert 0.188 < k["H2_t_t"] < 0.200          # stoichiometric 0.18867 t/t plus losses
    assert 0.30 < k["per_pass_CO2"] < 0.35
    assert 10.5 < k["el_total_MWh_t"] < 11.5
    assert 80.0 < base["opex"]["LCOM_INR_kg"] < 100.0


def test_alt_a_regression(case):
    r = run_case(scenario_case(case, "Alt A"), dynamics=False)
    assert r["status"] == "OK"
    assert 0.19 < r["kpi"]["per_pass_CO2"] < 0.25            # lower pressure, lower conversion
    assert r["opex"]["LCOM_INR_kg"] > 85.0


def test_turndown_regression(case):
    r = run_case(scenario_case(case, "Turndown 40 %"), dynamics=False)
    assert r["status"] == "OK"
    assert rel(r["kpi"]["production_t_d"], 40.0) < 1e-3
    assert any("spill-back" in w for w in r["warnings"])     # anti-surge recycle active at 40 %
    assert r["kpi"]["el_process_kWh_t"] > 300.0              # specific process power rises at part load


# ---------------------------------------------------------------- closure
def test_balance_closure(base):
    pb = base["plant"]
    assert abs(pb["eps_p"]) < 1e-6
    assert abs(pb["E_rel"]) < 1e-6
    for u in base["eb"]["units"]:
        assert abs(u["closure_rel"]) < 1e-6, u["tag"]


def test_exergy_gouy_stodola(base):
    xa = base["xa"]
    assert xa["E_D_total"] > 0
    for u in xa["units"]:
        assert u["E_D"] > -1.0, u["tag"]                     # second law: no negative destruction (W)
        assert abs(u["E_D"] - u["E_D_x"]) < 1e-6 * max(1.0, abs(u["Ex_in"])), u["tag"]   # Gouy-Stodola = exergy balance


# ---------------------------------------------------------------- limiting cases and physics
def test_rachford_rice_binary_analytic():
    z = np.array([0.5, 0.5]); K = np.array([2.0, 0.5])
    beta, it, res = uo.rachford_rice(z, K)
    assert abs(beta - 0.5) < 1e-12                           # symmetric case: beta = 0.5 exactly


def test_rachford_rice_single_phase():
    assert uo.rachford_rice(np.array([0.5, 0.5]), np.array([0.5, 0.8]))[0] == 0.0
    assert uo.rachford_rice(np.array([0.5, 0.5]), np.array([2.0, 3.0]))[0] == 1.0


def test_equilibrium_constant_trend():
    pr = props()
    # methanol synthesis is exothermic: K falls with temperature
    assert uo.lnK_eq(pr, 500.0)[0] > uo.lnK_eq(pr, 550.0)[0]


def test_reactor_reaches_equilibrium(base):
    cv = base["mb"]["convergence"]
    for n, v in cv.items():
        assert v["converged"], n
        assert v["residual"] < 1e-6, n


def test_zero_purge_rejected(case):
    with pytest.raises(InputError):
        to_si(set_value(case, "loop", "purge", 0.0))


# ---------------------------------------------------------------- input validation and failure path
def test_input_out_of_range(case):
    with pytest.raises(InputError):
        to_si(set_value(case, "loop", "P", 500.0))


def test_inconsistent_inputs(case):
    c2 = set_value(case, "loop", "T_in", 260.0)               # inlet hotter than reactor
    with pytest.raises(InputError):
        to_si(c2)


def test_failure_path_reported(case):
    c2 = copy.deepcopy(case)
    c2["loop"]["T_R"]["range"] = [100, 400]; c2["loop"]["T_R"]["value"] = 400.0   # outside the NASA/Henry data range
    c2["loop"]["T_in"]["range"] = [100, 400]
    r = run_case(c2, dynamics=False)
    assert r["status"] == "INFEASIBLE"                         # steam drum above 0.97 Tc of water: no number reported
    assert "saturated water" in r["reason"]


# ---------------------------------------------------------------- automation
def test_sequence_permissives_and_reset():
    log = cl.startup_sequence()
    reasons = [x[3] for x in log]
    assert any("permissive for PRESSURISE not met" in r for r in reasons)
    assert any("permissive for FEED_IN not met" in r for r in reasons)
    assert any("reset refused" in r for r in reasons)
    assert log[-1][2] == "IDLE"


def test_sequencer_timeout():
    s = cl.Sequencer()
    s.event("start", 0.0)
    s.event("o2_ok", 10.0, {"O2": 0.003}, timeout=1.0)        # too late: abort per SEQUENCE table
    assert s.state != "PRESSURISE"


def test_dynamics_bfw_loss_trips(base):
    d = cl.simulate(base["c"], base["eb"], base["sz"], "bfw_loss")
    assert d["esd"] and d["esd_t"] is not None


def test_dynamics_2oo3_no_upset(base):
    d = cl.simulate(base["c"], base["eb"], base["sz"], "pt_fail_2oo3")
    assert not d["esd"]
    assert max(d["log"]["P"]) < 1.02 * base["c"]["loop.P"]


def test_dynamics_actuator_failure_override(base):
    d = cl.simulate(base["c"], base["eb"], base["sz"], "pv401_fail")
    assert not d["esd"]                                     # PIC-201 feed-cutback override keeps the loop below PAHH
    assert d["P_max"] < 82e5
    assert any(a[1] == "TAL-201" for a in d["alarms"])


def test_dynamics_comms_loss_hold_and_restart(base):
    d = cl.simulate(base["c"], base["eb"], base["sz"], "comms_loss")
    msgs = [a[2] for a in d["alarms"] if a[1] == "SEQ"]
    assert any("HOLD" in m for m in msgs) and any("RAMP_UP" in m for m in msgs)
    assert not d["esd"]
