"""Control philosophy, registers, state sequence and disturbance simulation (statement Section 20 module control_logic).

Basic process control (BPCS, DCS) and the safety instrumented system (SIS) are kept separate: SIS trips use their own
transmitters (suffix C / S) and final elements (XV, EDV). No SIL is assigned: SIL targets need a formal HAZOP and
LOPA, which this preliminary study does not include (statement Section 14).

The dynamic model is a lumped screening model built around the converged steady state:
  loop gas inventory   dN/dt = F_fresh - C(P, T) - F_purge(valve, P)          P = N R T_loop / V_loop
  consumption          C = C0 (P/P0)^2 exp[-E/R (1/T - 1/T0)] x run            (gas moles reacted + condensed)
  catalyst bed         C_bed dT/dt = Q0 C/C0 - UA (T - T_steam)
  steam drum           T_steam follows the drum pressure set by TIC-201 (cascade on PIC-401), tau = 60 s
  drum level           dL/dt = (m_bfw - m_steam - m_bd) / (rho A)  with LIC-401 on the BFW valve
It is not a validated dynamic model: it shows controller and trip logic responses, not exact transients.
"""
import math

import numpy as np

R = 8.314462618

# ------------------------------------------------------------------------------------------ registers
LOOPS = [
    # id, PV/sensor, MV/final element, controller, SP/range, alarm limits, interlock, failure position, operator action
    ("FIC-101", "CO2 feed flow / Coriolis FT-101", "K-101 suction throttle + recycle (FV-101)", "PI, ratio slave of FFIC-102",
     "%.0f kg/h (40-110 %%)", "FAL 30 %", "XV-101 closes on ESD-1", "FV fail closed (FC)", "check capture-plant supply; turndown"),
    ("FFIC-102", "H2/CO2 fresh ratio (FT-101, FT-102)", "FIC-101 set point", "ratio, trim by AIC-201",
     "3.00 mol/mol (2.9-3.1)", "ratio dev. +/-0.1", "-", "hold last output", "check analyser AI-201"),
    ("FIC-102", "H2 flow / thermal mass FT-102", "electrolyser current set point (H2 production)", "PI, master: production SP",
     "%.0f kg/h", "FAL 40 %", "XV-102 closes on ESD-1", "electrolyser to standby", "follow renewable power forecast"),
    ("PIC-201", "Loop pressure, 2oo3 median of PT-201A/B/C", "Purge valve PV-201 to thermal oxidiser", "PI",
     "%.1f bar(a) (60-80)", "PAH 78 / PAL 65 bar", "PAHH-201S 82 bar -> ESD-1 (separate PT)", "PV fail closed",
     "if PAL: reduce K-201 speed (turndown mode); if PAH: override cuts fresh feed to 50 %"),
    ("AIC-201", "N2 + CO in loop gas / online GC AI-201", "PIC-201 bias / H2 ratio trim", "PI (slow, 10 min)",
     "N2 <= 5 mol%%", "AH 6 mol%%", "-", "hold", "grab sample, check CO2 purity"),
    ("TIC-201", "Reactor bed temperature (median of 6 multipoint TEs)", "PIC-401 set point (drum pressure)", "PID cascade master",
     "%.1f degC (220-265)", "TAH 262 / TAL 225 degC", "TAHH-201S 270 degC -> ESD-1", "PIC-401 holds last SP",
     "reduce feed if TAH persists"),
    ("PIC-401", "Steam drum pressure PT-401", "MP steam valve PV-401 to header", "PI cascade slave",
     "%.1f bar(a)", "PAH 36 bar", "PSV-401 (mechanical)", "PV fail open (FO: keeps cooling)", "check header"),
    ("LIC-401", "Steam drum level LT-401 (3-element: + FT-401 steam, FT-402 BFW)", "BFW valve LV-401", "PI + feed-forward",
     "50 %% (30-70)", "LAL 30 / LAH 75 %%", "LALL-401S 15 %% -> ESD-1", "LV fail open (FO)", "start standby BFW pump P-401B"),
    ("TIC-202", "Separator inlet T TT-202", "CW valve on E-202 (TV-202)", "PI", "40 degC", "TAH 50 degC",
     "-", "TV fail open (FO)", "check CW header"),
    ("LIC-201", "V-201 level LT-201 (guided-wave radar)", "Crude let-down valve LV-201", "PI", "50 %% (20-80)",
     "LAH 80 / LAL 20 %%", "LALL-201S 10 %% closes XV-201 (gas blow-by to V-202); LAHH-201S 90 %% -> ESD-1",
     "LV fail closed", "check E-202 / let-down"),
    ("LIC-202", "V-202 level LT-202", "Column feed valve LV-202", "PI (averaging)", "50 %%", "LAH 85 / LAL 15 %%",
     "-", "LV fail closed", "-"),
    ("PIC-202", "V-202 pressure PT-202", "Off-gas valve PV-202 to oxidiser", "PI", "1.5 bar(a)", "PAH 2.5 bar", "PSV-202",
     "PV fail open", "-"),
    ("PIC-301", "Column top pressure PT-301", "CW to E-302 / vent valve (split range)", "PI split range", "1.2 bar(a)",
     "PAH 1.6 bar", "PAHH-301 cuts reboiler steam (XV-303)", "CW valve FO", "-"),
    ("TIC-301", "Tray temperature TT-301 (sensitive tray)", "LP steam to E-303 (FV-303 cascade)", "PID cascade",
     "%.1f degC", "TAH/TAL +/-3 K", "-", "FV-303 fail closed", "check AI-301"),
    ("FIC-302", "Reflux flow FT-302", "Reflux valve FV-302", "PI (ratio to feed)", "R = %.2f", "FAL", "-",
     "FV fail open", "-"),
    ("LIC-301", "Reflux drum level", "Product valve LV-301", "PI", "50 %%", "LAH/LAL", "-", "LV fail closed", "-"),
    ("LIC-302", "Column sump level", "Bottoms valve LV-302", "PI", "50 %%", "LAH/LAL", "LALL trips P-303", "LV fail closed", "-"),
    ("AIC-301", "Water in product AI-301 (online Karl Fischer / NIR)", "TIC-301 SP trim; XV-304 divert to off-spec TK-302",
     "PI + logic", "<= 0.10 wt%% (spec AA)", "AH 0.08 wt%%; AHH 0.10 wt%% 5 min", "divert product to TK-302",
     "divert valve fail to off-spec", "check reboiler steam"),
    ("XIC-101", "Electrolyser H2 O2-content AI-102, stack current, cell voltage", "Electrolyser rectifier", "vendor PLC",
     "O2 in H2 < 0.4 %%", "AH 1 %%", "AHH 2 %% (25 %% of LEL O2 in H2) -> electrolyser trip + XV-102", "trip", "vendor procedure"),
    ("UIC-K201", "K-201 anti-surge (FT-K201, PT, TT)", "anti-surge recycle valve", "anti-surge controller", "surge margin 10 %%",
     "surge alarm", "trip on vibration VAHH / bearing TAHH", "recycle valve FO", "-"),
    ("ESD-1", "Independent SIS transmitters (PAHH-201S, TAHH-201S, LALL-401S, LAHH-201S, gas detectors GD)",
     "XV-101, XV-102 feed isolation; K-101/K-102/K-201 trip; EDV-201 depressurise to flare", "SIS logic solver (separate from DCS)",
     "-", "cause-and-effect matrix", "trip to safe state; manual reset only", "XV/EDV: XV fail closed, EDV fail open", "follow ESD restart procedure"),
]

