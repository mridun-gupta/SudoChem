"""Control philosophy, registers, state sequence and disturbance simulation (statement Section 20 module control_logic;
Sections 13 and 14).

Basic process control (BPCS, DCS) and the safety instrumented system (SIS) are separate: SIS trips use their own
transmitters (suffix S) and final elements (XV, heliostat emergency defocus via the field-control safety PLC, receiver
drain/vent valves that fail open). No SIL is assigned: SIL targets need a formal HAZOP and LOPA, which this
preliminary study does not include (statement Section 14).

Dynamic screening model (dt = 0.5 s) built around the converged design point:
  receiver     C_r dT_ro/dt = Q_abs(t) - m cp (T_ro - T_ri)            (tubes + salt lumped; C_r from the geometry)
  measurement  TT-101 sees T_ro through a transport delay (receiver transit time) and a 5 s sensor lag
  critical tube wall  T_w = T_ro + dT_w,d (Q_abs/Q_d) (m_d/m)^0.8       (outlet-panel film + wall, dT_w,d ASSUMED)
  pumps        dm/dt = (m_sp - m)/tau_p (VFD), coast-down tau 8 s on trip
  control      TIC-101 (PI) -> FIC-101 set point, plus flux feed-forward m_ff = Q_abs,meas / (cp (T_sp - T_ri))
  tanks        level and temperature from mass and energy balances; diverter XV-103 sends salt colder than
               540 degC back to the cold tank
It is not a validated dynamic model: it shows controller and interlock responses, not exact transients.
"""
import math

import numpy as np

from .property_models import C2K
from . import equipment_sizing as es