ALARMS = [
    # tag, priority, limit, deadband, delay, cause, consequence, action
    ("PAH-201", "Medium", "78 bar(a)", "0.5 bar", "10 s", "purge valve stuck / inerts build-up", "approaches relief set", "open purge bypass; check AI-201"),
    ("PAL-201", "Medium", "65 bar(a)", "0.5 bar", "30 s", "H2 supply dip; leak", "lower conversion, surge risk", "turndown mode"),
    ("PAHH-201S", "Trip (SIS)", "82 bar(a)", "-", "2 s, 2oo3", "PIC failure; blocked purge", "overpressure", "ESD-1 automatic"),
    ("TAH-201", "High", "262 degC", "1 K", "10 s", "loss of drum pressure control; high feed", "catalyst sintering", "lower drum SP; cut feed 10 %"),
    ("TAHH-201S", "Trip (SIS)", "270 degC", "-", "2 s, 2oo3", "cooling loss; runaway", "catalyst damage, tube overheat", "ESD-1 automatic"),
    ("TAL-201", "Low", "225 degC", "1 K", "60 s", "drum pressure too low", "low conversion; wax / condensation", "raise drum SP"),
    ("LAL-401", "High", "30 %", "2 %", "5 s", "BFW pump trip", "drum dry-out, loss of reactor cooling", "start P-401B"),
    ("LALL-401S", "Trip (SIS)", "15 %", "-", "2 s", "BFW loss not recovered", "tube overheat", "ESD-1 automatic"),
    ("LAH-201", "Medium", "80 %", "2 %", "10 s", "let-down valve fault", "liquid carry-over to K-201", "check LV-201"),
    ("LAHH-201S", "Trip (SIS)", "90 %", "-", "2 s", "LV-201 stuck closed", "liquid slug into compressor", "ESD-1, trip K-201"),
    ("LALL-201S", "Trip (SIS)", "10 %", "-", "2 s", "LV-201 stuck open", "HP gas blow-by into V-202", "close XV-201"),
    ("AH-201", "Low", "N2 6 mol%", "0.5 mol%", "10 min", "CO2 purity drift", "pressure creep, lower rate", "raise purge"),
    ("AH-301", "Medium", "0.08 wt% water", "0.01 wt%", "2 min", "reboiler steam low; feed upset", "off-spec risk", "raise TIC-301 SP"),
    ("AHH-301", "High", "0.10 wt% water", "-", "5 min", "column upset", "off-spec product", "divert to TK-302 (auto)"),
    ("PDAH-201", "Low", "PT-201A/B/C spread 2 bar", "0.5 bar", "30 s", "transmitter failure / impulse-line block", "loss of redundancy", "maintenance work order"),
    ("GAH-xxx", "High", "20 % LEL (H2, methanol); CO 25 ppm", "-", "3 s, 1oo2", "leak", "fire / toxic exposure", "evacuate area; ESD-1 at 40 % LEL"),
    ("XA-COMM", "High", "DCS-SIS / DCS-PLC link watchdog 10 s", "-", "10 s", "network failure", "loss of view/control", "plant to HOLD; SIS stays independent"),
]