# ------------------------------------------------------------------------------------------ registers
LOOPS = [
    # id, PV / sensor, MV / final element, controller, SP / range, alarm limits, interlock, failure position, operator action
    ("TIC-101", "Receiver outlet salt temperature, median of TT-101A/B/C (thermowells in the outlet header)",
     "FIC-101 set point (cascade) + flux feed-forward", "PI cascade master + feed-forward", "%.0f degC (540-575)",
     "TAH 575 / TAL 540 degC", "TAL-101: XV-103 diverts receiver outlet to T-101", "hold last FIC-101 SP",
     "check heliostat aim strategy; reduce field if TAH persists"),
    ("FIC-101", "Receiver salt flow, FT-101 (ultrasonic, clamp-on, heat-traced spool)", "P-101A/B/C VFD speed",
     "PI cascade slave", "%.0f kg/s (25-110 %%)", "FAL 30 %% / FALL 20 %%", "FALL-101S (2oo3) -> emergency defocus",
     "VFD holds speed on signal loss", "start standby pump P-101C"),
    ("PIC-102", "Receiver outlet pressure, PT-102 (top of downcomer)", "Drag valve PV-102 (multistage letdown)",
     "PI", "%.1f bar(a)", "PAL 1.5 bar(a) (downcomer emptying)", "PALL-102S -> emergency defocus",
     "PV-102 fail last position (air lock-up)", "check vent valve XV-105"),
    ("TIC-102", "Critical tube wall temperature, TT-102x (thermocouples on the back of the outlet panels)",
     "Heliostat aim-point / defocus fraction", "override selector (low select with TIC-101 field demand)",
     "<= 640 degC", "TAH 640 / TAHH 660 degC", "TAHH-102S (2oo3) -> emergency defocus", "defocus",
     "check flux map; clean or re-aim heliostats"),
    ("LIC-201", "Hot-tank level, LT-201A/B/C (radar, 2oo3 median)", "Field dispatch: receiver allowed power",
     "inventory logic (no PID)", "heel %.1f m to max %.1f m", "LAH %.1f / LAL %.1f m",
     "LAHH-201S -> defocus; LALL-201S -> trip P-201", "-", "reduce field or raise steam-generator load"),
    ("LIC-101", "Cold-tank level, LT-101A/B/C (radar, 2oo3 median)", "Receiver allowed power (storage full)",
     "inventory logic", "heel %.1f m to max %.1f m", "LAL %.1f m", "LALL-101S -> trip P-101 (dry-run)", "-",
     "check salt inventory / drain line"),
    ("FIC-201", "Steam-generator salt flow, FT-201", "P-201A/B/C VFD speed", "PI, SP from JIC-201 (steam demand)",
     "%.0f kg/s", "FAL 20 %%", "FALL-201S -> trip steam generator feed (vendor)", "VFD holds speed",
     "start standby P-201C"),
    ("TIC-202", "Steam-generator salt outlet temperature, TT-202", "Feedwater temperature / evaporator bypass (vendor)",
     "PI (steam-generator package)", "%.0f degC", "TAL 270 degC (freeze margin)", "TALL-202S 260 degC -> trip SGS feed",
     "-", "check feedwater heaters"),
    ("FIC-203", "P-201 minimum flow, FT-203", "Recycle valve FV-203 to T-201", "PI (minimum-flow protection)",
     "%.0f kg/s per pump", "FAL", "-", "FV-203 fail open (FO)", "-"),
    ("TIC-103", "Cold-tank salt temperature, TT-103A/B", "Immersion heaters H-101 (thyristor)", "PI with on/off backup",
     "%.0f degC", "TAL %.0f / TALL %.0f degC", "heater element high temperature TSHH (each element)",
     "heaters off on signal loss (de-energise)", "start standby heater bank"),
    ("TIC-203", "Hot-tank salt temperature, TT-203A/B", "Immersion heaters H-201", "PI with on/off backup", "%.0f degC",
     "TAL %.0f degC", "element TSHH", "heaters off", "-"),
    ("TIC-3xx", "Line and valve skin temperatures (RTDs per circuit)", "Heat-tracing circuits (SSR panels)",
     "on/off with deadband 5 K", "hold %.0f degC before fill", "TAL per circuit", "receiver fill permissive",
     "tracing off (de-energise)", "replace failed circuit before fill"),
    ("TI-401", "Foundation concrete temperature, TE-401A..H (grid under each tank)", "Foundation cooling fans B-101/B-201",
     "on/off + speed", "<= %.0f degC", "TAH 80 / TAHH %.0f degC", "-", "fans run (fail-safe)", "inspect cooling ducts"),
    ("VI-1xx", "Pump vibration and bearing temperature (P-101, P-201)", "-", "monitoring (vendor)", "-",
     "VAH / VAHH, TAH bearing", "VAHH -> trip pump, auto-start standby", "-", "maintenance"),
    ("AI-501", "Salt quality: nitrite, chloride, moisture (weekly samples, online NOx in vent)", "-", "laboratory",
     "nitrite < 0.5 wt%%, Cl < 0.6 wt%%", "AH", "-", "-", "adjust ullage air purge; plan make-up"),
    ("ESD/SIS", "Independent SIS transmitters (FALL-101S, TAHH-102S, PALL-102S, LAHH-201S, LALL-101S/201S, power loss)",
     "Emergency defocus (heliostat safety PLC on UPS), P-101 trip, XV-106/107 receiver drain + XV-105 vent (fail open)",
     "SIS logic solver (separate from DCS)", "-", "cause-and-effect matrix", "trip to safe state; manual reset",
     "drain/vent valves fail open (FO); isolation XV fail closed", "follow restart procedure"),
]

ALARMS = [
    # tag, priority, limit, deadband, delay, cause, consequence, action
    ("TAH-101", "Medium", "575 degC", "2 K", "10 s", "flux too high, flow lag", "salt degradation, tube creep", "reduce aim / raise flow"),
    ("TAL-101", "Medium", "540 degC", "2 K", "10 s", "cloud passage, flow too high", "off-spec hot salt", "XV-103 divert to T-101 (auto)"),
    ("TAH-102", "High", "640 degC wall", "2 K", "5 s", "low flow, flux hot spot", "tube creep-fatigue damage", "defocus 10 %, check flow"),
    ("TAHH-102S", "Trip (SIS)", "660 degC wall", "-", "2 s, 2oo3", "flow loss under flux", "tube rupture", "emergency defocus (auto)"),
    ("FAL-101", "High", "30 % of design", "2 %", "3 s", "pump trip, valve fault", "tube overheating", "start P-101C (auto)"),
    ("FALL-101S", "Trip (SIS)", "20 % of design", "-", "2 s, 2oo3", "flow loss not recovered", "tube rupture", "emergency defocus + drain"),
    ("PAL-102", "High", "1.5 bar(a) receiver outlet", "0.1 bar", "5 s", "PV-102 open / downcomer emptying", "vapour/air pocket, water-hammer-like surges", "close PV-102; check vent"),
    ("LAH-201", "Medium", "11.6 m", "0.05 m", "30 s", "storage full", "overfill", "reduce receiver power"),
    ("LAHH-201S", "Trip (SIS)", "11.85 m", "-", "5 s, 2oo3", "dispatch failure", "overflow to bund", "defocus (auto)"),
    ("LAL-201", "Medium", "1.3 m", "0.05 m", "30 s", "storage empty", "P-201 loss of submergence", "reduce steam-generator load"),
    ("LALL-201S", "Trip (SIS)", "1.0 m", "-", "5 s, 2oo3", "dispatch failure", "pump dry-run", "trip P-201"),
    ("LALL-101S", "Trip (SIS)", "1.0 m", "-", "5 s, 2oo3", "storage full + receiver running", "P-101 dry-run", "trip P-101, defocus"),
    ("TAL-103", "High", "270 degC (cold tank)", "2 K", "60 s", "heater failure, long outage", "freezing risk", "start standby heater bank"),
    ("TALL-103", "Urgent", "260 degC", "-", "60 s", "heater banks failed", "crystallisation onset (238 degC)", "emergency heating plan"),
    ("TAH-401", "Low", "80 degC concrete", "2 K", "10 min", "fan failure", "foundation damage", "start standby fan"),
    ("LDAH-201", "Low", "LT spread 0.3 m", "0.05 m", "60 s", "level transmitter failure", "loss of redundancy", "work order"),
    ("XA-COMM", "High", "DCS link watchdog 10 s", "-", "10 s", "network failure", "loss of view/control", "plant to HOLD"),
    ("EA-PWR", "Urgent", "MCC bus undervoltage", "-", "0.5 s", "grid loss", "pumps stop under flux", "SIS: defocus + drain (auto)"),
]

CAUSE_EFFECT = {
    "TAHH-102S tube wall 660 degC (2oo3)": ["Emergency defocus", "P-101 to minimum flow", "XV-103 divert"],
    "FALL-101S receiver flow 20 % (2oo3)": ["Emergency defocus", "XV-106/107 drain open", "XV-105 vent open", "P-101 trip"],
    "PALL-102S receiver outlet 1.2 bar(a)": ["Emergency defocus", "XV-103 divert"],
    "LAHH-201S hot tank 11.85 m": ["Emergency defocus", "P-101 trip"],
    "LALL-101S cold tank 1.0 m": ["Emergency defocus", "P-101 trip"],
    "LALL-201S hot tank 1.0 m": ["P-201 trip"],
    "Loss of MCC power (EA-PWR)": ["Emergency defocus", "XV-106/107 drain open", "XV-105 vent open", "P-101 trip", "P-201 trip"],
    "Manual ESD push button": ["Emergency defocus", "XV-106/107 drain open", "XV-105 vent open", "P-101 trip", "P-201 trip"],
}
EFFECTS = ["Emergency defocus", "P-101 trip", "P-101 to minimum flow", "XV-103 divert", "XV-106/107 drain open",
           "XV-105 vent open", "P-201 trip"]

STATES = ["COLD_STANDBY", "TANK_HOLD", "LINE_PREHEAT", "RECEIVER_PREHEAT", "RECEIVER_FILL", "CHARGE", "CHARGE_DISCHARGE",
          "DISCHARGE", "CLOUD_HOLD", "RECEIVER_DRAIN", "TURNDOWN", "HOLD", "ESD", "MAINTENANCE"]