CAUSE_EFFECT = {
    # cause -> effects (X = action)
    "PAHH-201S loop pressure 82 bar": ["XV-101 close", "XV-102 close", "K-101 trip", "K-102 trip", "EDV-201 open"],
    "TAHH-201S bed 270 degC": ["XV-101 close", "XV-102 close", "K-101 trip", "K-102 trip", "K-201 trip", "EDV-201 open"],
    "LALL-401S drum level 15 %": ["XV-101 close", "XV-102 close", "K-101 trip", "K-102 trip", "K-201 trip", "EDV-201 open"],
    "LAHH-201S V-201 level 90 %": ["XV-101 close", "XV-102 close", "K-201 trip"],
    "GAHH 40 % LEL (2oo3 detectors)": ["XV-101 close", "XV-102 close", "K-101 trip", "K-102 trip", "K-201 trip", "EDV-201 open", "electrolyser trip"],
    "AHH-102 O2 in H2 2 %": ["electrolyser trip", "XV-102 close"],
    "Manual ESD push button": ["XV-101 close", "XV-102 close", "K-101 trip", "K-102 trip", "K-201 trip", "EDV-201 open", "electrolyser trip"],
}
EFFECTS = ["XV-101 close", "XV-102 close", "K-101 trip", "K-102 trip", "K-201 trip", "EDV-201 open", "electrolyser trip"]