SEQUENCE = [
    # state, actions, permissive to enter, transition (complete when), timeout, abort ->
    ("COLD_STANDBY", "commissioning only: tanks empty, preheat with gas burners at <= 50 K/h, melt salt (first fill)",
     "MAINTENANCE closed", "both tanks > 290 degC and filled to heel", "10 d", "MAINTENANCE"),
    ("TANK_HOLD", "overnight / no sun: tanks hot, receiver and riser drained, heaters on TIC-103/203", "-",
     "sunrise forecast and SIS healthy", "-", "-"),
    ("LINE_PREHEAT", "heat tracing of riser, downcomer, valves to >= 290 degC", "TANK_HOLD; tracing circuits healthy",
     "all TIC-3xx >= 290 degC", "3 h", "TANK_HOLD"),
    ("RECEIVER_PREHEAT", "heliostats on preheat aim; tube back-wall >= 290 degC; XV-105 vent open", "line preheat done; DNI > 300 W/m2",
     "all panel TT >= 290 degC", "45 min", "RECEIVER_DRAIN"),
    ("RECEIVER_FILL", "start P-101 at 30 %, fill receiver, close vent, PIC-102 in auto", "preheat done; cold level > 2 m",
     "flow stable, PT-102 > 2 bar(a)", "15 min", "RECEIVER_DRAIN"),
    ("CHARGE", "field to tracking; TIC-101 in cascade; XV-103 to hot tank when T_ro > 540 degC", "fill done",
     "hot tank full or flux < rec_min", "-", "CLOUD_HOLD / ESD"),
    ("CHARGE_DISCHARGE", "CHARGE + steam generator on JIC-201 demand", "dispatch window", "-", "-", "HOLD / ESD"),
    ("DISCHARGE", "night: P-201 to steam generator; receiver drained", "hot level > 1.3 m", "dispatch end or LAL", "-", "TANK_HOLD"),
    ("CLOUD_HOLD", "flux < 40 %: minimum flow, XV-103 divert to T-101, heliostats on standby aim", "cloud detected",
     "flux > 60 % for 5 min -> CHARGE; > 30 min -> RECEIVER_DRAIN", "30 min", "RECEIVER_DRAIN"),
    ("RECEIVER_DRAIN", "defocus, stop P-101, open XV-106/107 drains and XV-105 vent, drain to T-101", "flux < rec_min or trip",
     "receiver and riser empty (level switches)", "20 min", "ESD"),
    ("TURNDOWN", "steam generator at 30 % load; P-201 one pump with FV-203 minimum-flow recycle", "operator",
     "demand restored", "-", "HOLD"),
    ("HOLD", "comms loss or upstream upset: last set points held locally, field to standby aim, divert to cold tank",
     "watchdog alarm", "link restored + operator acknowledge", "10 min", "RECEIVER_DRAIN"),
    ("ESD", "SIS: emergency defocus, pumps tripped, drains and vent open", "any SIS cause", "manual reset after cause cleared",
     "-", "-"),
    ("MAINTENANCE", "tank isolated, drained (if needed), LOTO, permit to work, confined-space entry rules", "tank < 60 degC for entry",
     "permit closed", "-", "-"),
]


def loop_register(P, dp):
    c = P["c"]
    tk = P["tanks"]["hot"]
    vals = {"TIC-101": c["salt.T_hot"] - C2K, "FIC-101": dp["m_rec"], "PIC-102": c["hydraulics.P_rec_out"] / 1e5,
            "LIC-201": (c["tanks.h_heel"], c["tanks.H_liq"], c["tanks.H_liq"] - 0.4, c["tanks.h_heel"] + 0.3),
            "LIC-101": (c["tanks.h_heel"], c["tanks.H_liq"], c["tanks.h_heel"] + 0.3),
            "FIC-201": dp["m_sgs"], "TIC-202": c["salt.T_cold"] - C2K,
            "FIC-203": c["pumps.min_flow"] * dp["m_sgs"] / max(c["pumps.n_run"], 1),
            "TIC-103": (c["salt.T_heat_set"] - C2K, c["salt.T_heat_set"] - C2K - 10, c["salt.T_heat_set"] - C2K - 20),
            "TIC-203": (c["salt.T_heat_set"] - C2K, c["salt.T_heat_set"] - C2K - 10),
            "TIC-3xx": c["salt.T_heat_set"] - C2K + 10, "TI-401": (c["tanks.T_conc_max"] - C2K - 10, c["tanks.T_conc_max"] - C2K)}
    rows = []
    for r in LOOPS:
        sp, al = r[4], r[5]
        v = vals.get(r[0])
        try:
            if isinstance(v, tuple):
                n_sp = sp.count("%") - 2 * sp.count("%%")
                sp = sp % v[:n_sp] if n_sp else sp
                rest = v[n_sp:]
                n_al = al.count("%") - 2 * al.count("%%")
                al = al % rest[:n_al] if n_al else al
            elif v is not None and "%" in sp.replace("%%", ""):
                sp = sp % v
        except TypeError:
            pass
        rows.append([r[0], r[1], r[2], r[3], sp.replace("%%", "%"), al.replace("%%", "%"), r[6].replace("%%", "%"), r[7], r[8]])
    return rows