def loop_register(c, eb):
    S = eb["streams"]
    co2 = S["S1"]["m"] * 3600; h2 = S["S3"]["m"] * 3600
    vals = {"FIC-101": co2, "FIC-102": h2, "PIC-201": c["loop.P"] / 1e5, "TIC-201": c["loop.T_R"] - 273.15,
            "PIC-401": eb["steam"]["P_mp"] / 1e5, "TIC-301": 0.5 * (eb["streams"]["S18"]["T"] + eb["streams"]["S20"]["T"]) - 273.15,
            "FIC-302": None}
    rows = []
    for r in LOOPS:
        sp = r[4]
        if "%" in sp and r[0] in vals and vals[r[0]] is not None:
            try:
                sp = sp % vals[r[0]]
            except TypeError:
                pass
        sp = sp.replace("%%", "%")
        rows.append([r[0], r[1], r[2], r[3], sp, r[5].replace("%%", "%"), r[6].replace("%%", "%"), r[7], r[8]])
    return rows


# ------------------------------------------------------------------------------------------ state sequence
STATES = ["IDLE", "N2_PURGE", "PRESSURISE", "HEAT_UP", "FEED_IN", "RAMP_UP", "NORMAL", "TURNDOWN",
          "HOLD", "SHUTDOWN", "ESD", "MAINTENANCE"]
SEQUENCE = [
    # state, actions, permissive to enter, transition (complete when), timeout, abort ->
    ("IDLE", "loop isolated, N2 blanket 2 bar, SIS healthy", "SIS reset; operator start", "start command", "-", "-"),
    ("N2_PURGE", "pressure-purge loop with N2 (3 cycles to 5 bar)", "IDLE; N2 supply > 8 bar", "O2 < 0.5 mol% (AI-203)", "4 h", "MAINTENANCE"),
    ("PRESSURISE", "admit H2 to 20 bar; leak test 30 min", "O2 < 0.5 %; PT-201 2oo3 healthy", "dP < 0.2 bar in 30 min", "2 h", "SHUTDOWN"),
    ("HEAT_UP", "start K-201; MP steam into drum; heat bed at <= 25 K/h", "K-201 permissives; drum level 50 %", "bed T >= 210 degC", "12 h", "SHUTDOWN"),
    ("FEED_IN", "open XV-101/102; fresh feed 30 % at ratio 3.0", "bed T 210-235 degC; LIC-201/202 auto; T-301 at total reflux", "P loop rising, bed dT < 15 K", "1 h", "ESD"),
    ("RAMP_UP", "raise feed 10 %/15 min and loop P to SP", "no active high alarms", "feed >= 100 % and P at SP", "4 h", "TURNDOWN"),
    ("NORMAL", "all loops in cascade/auto; AIC-301 product to rundown", "-", "-", "-", "HOLD / ESD"),
    ("TURNDOWN", "feed >= 40 %; K-201 anti-surge recycle; column reflux raised for V >= 50 %", "operator or H2 supply < 70 %", "H2 supply restored", "-", "HOLD"),
    ("HOLD", "hot standby: feeds closed, K-201 circulating H2, bed held at 220 degC by steam", "feed loss or comms loss", "feed available and operator restart", "24 h", "SHUTDOWN"),
    ("SHUTDOWN", "ramp feed down, stop CO2 first, circulate H2 1 h, cool 25 K/h, depressurise to flare", "operator", "P < 2 bar and bed < 60 degC", "24 h", "ESD"),
    ("ESD", "SIS trip: XV-101/102 closed, compressors tripped, EDV-201 depressurise", "any SIS cause", "manual reset after cause cleared", "-", "-"),
    ("MAINTENANCE", "isolated (spades), N2 purged, LOTO, permit to work", "loop < 0.5 bar, bed < 50 degC, HC < 10 % LEL", "permit closed", "-", "-"),
]