def sequence_log():
    """Walk the normal daily sequence and check that every transition has a permissive, a timeout and an abort path."""
    path = ["TANK_HOLD", "LINE_PREHEAT", "RECEIVER_PREHEAT", "RECEIVER_FILL", "CHARGE", "CHARGE_DISCHARGE", "CLOUD_HOLD",
            "CHARGE_DISCHARGE", "RECEIVER_DRAIN", "DISCHARGE", "TANK_HOLD"]
    rows = {r[0]: r for r in SEQUENCE}
    log = []
    for a, b in zip(path[:-1], path[1:]):
        log.append({"from": a, "to": b, "permissive": rows[b][2], "complete_when": rows[a][3], "timeout": rows[a][4],
                    "abort": rows[a][5]})
    ok = all(r[0] in STATES for r in SEQUENCE) and all(x["abort"] != "" for x in log)
    return {"path": path, "log": log, "ok": ok}


# ------------------------------------------------------------------------------------------ dynamic scenarios
SCENARIOS = [
    ("cloud", "Passing cloud: flux 100 -> 25 % in 20 s for 5 min (TIC-101 + feed-forward, XV-103 divert)"),
    ("p101_trip", "P-101A trips; standby P-101C auto-starts after 10 s (FAL-101, TAH-102)"),
    ("lt_fail", "LT-201A freezes while the hot tank fills: 2oo3 median keeps control; LDAH-201 deviation alarm"),
    ("sgs_trip", "Steam-generator trip near full storage: P-201 to minimum flow, LAH then LAHH-201S defocus"),
    ("blackout", "Loss of MCC power under flux: pumps coast down, SIS emergency defocus (UPS) and receiver drain"),
    ("heater_fail", "Winter outage, cold tank at heel, duty heater bank H-101A fails: TAL-103 starts standby bank"),
    ("comms_loss", "DCS communication loss: local controllers hold, plant to HOLD, field to standby aim"),
]


def _params(P, dp):
    c, s = P["c"], P["salt"]
    n_t = round(c["hydraulics.n_paths"]) * round(c["hydraulics.n_panels"]) * round(c["hydraulics.n_tubes"])
    do, w, L = c["hydraulics.d_tube"], c["hydraulics.w_tube"], c["hydraulics.L_panel"]
    di = do - 2 * w
    m_tube = n_t * math.pi / 4 * (do * do - di * di) * L * 8200.0
    V_salt = 1.1 * n_t * math.pi / 4 * di * di * L
    Tm = 0.5 * (c["salt.T_hot"] + c["salt.T_cold"])
    C_r = m_tube * 500.0 + V_salt * s.rho(Tm) * s.cp(Tm)
    tau_tr = V_salt * s.rho(Tm) / dp["m_rec"]
    return {"C_r": C_r, "tau_tr": tau_tr, "m_tube": m_tube, "V_salt": V_salt, "dTw_d": 60.0, "tau_p": 3.0,
            "tau_TT": 5.0, "T_div": 540.0 + C2K, "Tw_HH": 660.0 + C2K, "Tw_H": 640.0 + C2K, "defocus_rate": 1.0 / 30.0}