TRANSITIONS = {
    ("IDLE", "start"): "N2_PURGE",
    ("N2_PURGE", "o2_ok"): "PRESSURISE",
    ("PRESSURISE", "leak_ok"): "HEAT_UP",
    ("HEAT_UP", "bed_hot"): "FEED_IN",
    ("FEED_IN", "stable"): "RAMP_UP",
    ("RAMP_UP", "at_rate"): "NORMAL",
    ("NORMAL", "h2_low"): "TURNDOWN",
    ("TURNDOWN", "h2_ok"): "RAMP_UP",
    ("NORMAL", "feed_loss"): "HOLD",
    ("TURNDOWN", "feed_loss"): "HOLD",
    ("NORMAL", "comms_loss"): "HOLD",
    ("TURNDOWN", "comms_loss"): "HOLD",
    ("HOLD", "restart"): "FEED_IN",
    ("HOLD", "stop"): "SHUTDOWN",
    ("NORMAL", "stop"): "SHUTDOWN",
    ("SHUTDOWN", "cold"): "IDLE",
    ("IDLE", "maintain"): "MAINTENANCE",
    ("MAINTENANCE", "permit_closed"): "IDLE",
}
PERMISSIVES = {
    "PRESSURISE": lambda p: p.get("O2", 1.0) < 0.005,
    "FEED_IN": lambda p: 483.15 <= p.get("T_bed", 0) <= 508.15 and p.get("col_ready", False),
    "MAINTENANCE": lambda p: p.get("P", 1e9) < 0.5e5 and p.get("T_bed", 999) < 323.15,
}


class Sequencer:
    """State machine with permissives, timeouts, ESD from any state and manual reset."""

    def __init__(self):
        self.state = "IDLE"; self.log = []; self.t = 0.0; self.t_enter = 0.0

    def _go(self, new, why):
        self.log.append((self.t, self.state, new, why)); self.state = new; self.t_enter = self.t

    def event(self, ev, t, plant=None, timeout=None):
        self.t = t; plant = plant or {}
        if ev == "esd":
            if self.state != "ESD":
                self._go("ESD", "SIS trip")
            return True
        if ev == "reset":
            if self.state == "ESD" and plant.get("cause_cleared", False):
                self._go("IDLE", "manual reset, cause cleared")
                return True
            self.log.append((t, self.state, self.state, "reset refused (cause active)"))
            return False
        if timeout is not None and t - self.t_enter > timeout:
            abort = {s[0]: s[5] for s in SEQUENCE}[self.state]
            self._go(abort.split(" /")[0], "timeout in %s" % self.state)
            return False
        key = (self.state, ev)
        if key not in TRANSITIONS:
            self.log.append((t, self.state, self.state, "event '%s' ignored" % ev))
            return False
        nxt = TRANSITIONS[key]
        perm = PERMISSIVES.get(nxt)
        if perm is not None and not perm(plant):
            self.log.append((t, self.state, self.state, "permissive for %s not met" % nxt))
            return False
        self._go(nxt, ev)
        return True


def startup_sequence():
    """Nominal cold start-up plus a blocked transition and a comms-loss HOLD (for the tests and the report)."""
    s = Sequencer()
    steps = [("start", 0, {}), ("o2_ok", 3.0, {"O2": 0.02}), ("o2_ok", 3.5, {"O2": 0.003}), ("leak_ok", 5.0, {}),
             ("bed_hot", 13.0, {"T_bed": 470.0, "col_ready": True}), ("bed_hot", 15.0, {"T_bed": 488.0, "col_ready": True}),
             ("stable", 15.8, {}), ("at_rate", 19.0, {}), ("h2_low", 30.0, {}), ("h2_ok", 31.0, {}), ("at_rate", 32.0, {}),
             ("comms_loss", 40.0, {}), ("restart", 40.5, {"T_bed": 470.0}), ("restart", 41.0, {"T_bed": 493.0, "col_ready": True}),
             ("stable", 41.5, {}), ("at_rate", 42.0, {}),
             ("esd", 50.0, {}), ("reset", 50.2, {"cause_cleared": False}), ("reset", 51.0, {"cause_cleared": True})]
    for ev, t, p in steps:
        s.event(ev, t, p)
    return s.log


# ------------------------------------------------------------------------------------------ dynamic simulation
class PI:
    def __init__(self, kc, ti, lo, hi, out0, direct=False):
        self.kc, self.ti, self.lo, self.hi = kc, ti, lo, hi
        self.i = out0; self.direct = direct

    def step(self, sp, pv, dt):
        e = (pv - sp) if self.direct else (sp - pv)
        u = self.kc * e + self.i
        if self.lo < u < self.hi:
            self.i += self.kc * e * dt / self.ti
        return min(max(u, self.lo), self.hi)


def base_params(c, eb, sz):
    S = eb["streams"]; st = eb["steam"]
    F0 = S["S2"]["N"] + S["S4"]["N"]
    purge0 = S["S12"]["N"]
    C0 = F0 - purge0
    V_loop = 60.0                                     # m3 gas volume of the loop (ASSUMED: reactor void + vessels + piping)
    T_loop = 400.0                                    # K mean gas temperature (ASSUMED)
    P0 = c["loop.P"]
    N0 = P0 * V_loop / (R * T_loop)
    m_cat = sz["reactor"]["m_cat"]
    C_bed = m_cat * 900.0 + 30000.0 * 500.0           # J/K catalyst (0.9 kJ/kg K) + 30 t steel (ASSUMED)
    Q0 = -eb["Q_R"]
    UA = Q0 / (c["loop.T_R"] - st["T_mp"])
    m_st0 = st["m_mp"]; m_bd0 = st["m_bd"]
    A_drum = sz["D-401"]["D"] * sz["D-401"]["L"]       # m2 free surface (horizontal drum, at half level)
    return {"F0": F0, "purge0": purge0, "C0": C0, "V": V_loop, "T_loop": T_loop, "P0": P0, "N0": N0, "C_bed": C_bed,
            "Q0": Q0, "UA": UA, "T0": c["loop.T_R"], "Ts0": st["T_mp"], "m_st0": m_st0, "m_bd0": m_bd0, "dh_steam": st["q_per"] / 0.01801528,
            "A_drum": A_drum, "D_drum": sz["D-401"]["D"], "rho_w": 813.0, "E": 30000.0, "prod0": S["S18"]["m"]}