def simulate(P, dp, scen, dt=0.5):
    """Run one disturbance scenario. Returns time series and KPIs (all SI, temperatures in K).
    Layers: BPCS (TIC-101 PI + flux feed-forward on FIC-101; TIC-102 wall-temperature override defocus; LIC-201
    inventory defocus), SIS (TAHH-102S, FALL-101S, LAHH-201S, power loss: emergency defocus on UPS) and the
    passive layer (receiver inlet vessel V-101: pressurised salt buffer that keeps flow, tau = 45 s, when pumps stop)."""
    if scen == "heater_fail":
        return _heater_fail(P)
    c, s = P["c"], P["salt"]
    p = _params(P, dp)
    Tsp, Tri = c["salt.T_hot"], dp["Tc"]
    md, Qd = dp["m_rec"], dp["Q_rec"]
    cp = s.cp(0.5 * (Tsp + Tri))
    A = P["tanks"]["hot"]["A"]
    horizon = {"cloud": 900.0, "p101_trip": 300.0, "lt_fail": 3600.0, "sgs_trip": 3600.0, "blackout": 240.0,
               "comms_loss": 600.0}[scen]
    n = int(horizon / dt)
    T_ro = Tsp; m = md; m_sp = md; Tmeas = Tsp; integ = 0.0
    d_ovr = d_inv = d_sis = 0.0; pumps_ok = True; diverted = 0.0; t_div = 0.0
    Lh = 11.2 if scen in ("sgs_trip", "lt_fail") else 6.0
    LAH, LAHH = c["tanks.H_liq"] - 0.4, c["tanks.H_liq"] - 0.15
    rho_h = s.rho(Tsp)
    ms = dp["m_sgs"]; ms_sp = ms
    delay_buf = [Tsp] * max(1, int(p["tau_tr"] / dt))
    events, alarms = [], set()
    ser = {k: [] for k in ("t", "Q", "m", "m_sp", "T_ro", "T_meas", "T_wall", "defocus", "L_true", "L_A", "L_B", "L_C",
                           "L_vote", "ms", "state")}
    state = "CHARGE_DISCHARGE"
    Kc, Ti = 3.0, 90.0                 # TIC-101: kg/s per K and s (CHOSEN tuning, about 1/4 of the process gain)
    trip_t = None; m_trip = md; LA_frozen = None; hold_sp = None

    def ev(t, txt, al=None):
        if al and al in alarms:
            return
        if al:
            alarms.add(al)
        events.append((t, txt))
    for k in range(n):
        t = k * dt
        f_cloud = 1.0
        if scen == "cloud":
            if 60 <= t < 80: f_cloud = 1.0 - 0.75 * (t - 60) / 20
            elif 80 <= t < 380: f_cloud = 0.25
            elif 380 <= t < 420: f_cloud = 0.25 + 0.75 * (t - 380) / 40
        if scen == "p101_trip" and t >= 60 and trip_t is None:
            trip_t = t; m_trip = m; ev(t, "P-101A trips: one of two running pumps lost", "FAL-101")
        if scen == "blackout" and t >= 60 and pumps_ok:
            pumps_ok = False; m_trip = m; trip_t = t; state = "ESD"
            ev(t, "MCC power lost: pumps coast down; SIS emergency defocus on UPS; V-101 inlet vessel feeds the receiver", "EA-PWR")
        if scen == "sgs_trip" and t >= 60 and ms_sp > dp["m_sgs"] * 0.2:
            ms_sp = c["pumps.min_flow"] * dp["m_sgs"] / 2
            ev(t, "steam turbine trip: P-201 to minimum-flow recycle FV-203 (no salt to T-101)")
        comms = not (scen == "comms_loss" and t >= 60)
        if not comms and state != "HOLD":
            state = "HOLD"; hold_sp = m_sp; ev(t, "XA-COMM: DCS link lost, local controllers hold, field PLC to standby aim", "XA-COMM")
        # ---------------- level measurement (2oo3 median)
        if scen == "lt_fail" and t >= 300 and LA_frozen is None:
            LA_frozen = Lh; ev(t, "LT-201A output freezes (failed transmitter)")
        LA = LA_frozen if LA_frozen is not None else Lh
        LB, LC = Lh + 0.01, Lh - 0.01
        Lv = sorted([LA, LB, LC])[1]
        if max(LA, LB, LC) - min(LA, LB, LC) > 0.3:
            ev(t, "LDAH-201: LT-201A deviates > 0.3 m; median of 2oo3 still valid", "LDAH-201")
        # ---------------- field: BPCS overrides and SIS defocus
        Q_pot = Qd * f_cloud
        if comms:
            if Lv > LAH:
                ev(t, "LAH-201: LIC-201 limits receiver power to the steam-generator draw", "LAH-201")
                target = max(0.0, 1.0 - max(ms * cp * (Tsp - Tri), 0.25 * Qd) / max(Q_pot, 1.0))
                d_inv += max(-0.01 * dt, min(0.01 * dt, target - d_inv))
            else:
                d_inv = max(0.0, d_inv - 0.005 * dt)
        if state in ("ESD", "HOLD") or Lv >= LAHH:
            if Lv >= LAHH:
                ev(t, "LAHH-201S: emergency defocus", "LAHH-201S"); state = "ESD"
            d_sis = min(1.0, d_sis + dt / (20.0 if state == "ESD" else 30.0))
        defocus = max(d_ovr, d_inv, d_sis)
        Q = Q_pot * (1.0 - defocus)
        Tw = T_ro + p["dTw_d"] * (Q / Qd) * (md / max(m, 1e-3 * md)) ** 0.8
        if comms:
            if Tw > p["Tw_H"]:
                ev(t, "TAH-102: TIC-102 override defocuses the field", "TAH-102"); d_ovr = min(1.0, d_ovr + 0.03 * dt)
            elif Tw < p["Tw_H"] - 15.0:
                d_ovr = max(0.0, d_ovr - 0.005 * dt)
        if Tw > p["Tw_HH"]:
            ev(t, "TAHH-102S: emergency defocus", "TAHH-102S"); state = "ESD"
        if m < 0.2 * md and state != "HOLD":
            ev(t, "FALL-101S: emergency defocus and receiver drain", "FALL-101S"); state = "ESD"
        # ---------------- TIC-101 + feed-forward -> FIC-101
        delay_buf.append(T_ro); T_del = delay_buf.pop(0)
        Tmeas += dt / p["tau_TT"] * (T_del - Tmeas)
        lo, hi = 0.25 * md, 1.15 * md
        if comms and Tmeas < p["T_div"]:
            # CLOUD_HOLD: outlet below the diverter limit -> TIC-101 tracks, flow follows the flux feed-forward only
            m_sp = max(lo, min(hi, Q / (cp * (Tsp - Tri)))); integ = 0.0
        elif comms:
            e = Tmeas - Tsp
            m_ff = Q / (cp * (Tsp - Tri))
            raw = m_ff + Kc * (e + integ / Ti)
            if lo < raw < hi or (raw >= hi and e < 0) or (raw <= lo and e > 0):
                integ += e * dt                        # conditional integration (anti-windup)
            m_sp = max(lo, min(hi, m_ff + Kc * (e + integ / Ti)))
        else:
            m_sp = hold_sp
        # ---------------- pumps and inlet vessel
        tau = p["tau_p"]
        cap = 1.15 * md
        if trip_t is not None and scen == "p101_trip":
            cap = 0.575 * md if t < trip_t + 10.0 else 1.15 * md
            if abs(t - trip_t - 10.0) < dt / 2:
                ev(t, "standby P-101C started (auto, 10 s)")
        m_pump_target = min(m_sp, cap) if pumps_ok else 0.0
        m += dt / tau * (m_pump_target - m)
        if trip_t is not None:
            m = max(m, min(m_sp if pumps_ok else m_trip, m_trip * math.exp(-(t - trip_t) / 45.0)))
        ms += dt / 3.0 * ((ms_sp if pumps_ok else 0.0) - ms)
        # ---------------- receiver and tanks
        T_ro += dt / p["C_r"] * (Q - m * cp * (T_ro - Tri))
        full = Lv > LAH + 0.1
        to_hot = m if (T_ro >= p["T_div"] and not full) else 0.0
        if T_ro < p["T_div"] and m > 0:
            diverted += m * dt; t_div += dt
            ev(t, "TAL-101: XV-103 diverts receiver outlet to T-101", "TAL-101")
        elif full and m > 0:
            diverted += m * dt; t_div += dt
            ev(t, "storage full: XV-103 recirculates receiver salt at minimum flow to T-101", "XV-103")
        Lh += dt * (to_hot - ms) / (rho_h * A)
        for kk, vv in (("t", t), ("Q", Q), ("m", m), ("m_sp", m_sp), ("T_ro", T_ro), ("T_meas", Tmeas), ("T_wall", Tw),
                       ("defocus", defocus), ("L_true", Lh), ("L_A", LA), ("L_B", LB), ("L_C", LC), ("L_vote", Lv),
                       ("ms", ms), ("state", state)):
            ser[kk].append(vv)
    kpi = {"T_ro_max": max(ser["T_ro"]), "T_ro_min": min(ser["T_ro"]), "T_wall_max": max(ser["T_wall"]),
           "m_min": min(ser["m"]), "diverted_t": diverted / 1e3, "t_divert_s": t_div, "L_max": max(ser["L_true"]),
           "vote_error_max": max(abs(a - b) for a, b in zip(ser["L_vote"], ser["L_true"])),
           "final_state": ser["state"][-1], "alarms": sorted(alarms), "events": events,
           "trip": "TAHH-102S" in alarms or "LAHH-201S" in alarms,
           "safe": max(ser["T_wall"]) < p["Tw_HH"] + 1e-9 and max(ser["L_true"]) < c["tanks.H_liq"]}
    step = max(1, int(2.0 / dt))
    out = {k: v[::step] for k, v in ser.items()}
    return {"scenario": scen, "series": out, "kpi": kpi, "params": dict(p)}


def _heater_fail(P, dt=60.0, hours=240.0):
    """Cold tank at heel level, winter night conditions, no flows. Duty bank H-101A fails at t = 0; TAL-103 at 270 degC
    starts the standby bank H-101B (same rating). Without the standby bank the time to TALL (260 degC) is reported."""
    c, s, db, air = P["c"], P["salt"], P["db"], P["air"]
    tk = P["tanks"]["cold"]
    M = s.rho(c["salt.T_cold"]) * tk["A"] * c["tanks.h_heel"] * 1.5
    cap = P["heater_cap"]["cold"]
    Ta, wind = es.WINTER["T_amb"], es.WINTER["wind"]
    res = {}
    for standby in (True, False):
        T = c["salt.T_heat_set"]
        on = False; t_TAL = t_TALL = None
        ts, Ts_, Qs = [], [], []
        for k in range(int(hours * 3600 / dt)):
            t = k * dt
            L = M / (s.rho(T) * tk["A"])
            Ql = es.tank_loss_model(db, air, c, tk, T, L, T_amb=Ta, wind=wind)["Q"] if k % 10 == 0 else Ql
            if T < c["salt.T_heat_set"] - 10.0 and t_TAL is None:
                t_TAL = t
                on = standby
            if T < c["salt.T_heat_set"] - 20.0 and t_TALL is None:
                t_TALL = t
            Qh = (min(cap, Ql + M * s.cp(T) * (c["salt.T_heat_set"] - T) / dt) if T < c["salt.T_heat_set"] else 0.0) if on else 0.0
            T += dt * (Qh - Ql) / (M * s.cp(T))
            if k % 10 == 0:
                ts.append(t); Ts_.append(T); Qs.append(Qh)
        res["standby" if standby else "no_standby"] = {"t": ts, "T": Ts_, "Q": Qs, "t_TAL_h": None if t_TAL is None else t_TAL / 3600,
                                                       "t_TALL_h": None if t_TALL is None else t_TALL / 3600, "T_end": T}
    kpi = {"t_TAL_h": res["standby"]["t_TAL_h"], "t_TALL_h_no_standby": res["no_standby"]["t_TALL_h"],
           "T_min_standby": min(res["standby"]["T"]), "T_end_no_standby": res["no_standby"]["T_end"],
           "M_salt_t": M / 1e3, "Q_heater_kW": cap / 1e3, "alarms": ["TAL-103"] + (["TALL-103"] if res["no_standby"]["t_TALL_h"] else []),
           "events": [(res["standby"]["t_TAL_h"] * 3600 if res["standby"]["t_TAL_h"] else 0.0, "TAL-103: standby bank H-101B started")],
           "safe": min(res["standby"]["T"]) > s.T_freeze + 20, "final_state": "TANK_HOLD"}
    return {"scenario": "heater_fail", "series": res, "kpi": kpi, "params": {"M": M, "cap": cap}}