def simulate(c, eb, sz, scenario, t_end=3 * 3600.0, dt=1.0):
    """Scenarios: 'h2_dip' (H2 to 60 % for 40 min), 'pt_fail' (PT-201A fails high, single transmitter),
    'pt_fail_2oo3' (same with median select), 'bfw_loss' (BFW pump trip, standby fails -> ESD),
    'offspec' (LP steam to reboiler drops to 85 % for 30 min -> divert), 'pv401_fail' (drum pressure valve PV-401
    fails open for 15 min: actuator failure), 'comms_loss' (DCS network lost for 10 min: field controllers hold their
    last output, watchdog puts the sequence in HOLD, operator restart after the link returns)."""
    p = base_params(c, eb, sz)
    N, T, Ts, L = p["N0"], p["T0"], p["Ts0"], 50.0
    P = p["P0"]
    pic = PI(-0.02 / 1e5, 600.0, 0.0, 1.0, 0.2, direct=False)       # purge valve 0..1 (0.2 = normal; sized 5x)
    tic = PI(0.8, 300.0, p["Ts0"] - 40.0, p["Ts0"] + 15.0, p["Ts0"])  # steam saturation set point (K)
    lic = PI(0.04, 300.0, 0.0, 3.0, 1.0)                           # BFW valve, fraction of normal flow
    feed = 1.0; run = 1.0; esd = False; esd_t = None; divert = False
    u_pic, Ts_sp, lic_out = 0.2, p["Ts0"], 1.0                     # last controller outputs (held on comms loss)
    override = False
    w_water = 0.06                                                 # wt% water in product (normal)
    log = {k: [] for k in ("t", "P", "P_meas", "T", "Ts", "L", "feed", "purge", "prod", "w_water", "divert", "esd", "state")}
    alarms = []; active = set()
    state = "NORMAL"
    K_purge = p["purge0"] / (0.2 * p["P0"])

    def alarm(tag, on, t):
        if on and tag not in active:
            active.add(tag); alarms.append((t, tag, "ACTIVE"))
        elif not on and tag in active:
            active.discard(tag); alarms.append((t, tag, "CLEARED"))
    nstep = int(t_end / dt)
    for k in range(nstep + 1):
        t = k * dt
        # ----- disturbances
        h2_avail = 1.0
        if scenario == "h2_dip" and 1800 <= t < 1800 + 2400:
            h2_avail = 0.6
        bfw_ok = not (scenario == "bfw_loss" and t >= 1800)
        steam_reb = 0.85 if (scenario == "offspec" and 1800 <= t < 3600) else 1.0
        comms_ok = not (scenario == "comms_loss" and 1800 <= t < 2400)
        pv_failed = scenario == "pv401_fail" and 1800 <= t < 2700        # operator closes the block valve after 15 min
        # ----- measurements
        PA = P
        if scenario in ("pt_fail", "pt_fail_2oo3") and t >= 1800:
            PA = 100e5 if scenario == "pt_fail" else P   # failed-high transmitter A
        if scenario == "pt_fail_2oo3" and t >= 1800:
            readings = [100e5, P + 0.05e5, P - 0.05e5]               # A failed high, B and C healthy
            P_meas = sorted(readings)[1]
            alarm("PDAH-201", True, t)
        else:
            P_meas = PA
        # ----- BPCS
        target = 1.0 if state in ("NORMAL", "TURNDOWN", "RAMP_UP") else 0.0
        if P > 78e5:
            override = True                               # PIC-201 high-pressure override on the fresh feed (latched)
        elif P < 76e5:
            override = False
        if override:
            target = min(target, 0.5)
        if esd:
            feed += -feed * dt / 5.0
        elif state == "RAMP_UP":
            feed = min(feed + 0.10 / 900.0 * dt, min(target, h2_avail))      # 10 % per 15 min (sequence table)
        else:
            feed += (min(target, h2_avail) - feed) * dt / (60.0 if target > 0 else 20.0)
        feed = max(feed, 0.0)
        if comms_ok:                                   # controllers in the DCS; on comms loss the I/O holds last output
            u_pic = pic.step(p["P0"], P_meas, dt)
            Ts_sp = tic.step(p["T0"], T, dt); lic_out = lic.step(50.0, L, dt)
        u_purge = u_pic if not esd else 1.0
        if state == "HOLD" and not esd:
            u_purge = 0.0                                # HOLD: feeds and purge closed, loop circulating
        if pv_failed:
            Ts_sp = p["Ts0"] - 40.0                       # PV-401 wide open: drum pressure falls to the LP header limit
        Ts += (Ts_sp - Ts) * dt / 60.0
        bfw = lic_out if bfw_ok else 0.0
        # ----- process
        F = p["F0"] * feed
        if esd:
            run = max(run - dt / 60.0, 0.0)
        C = p["C0"] * (P / p["P0"]) ** 2 * math.exp(-p["E"] / R * (1 / T - 1 / p["T0"])) * run
        # EDV-201 sized to halve the loop pressure in about 15 min (API 521 guidance), tau = 1300 s
        purge = K_purge * u_purge * P if not esd else (N / 1300.0 if P > 2e5 else 0.0)
        N += (F - C - purge) * dt
        N = max(N, 1.0)
        P = N * R * p["T_loop"] / p["V"]
        Q = p["Q0"] * C / p["C0"]
        T += (Q - p["UA"] * (T - Ts)) / p["C_bed"] * dt
        m_steam = max(p["UA"] * (T - Ts) / p["dh_steam"], 0.0)
        m_in = bfw * (p["m_st0"] + p["m_bd0"]) if bfw_ok else 0.0
        m_bd = 0.0 if esd else p["m_bd0"]                          # ESD closes the continuous blowdown
        L += (m_in - m_steam - m_bd) / (p["rho_w"] * p["A_drum"]) * 100.0 / p["D_drum"] * dt
        L = min(max(L, 0.0), 100.0)
        prod = p["prod0"] * C / p["C0"]
        # product quality (first-order, 10 min) - screening sensitivity: -15 % boil-up -> 0.14 wt% water
        w_target = 0.06 * math.exp(5.0 * (1.0 - steam_reb) / 0.85)
        w_water += (w_target - w_water) * dt / 600.0
        # ----- alarms and SIS (independent transmitters see the true value)
        alarm("PAH-201", P > 78e5, t); alarm("PAL-201", P < 65e5, t)
        alarm("TAH-201", T > 262 + 273.15, t); alarm("LAL-401", L < 30, t)
        alarm("AH-301", w_water > 0.08, t); alarm("FAH-201", purge > 2.0 * p["purge0"], t)
        alarm("TAL-201", T < 225 + 273.15, t)
        if scenario == "comms_loss":
            alarm("XA-COMM", (not comms_ok) and t >= 1810, t)
            if not comms_ok and t >= 1810 and state in ("NORMAL", "TURNDOWN", "RAMP_UP") and not esd:
                state = "HOLD"; alarms.append((t, "SEQ", "NORMAL -> HOLD (XA-COMM watchdog 10 s)"))
            if comms_ok and state == "HOLD" and t >= 2700 and not esd:
                state = "RAMP_UP"; alarms.append((t, "SEQ", "HOLD -> FEED_IN -> RAMP_UP (operator restart, link healthy)"))
        if state == "RAMP_UP" and feed >= 0.999 and abs(P - p["P0"]) < 2e5:
            state = "NORMAL"; alarms.append((t, "SEQ", "RAMP_UP -> NORMAL"))
        if not esd and (P > 82e5 or T > 270 + 273.15 or L < 15):
            esd = True; esd_t = t; state = "ESD"
            alarms.append((t, "ESD-1", "TRIP: " + ("PAHH-201S" if P > 82e5 else "TAHH-201S" if T > 543.15 else "LALL-401S")))
        if P < 65e5 and state == "NORMAL" and not esd:
            state = "TURNDOWN"; alarms.append((t, "SEQ", "NORMAL -> TURNDOWN (PAL-201)"))
        if state == "TURNDOWN" and P > 70e5 and h2_avail >= 1.0:
            state = "NORMAL"; alarms.append((t, "SEQ", "TURNDOWN -> NORMAL"))
        if w_water > 0.10 and not divert:
            divert = True; alarms.append((t, "XV-304", "product diverted to off-spec tank TK-302"))
        if divert and w_water < 0.08:
            divert = False; alarms.append((t, "XV-304", "product back to rundown"))
        if k % 10 == 0:
            for key, val in (("t", t), ("P", P), ("P_meas", P_meas), ("T", T), ("Ts", Ts), ("L", L), ("feed", feed),
                             ("purge", purge), ("prod", prod), ("w_water", w_water), ("divert", divert), ("esd", esd),
                             ("state", state)):
                log[key].append(val)
    for key in log:
        if key != "state":
            log[key] = np.array(log[key], dtype=float)
    offspec_kg = float(np.sum(np.where(log["divert"] > 0.5, log["prod"], 0.0)) * 10 * dt)
    return {"scenario": scenario, "log": log, "alarms": alarms, "esd": esd, "esd_t": esd_t,
            "P_min": float(log["P"].min()), "P_max": float(log["P"].max()), "T_max": float(log["T"].max()),
            "L_min": float(log["L"].min()), "offspec_kg": offspec_kg,
            "lost_production_t": float(np.sum(p["prod0"] - log["prod"]) * 10 * dt / 1000.0), "params": p}


SCENARIOS = [("h2_dip", "Renewable H2 supply dip to 60 % for 40 min (utility loss)"),
             ("pt_fail", "Loop PT fails high, single transmitter (sensor failure)"),
             ("pt_fail_2oo3", "Loop PT fails high, 2oo3 median select (sensor failure)"),
             ("bfw_loss", "Boiler feed water loss, standby pump fails (utility loss -> ESD)"),
             ("offspec", "LP steam to reboiler drops to 85 % for 30 min (off-spec)"),
             ("pv401_fail", "Drum pressure valve PV-401 fails open for 15 min (actuator failure)"),
             ("comms_loss", "DCS network lost for 10 min: outputs held, sequence to HOLD (comms loss)")]
