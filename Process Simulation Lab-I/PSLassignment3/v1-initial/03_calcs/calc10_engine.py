"""CALC-10 engine — stream tables and cycle balances (mass, energy, entropy, exergy).

Model (documented in CALC-10_Balances.md §2):
  * Daily cycle (t = 0 at 06:00): D1 discharge 2 h | C charge 7 h | H1 hold 1 h | D2 discharge 6 h | H2 hold 8 h.
  * Storage = two well-mixed zones (hot, cold) per configuration; the gas phase is part of the hot zone
    (base, Alt-1) or of TK-302 at 150 C (Alt-2). Rigid vessel at constant gas pressure.
  * Explicit time stepping dt = 60 s; zone temperatures from the enthalpy balance (exact energy update);
    entropy and exergy from states, with a constructive S_gen by source as an independent check.
  * Cyclic steady state found by fixed-point iteration on the charge flow (periodicity of the hot-zone
    inventory) and repeated cycles until |dT| < 1e-4 K and |dM|/M < 1e-7.
Inputs: CALC-07/08/09 results, Line_List.csv, calc08 surface/foundation functions, calc10_props.
"""
import json, math, csv, copy, sys
import numpy as np
import CoolProp.CoolProp as CP
from scipy.optimize import brentq
from calc10_props import (T0, P0, RU, WaterP, SatVap, OIL, rho_oil, pv_oil, M_T66, DHVAP_T66, QTZ, CONC,
                          STEEL, Composite, N2, H_W0, S_W0, H_N2_0, S_N2_0)

R = "/home/claude/ENERGY025/03_calcs"
C7 = json.load(open(f"{R}/CALC-07_results.json"))
C8 = json.load(open(f"{R}/CALC-08_results.json"))
C9 = json.load(open(f"{R}/CALC-09_results.json"))
C11PU = json.load(open(f"{R}/CALC-11_results.json"))["pump_update"]   # P16 INC-01: P-201 Δp with computed HX-D ΔP (CALC-11 §3) replaces the A-088 0.5 bar allowance
src = open(f"{R}/calc08_engine.py").read()
NS = {}; exec(compile(src[:src.index("out = []; res = {}")], "calc08_defs", "exec"), NS)
surface, foundation, CASES8, WIND = NS["surface"], NS["foundation"], NS["CASES"], NS["WIND"]

HR = 3600.0
SCHED = [("D1", 0, 2, "dis"), ("C", 2, 9, "ch"), ("H1", 9, 10, "hold"), ("D2", 10, 16, "dis"), ("H2", 16, 24, "hold")]
IDLE = {"dis": {"D1": 8.0, "D2": 8.0}, "ch": {"C": 17.0}}           # idle hours before each flow period
OD = {"2": 0.0603, "3": 0.0889, "4": 0.1143, "5": 0.1413}         # ASME B36.10 OD (CALC-08/09, VERIFY)

# ---------------------------------------------------------------- common assumptions (A-103 … A-114)
A = dict(
    Q_user=2.0e6,            # DBP-03
    T301=413.15, T302=453.15,  # DBP-11 / CALC-07 common basis (140/180 C)
    p_u=15.0e5, dp_u=0.30e5,   # A-103 user-side HTHW pressure and HX-D user-side dP
    Q_shell={"Base": 2.0e3, "Alt-1": 3.0e3, "Alt-2": 3.0e3},   # A-104 HX-D casing loss during discharge
    eta_p=0.60, eta_m=0.90, eta_vfd=0.95,                      # A-097/A-101 (P09)
    T_mu=298.15,              # A-110 make-up temperature
    water_sample_kg=10.0,     # A-111 base sampling drain per cycle
    oil_degr_frac_yr=0.01,    # A-111 oil degradation make-up 1 %/yr of inventory
    cycles_yr=300,            # DBP-17
    f_mix=1.0,                # A-113 fraction of transition zone fully mixed per cycle (EQ-E05 add-on)
)
F_USE = {"Base": 0.90, "Alt-1": 0.69, "Alt-2": 0.75}               # A-051 / SRC-06 / A-068

def lines_of(cn):
    out = []
    for r in csv.DictReader(open(f"{R}/Line_List.csv")):
        if r["Case"] != cn or r["Line tag"] == "R-401": continue
        sh = float(r["Flow share"]); n = round(1 / sh) if sh < 1 else 1
        out.append(dict(tag=r["Line tag"], nps=r["NPS (Sch 40)"], ID=float(r["ID mm"]) / 1e3,
                        L=float(r["Length m"]), n=n, T=float(r["T_nom °C"]) + 273.15))
    return out

# ================================================================ heat-loss tables (calc08 surface model)
class LossModel:
    def __init__(self, cn, Ta, t_ins, t_pipe=0.075):
        self.cn, self.Ta = cn, Ta
        c = CASES8[cn]; self.N = c["N"]; self.ftb = c["ftb"]
        self.grid = np.arange(60.0, 330.1, 2.0)
        self.rows = {}
        for s in c["surf"]:
            self.rows[s["name"]] = np.array([surface(T, Ta - 273.15, s, t_ins, WIND)["Q"] for T in self.grid])
        self.fnd = None
        if c["found"]:
            self.fnd = np.array([foundation(T, c["found"]["D"], NS["T_FOUND"], Tg=Ta - 273.15)["Q"] for T in self.grid])
        self.qp = {}
        for nps, od in OD.items():
            pipe = dict(name="pipe", geo="cyl", kind="hcyl", Do=od, L=1.0, Ln=None)
            self.qp[nps] = np.array([surface(T, Ta - 273.15, pipe, t_pipe, WIND)["Q"] for T in self.grid])
    def _i(self, arr, T): return float(np.interp(T - 273.15, self.grid, arr))
    def zones(self, Th, Tc, xh):
        """Return (Q_hot, Q_cold) W for hot-zone fraction xh (by capacity)."""
        r = self.rows; xc = 1 - xh
        if self.cn == "Base":
            bh = self._i(r["shell"], Th) * xh + self._i(r["top head"], Th)
            bc = self._i(r["shell"], Tc) * xc + self._i(r["bottom head"], Tc)
            qh, qc = bh * (1 + self.ftb), bc * (1 + self.ftb)
        elif self.cn == "Alt-1":
            bh = self._i(r["shell"], Th) * xh + self._i(r["roof"], Th)
            bc = self._i(r["shell"], Tc) * xc
            qh, qc = bh * (1 + self.ftb), bc * (1 + self.ftb) + self._i(self.fnd, Tc)
        else:
            bh = (self._i(r["long sides (2)"], Th) + self._i(r["top"], Th)) * xh + 0.5 * self._i(r["ends (2)"], Th)
            bc = (self._i(r["long sides (2)"], Tc) + self._i(r["top"], Tc)) * xc + 0.5 * self._i(r["ends (2)"], Tc)
            qh = bh * (1 + self.ftb) + xh * self._i(self.fnd, Th)
            qc = bc * (1 + self.ftb) + xc * self._i(self.fnd, Tc)
        return qh * self.N, qc * self.N
    def qline(self, nps, T): return self._i(self.qp[nps], T)

# ================================================================ configuration objects
SV = SatVap()
def build(cn):
    cfg = dict(cn=cn, lines=lines_of(cn))
    if cn == "Base":
        b = C7["base"]; p = b["p_op_bar"] * 1e5
        cfg.update(kind="water", p=p, W=WaterP(p, 492.0), Vtot=b["V_gross"], Mw=b["M_ves_t"] * 1e3,
                   T101=483.15, Tret_hx=423.15, dint=0.0, gas="hot",
                   dp_field=(21.29e3, 0.30e3), mdot_field_n=C9["flows"]["Base"]["ch"],
                   pump=dict(name="P-201", dp=C11PU["Base"]["dp_new_kPa"] * 1e3, mn=C9["flows"]["Base"]["dis"]),
                   p101_ref=None, t_ins=C8["sel"]["Base"]["t_sel"])
        cfg["p102"] = p; cfg["M_store"] = cfg["Mw"]
        cfg["dead"] = 0.05 * cfg["Mw"]; cfg["M_act"] = b["M_act_t"] * 1e3
    else:
        if cn == "Alt-1":
            a = C7["alt1"]
            mat = Composite([(a["filler_t"] * 1e3, QTZ), (a["oil_t"] * 1e3, OIL)])
            cfg.update(T101=573.15, Tret_hx=433.15, dint=3.0, gas="hot",
                       V_shell=math.pi / 4 * a["D"] ** 2 * a["H_shell"], V_solid=a["filler_t"] / 2.5,
                       dp_field=(41.73e3, 65.21e3), p102=P0 + 5.0e5,
                       pump=dict(name="P-201", dp=C11PU["Alt-1"]["dp_new_kPa"] * 1e3, mn=C9["flows"]["Alt-1"]["dis"]),
                       pump_ch=dict(name="P-101", fixed=(495.0 - 71.58) * 1e3, dyn=31.74e3, mn=C9["flows"]["Alt-1"]["ch"]),
                       M_oil=a["oil_t"] * 1e3 + 3.0 * rho_oil(433.15), t_ins=C8["sel"]["Alt-1"]["t_sel"])
        else:
            a = C7["alt2"]; V = a["V_storage"]; tpm = 132 * 9 / 20
            Vst = math.pi / 4 * (0.018 ** 2 - 0.014 ** 2) * tpm; Vo = math.pi / 4 * 0.014 ** 2 * tpm
            mat = Composite([(a["concrete_t"] * 1e3, CONC), (Vst * V * 7850, STEEL), (Vo * V * rho_oil(433.15), OIL)])
            cfg.update(T101=583.15, Tret_hx=423.15, dint=10.0, gas="tk", T_tk=423.15,
                       V_tk=a["V_exp_tank"], V_reg_oil_cold=Vo * V, V_inv=a["oil_inventory"],
                       dp_field=(57.79e3, -2.49e3), p102=3.0e5,
                       pump=dict(name="P-201", dp=C11PU["Alt-2"]["dp_new_kPa"] * 1e3, mn=C9["flows"]["Alt-2"]["dis"]),
                       M_oil=a["oil_inventory"] * rho_oil(433.15), t_ins=C8["sel"]["Alt-2"]["t_sel"])
        cfg.update(kind="comp", mat=mat, M_store=mat.M, p=P0 + 5.0e3, dead=0.0, mdot_field_n=C9["flows"][cn]["ch"])
        cfg["w_oil"] = [w for w, m in mat.w if m is OIL][0]
    cfg["GT"] = GasTab(cfg)
    cfg["h_adm"] = N2.H(T0, cfg["p"]); cfg["s_adm"] = N2.S(T0, cfg["p"])
    return cfg

# ================================================================ gas phase
class GasTab:
    """1-D tables (in T) of the gas-space properties at the controlled total pressure p:
    N2 at partial pressure p - p_v(T) (CoolProp), vapour saturated at p_v(T) (water: IAPWS-95 Q=1;
    T66: ideal gas, h_v = h_l + dh_vap (Trouton, A-112))."""
    def __init__(self, cfg):
        kind = cfg["kind"]; p = cfg["p"]
        T = np.arange(400.0, 590.0, 0.05) if kind == "comp" else np.arange(400.0, 492.0, 0.05)
        if kind == "water":
            pv = np.array([SV.psat(t) for t in T])
            hv = np.array([SV.H(t) for t in T]); sv = np.array([SV.S(t) for t in T]); rv = np.array([SV.rho(t) for t in T])
        else:
            pv = np.array([pv_oil(t) for t in T])
            hv = np.array([OIL.H(t) + DHVAP_T66 for t in T]); sv = np.array([OIL.S(t) + DHVAP_T66 / t for t in T])
            rv = pv * M_T66 / (RU * T)
        pN = p - pv
        self.T, self.pv, self.pN, self.hv, self.sv, self.rv = T, pv, pN, hv, sv, rv
        self.hN = CP.PropsSI("H", "T", T, "P", pN, "Nitrogen"); self.sN = CP.PropsSI("S", "T", T, "P", pN, "Nitrogen")
        self.rN = CP.PropsSI("D", "T", T, "P", pN, "Nitrogen")
    def __call__(self, Tg):
        i = lambda a: float(np.interp(Tg, self.T, a))
        return dict(pv=i(self.pv), pN2=i(self.pN), hv=i(self.hv), sv=i(self.sv), rv=i(self.rv), hN=i(self.hN), sN=i(self.sN), rN=i(self.rN))

def gas_state(cfg, Tg, Vg):
    """Masses (kg) of N2 and condensable vapour in the gas space, and their H (J) and S (J/K)."""
    g = cfg["GT"](Tg)
    mv = g["rv"] * Vg; mN = g["rN"] * Vg
    H = mN * g["hN"] + mv * g["hv"]; S = mN * g["sN"] + mv * g["sv"]
    return mN, mv, H, S, g

def gas_volume(cfg, st):
    if cfg["kind"] == "water":
        W = cfg["W"]; return cfg["Vtot"] - st["Mh"] / W.rho(st["Th"]) - st["Mc"] / W.rho(st["Tc"])
    wo = cfg["w_oil"]
    Vo = st["Mh"] * wo / rho_oil(st["Th"]) + st["Mc"] * wo / rho_oil(st["Tc"])
    if cfg["cn"] == "Alt-1":
        return cfg["V_shell"] - cfg["V_solid"] - Vo
    Vo_cold = cfg["M_store"] * wo / rho_oil(433.15)
    return cfg["V_tk"] - (0.2 * cfg["V_inv"] + (Vo - Vo_cold))

def Tgas(cfg, st):
    if cfg["gas"] == "hot": return st["Th"]
    if cfg["gas"] == "cold": return st["Tc"]
    return cfg["T_tk"]

# ================================================================ helpers for material/flow enthalpy
def hf(cfg, T):   # flowing medium specific enthalpy (water at p_ref, or oil)
    return cfg["W"].H(T) if cfg["kind"] == "water" else OIL.H(T)
def sf(cfg, T): return cfg["W"].S(T) if cfg["kind"] == "water" else OIL.S(T)
def Tf(cfg, h): return cfg["W"].T_of_h(h) if cfg["kind"] == "water" else OIL.T_of_h(h)
def rhof(cfg, T): return cfg["W"].rho(T) if cfg["kind"] == "water" else rho_oil(T)
def hm(cfg, T): return cfg["W"].H(T) if cfg["kind"] == "water" else cfg["mat"].H(T)
def sm(cfg, T): return cfg["W"].S(T) if cfg["kind"] == "water" else cfg["mat"].S(T)
def Tm(cfg, h): return cfg["W"].T_of_h(h) if cfg["kind"] == "water" else cfg["mat"].T_of_h(h)
def h0f(cfg): return H_W0 if cfg["kind"] == "water" else 0.0
def s0f(cfg): return S_W0 if cfg["kind"] == "water" else 0.0

def line_set(cfg, tags):
    return [l for l in cfg["lines"] if l["tag"] in tags]
CIRC = {"Base": dict(ch_hot=["L-101", "L-102"], ch_cold=["L-103", "L-104"], dis_hot=["L-201"], dis_cold=["L-202", "L-203"]),
        "Alt-1": dict(ch_hot=["L-101"], ch_cold=["L-102", "L-103"], dis_hot=["L-201"], dis_cold=["L-202", "L-203"]),
        "Alt-2": dict(ch_hot=["L-101"], ch_cold=["L-102"], dis_hot=["L-201"], dis_cold=["L-202", "L-203"])}

def line_C_per_m(cfg, l, T):
    ID = l["ID"]; od = OD[l["nps"]]
    cpf = cfg["W"].cp(T) if cfg["kind"] == "water" else OIL.cp(T)
    return rhof(cfg, T) * math.pi / 4 * ID ** 2 * cpf + 7850 * math.pi / 4 * (od ** 2 - ID ** 2) * 500.0

def restart_loss(cfg, LM, tags, T, idle_h):
    """Energy (J) lost by an idle, liquid-full line set during idle_h, recovered from the flow at restart."""
    E = 0.0
    for l in line_set(cfg, tags):
        C = line_C_per_m(cfg, l, T) * l["L"] * l["n"]
        UA = LM.qline(l["nps"], T) * l["L"] * l["n"] / (T - LM.Ta)
        E += C * (T - LM.Ta) * (1 - math.exp(-idle_h * HR * UA / C))
    return E

def line_loss(cfg, LM, tags, T):
    return sum(LM.qline(l["nps"], T) * l["L"] * l["n"] for l in line_set(cfg, tags))

# ================================================================ one cycle
def run_cycle(cfg, st0, LM, mch, mk_rate, opt, record=False, dt=60.0):
    cn = cfg["cn"]; W = cfg.get("W"); kind = cfg["kind"]; circ = CIRC[cn]
    st = dict(st0)
    Vg = gas_volume(cfg, st); Tg = Tgas(cfg, st)
    mN, mv, Hg, Sg, _ = gas_state(cfg, Tg, Vg); st.update(mN=mN, mv=mv)
    Wt = W if kind == "water" else None
    Wu = opt["Wu"]
    hu301, hu302 = Wu.H(A["T301"]), Wu.H(A["T302"])
    rho_u = Wu.rho(0.5 * (A["T301"] + A["T302"]))
    mu = A["Q_user"] / (hu302 - hu301)
    acc = {}
    def add(k, v):
        acc[k] = acc.get(k, 0.0) + v
    per = {}
    log = []
    def state_HS(st):
        Tg = Tgas(cfg, st); Vg = gas_volume(cfg, st)
        mN, mv, Hg, Sg, gi = gas_state(cfg, Tg, Vg)
        H = st["Mh"] * hm(cfg, st["Th"]) + st["Mc"] * hm(cfg, st["Tc"]) + Hg
        S = st["Mh"] * sm(cfg, st["Th"]) + st["Mc"] * sm(cfg, st["Tc"]) + Sg
        return H, S, mN, mv, Vg
    H_start, S_start, _, _, _ = state_HS(st)
    pstate = {}
    for name, t_a, t_b, mode in SCHED:
        a0 = dict(acc); H_a, S_a, mN_a, mv_a, Vg_a = state_HS(st); stA = dict(st)
        n = int(round((t_b - t_a) * HR / dt))
        # restart (idle) loss of the line sets used in this period
        E_rs = {}
        if mode == "dis":
            E_rs["dis_hot"] = restart_loss(cfg, LM, circ["dis_hot"], st["Th"], IDLE["dis"][name])
            E_rs["dis_cold"] = restart_loss(cfg, LM, circ["dis_cold"], cfg["Tret_hx"], IDLE["dis"][name])
        if mode == "ch":
            E_rs["ch_hot"] = restart_loss(cfg, LM, circ["ch_hot"], cfg["T101"], IDLE["ch"][name])
            E_rs["ch_cold"] = restart_loss(cfg, LM, circ["ch_cold"], st["Tc"], IDLE["ch"][name])
        Tper = (t_b - t_a) * HR
        add("Q_line_restart", sum(E_rs.values()))
        for k in range(n):
            Th, Tc, Mh, Mc = st["Th"], st["Tc"], st["Mh"], st["Mc"]
            xh = Mh / (Mh + Mc)
            Qh, Qc = LM.zones(Th, Tc, xh)
            dHh = -Qh * dt; dHc = -Qc * dt; dMh = 0.0; dMc = 0.0
            sg = {}  # constructive S_gen contributions this step (J/K)
            sg["tank_loss"] = (Qh * (1 / LM.Ta - 1 / Th) + Qc * (1 / LM.Ta - 1 / Tc)) * dt
            add("Q_tank", (Qh + Qc) * dt)
            # ---------------- make-up / drain (continuous, cycle-averaged)
            m_mu, m_dr = mk_rate
            if kind == "water":
                h_mu = W.H(A["T_mu"]); dHc += (m_mu * h_mu - m_dr * W.H(Tc)) * dt; dMc += (m_mu - m_dr) * dt
                sg["tank_mix"] = sg.get("tank_mix", 0) + m_mu * ((W.S(Tc) - W.S(A["T_mu"])) - (W.H(Tc) - h_mu) / Tc) * dt
                add("H_M704", m_mu * h_mu * dt); add("S_M704", m_mu * W.S(A["T_mu"]) * dt); add("m_M704", m_mu * dt)
                add("H_W703", m_dr * W.H(Tc) * dt); add("S_W703", m_dr * W.S(Tc) * dt); add("m_W703", m_dr * dt)
                add("X_M704", m_mu * ((h_mu - H_W0) - T0 * (W.S(A["T_mu"]) - S_W0)) * dt)
                add("X_W703", m_dr * ((W.H(Tc) - H_W0) - T0 * (W.S(Tc) - S_W0)) * dt)
            else:
                h_mu = OIL.H(A["T_mu"]); dHc += (m_mu * h_mu - m_dr * OIL.H(Tc)) * dt
                cpm = cfg["mat"].cp(Tc)
                sg["tank_mix"] = sg.get("tank_mix", 0) + m_mu * ((OIL.S(Tc) - OIL.S(A["T_mu"])) - (OIL.H(Tc) - h_mu) / Tc) * dt
                add("H_M704", m_mu * h_mu * dt); add("S_M704", m_mu * OIL.S(A["T_mu"]) * dt); add("m_M704", m_mu * dt)
                add("H_W703", m_dr * OIL.H(Tc) * dt); add("S_W703", m_dr * OIL.S(Tc) * dt); add("m_W703", m_dr * dt)
                add("X_M704", m_mu * (h_mu - T0 * OIL.S(A["T_mu"])) * dt)
                add("X_W703", m_dr * (OIL.H(Tc) - T0 * OIL.S(Tc)) * dt)
            # ---------------- charge
            if mode == "ch":
                m = mch; v101 = 1 / rhof(cfg, cfg["T101"])
                dp = cfg["dp_field"][0] * (m / cfg["mdot_field_n"]) ** 2 + cfg["dp_field"][1]
                W_field = m * v101 * dp                      # mechanical (flow) work delivered at S-101 above p_ref
                h101 = hf(cfg, cfg["T101"])
                Ql = line_loss(cfg, LM, circ["ch_hot"], cfg["T101"]) + E_rs["ch_hot"] / Tper
                h_in = h101 + (W_field - Ql) / m; T_in = Tf(cfg, h_in)
                sg["line_loss"] = sg.get("line_loss", 0) + Ql * (1 / LM.Ta - 1 / (0.5 * (cfg["T101"] + T_in))) * dt
                sg["friction"] = sg.get("friction", 0) + W_field / (0.5 * (cfg["T101"] + T_in)) * dt
                add("Q_line", Ql * dt); add("W_field", W_field * dt)
                add("m_S101", m * dt); add("H_S101", m * h101 * dt); add("S_S101", m * sf(cfg, cfg["T101"]) * dt)
                add("X_S101", m * ((h101 - h0f(cfg)) - T0 * (sf(cfg, cfg["T101"]) - s0f(cfg))) * dt + W_field * dt * 0)
                add("mT_S101", m * cfg["T101"] * dt)
                add("H_S103", m * h_in * dt); add("m_S103", m * dt); add("mT_S103", m * T_in * dt); add("S_S103", m * sf(cfg, T_in) * dt)
                if kind == "water":
                    dHh += m * h_in * dt; dMh += m * dt
                    sg["tank_mix"] = sg.get("tank_mix", 0) + m * ((W.S(Th) - W.S(T_in)) - (W.H(Th) - h_in) / Th) * dt
                    T_out = Tc; dHc -= m * W.H(Tc) * dt; dMc -= m * dt
                else:
                    d = cfg["dint"]; T_hc = T_in - d; T_out = Tc + d
                    r = m * (OIL.H(T_in) - OIL.H(T_out)) / (cfg["mat"].H(T_hc) - cfg["mat"].H(Tc))
                    dHh += r * cfg["mat"].H(T_hc) * dt; dMh += r * dt
                    dHc -= r * cfg["mat"].H(Tc) * dt; dMc -= r * dt
                    sg["tank_exch"] = sg.get("tank_exch", 0) + (m * (OIL.S(T_out) - OIL.S(T_in)) + r * (cfg["mat"].S(T_hc) - cfg["mat"].S(Tc))) * dt
                    sg["tank_mix"] = sg.get("tank_mix", 0) + r * ((cfg["mat"].S(Th) - cfg["mat"].S(T_hc)) - (cfg["mat"].H(Th) - cfg["mat"].H(T_hc)) / Th) * dt
                h_o = hf(cfg, T_out)
                add("H_S104", m * h_o * dt); add("m_S104", m * dt); add("mT_S104", m * T_out * dt); add("S_S104", m * sf(cfg, T_out) * dt)
                # cold return line (+ P-101 for Alt-1)
                Ql2 = line_loss(cfg, LM, circ["ch_cold"], T_out) + E_rs["ch_cold"] / Tper
                W_sh = 0.0; W_out = 0.0
                if "pump_ch" in cfg:
                    pc = cfg["pump_ch"]; rho_p = rho_oil(T_out)
                    dpp = pc["fixed"] + pc["dyn"] * (m / pc["mn"]) ** 2
                    Pel = m / rho_p * dpp / (A["eta_p"] * A["eta_m"] * A["eta_vfd"])
                    W_sh = Pel * A["eta_m"] * A["eta_vfd"]
                    add("E_P101", Pel * dt); add("Q_drive", (Pel - W_sh) * dt)
                    sg["drive"] = sg.get("drive", 0) + (Pel - W_sh) / LM.Ta * dt
                # mechanical energy leaving at S-102 (pressure above p_ref)
                v102 = 1 / rhof(cfg, T_out)
                W_out = m * v102 * (cfg["p102"] - (cfg["p"] if kind == "water" else P0 + 5.0e3)) if cn == "Alt-1" else 0.0
                h102 = h_o + (W_sh - W_out - Ql2) / m; T102 = Tf(cfg, h102)
                diss = W_sh - W_out
                sg["line_loss"] += Ql2 * (1 / LM.Ta - 1 / (0.5 * (T_out + T102))) * dt
                sg["friction"] += diss / (0.5 * (T_out + T102)) * dt
                add("Q_line", Ql2 * dt); add("W_out_S102", W_out * dt)
                add("m_S102", m * dt); add("H_S102", m * h102 * dt); add("S_S102", m * sf(cfg, T102) * dt); add("mT_S102", m * T102 * dt)
                add("X_S102", m * ((h102 - h0f(cfg)) - T0 * (sf(cfg, T102) - s0f(cfg))) * dt)
            # ---------------- discharge
            if mode == "dis":
                T_tank_out = Th - (cfg["dint"] if kind == "comp" else 0.0)
                Qd = A["Q_user"] - mu * A["dp_u"] / rho_u + A["Q_shell"][cn]
                Tret = cfg["Tret_hx"]
                Qlh = line_loss(cfg, LM, circ["dis_hot"], T_tank_out) + E_rs["dis_hot"] / Tper
                m = Qd / (hf(cfg, T_tank_out) - hf(cfg, Tret))
                for _ in range(4):
                    h_a = hf(cfg, T_tank_out) - Qlh / m
                    m = Qd / (h_a - hf(cfg, Tret))
                T_a = Tf(cfg, h_a)
                sg["line_loss"] = sg.get("line_loss", 0) + Qlh * (1 / LM.Ta - 1 / (0.5 * (T_tank_out + T_a))) * dt
                # HX-D (storage side T_a -> Tret, user 140 -> 180 C, casing loss)
                s_u = mu * (Wu.S(A["T302"]) - Wu.S(A["T301"]))
                sg["hxd"] = sg.get("hxd", 0) + (m * (sf(cfg, Tret) - sf(cfg, T_a)) + s_u + A["Q_shell"][cn] / LM.Ta) * dt
                add("Q_hx_shell", A["Q_shell"][cn] * dt); add("W_user", mu * A["dp_u"] / rho_u * dt)
                # cold leg: line + pump
                pp = cfg["pump"]; rho_p = rhof(cfg, Tret)
                dpp = pp["dp"] * (m / pp["mn"]) ** 2
                Pel = m / rho_p * dpp / (A["eta_p"] * A["eta_m"] * (A["eta_vfd"] if opt["vfd"] else 1.0))
                if not opt["vfd"]:   # throttling: + control-valve dP (A-089) at the same flow
                    Pel = m / rho_p * (dpp + 50e3) / (A["eta_p"] * A["eta_m"])
                W_sh = Pel * A["eta_m"] * (A["eta_vfd"] if opt["vfd"] else 1.0)
                Qlc = line_loss(cfg, LM, circ["dis_cold"], Tret) + E_rs["dis_cold"] / Tper
                h_ret = hf(cfg, Tret) + (W_sh - Qlc) / m; T_ret = Tf(cfg, h_ret)
                sg["line_loss"] += Qlc * (1 / LM.Ta - 1 / (0.5 * (Tret + T_ret))) * dt
                sg["friction"] = sg.get("friction", 0) + W_sh / (0.5 * (Tret + T_ret)) * dt
                sg["drive"] = sg.get("drive", 0) + (Pel - W_sh) / LM.Ta * dt
                add("E_P201", Pel * dt); add("Q_drive", (Pel - W_sh) * dt); add("Q_line", (Qlh + Qlc) * dt)
                add("m_S201", m * dt); add("H_S201", m * h_a * dt); add("mT_S201", m * T_a * dt); add("S_S201", m * sf(cfg, T_a) * dt)
                add("m_S202", m * dt); add("H_S202", m * h_ret * dt); add("mT_S202", m * T_ret * dt); add("S_S202", m * sf(cfg, T_ret) * dt)
                add("m_S201t", m * dt); add("H_S201t", m * hf(cfg, T_tank_out) * dt); add("S_S201t", m * sf(cfg, T_tank_out) * dt)
                add("m_S301", mu * dt); add("m_S302", mu * dt)
                add("H_S301", mu * hu301 * dt); add("H_S302", mu * (hu302 + A["dp_u"] / rho_u * 0) * dt)
                add("S_S301", mu * Wu.S(A["T301"]) * dt); add("S_S302", mu * Wu.S(A["T302"]) * dt)
                if kind == "water":
                    dHh -= m * W.H(Th) * dt; dMh -= m * dt
                    dHc += m * h_ret * dt; dMc += m * dt
                    sg["tank_mix"] = sg.get("tank_mix", 0) + m * ((W.S(Tc) - W.S(T_ret)) - (W.H(Tc) - h_ret) / Tc) * dt
                else:
                    d = cfg["dint"]; T_cd = T_ret + d
                    r = m * (OIL.H(T_tank_out) - OIL.H(T_ret)) / (cfg["mat"].H(Th) - cfg["mat"].H(T_cd))
                    dHh -= r * cfg["mat"].H(Th) * dt; dMh -= r * dt
                    dHc += r * cfg["mat"].H(T_cd) * dt; dMc += r * dt
                    sg["tank_exch"] = sg.get("tank_exch", 0) + (m * (OIL.S(T_tank_out) - OIL.S(T_ret)) + r * (cfg["mat"].S(T_cd) - cfg["mat"].S(Th))) * dt
                    sg["tank_mix"] = sg.get("tank_mix", 0) + r * ((cfg["mat"].S(Tc) - cfg["mat"].S(T_cd)) - (cfg["mat"].H(Tc) - cfg["mat"].H(T_cd)) / Tc) * dt
            # ---------------- update zones (cold zone first; independent of gas)
            Hc_new = Mc * hm(cfg, Tc) + dHc; Mc_new = Mc + dMc
            Tc_new = Tm(cfg, Hc_new / Mc_new)
            # hot zone + gas (gas at Th for base/Alt-1; TK-302 gas at fixed T for Alt-2 — heat from cold zone)
            Hh_old = Mh * hm(cfg, Th)
            Tg_old = Tgas(cfg, st); Vg_old = gas_volume(cfg, st)
            mN_o, mv_o, Hg_o, Sg_o, gi_o = gas_state(cfg, Tg_old, Vg_old)
            Th_new = Th; Mh_new = Mh + dMh; Tc_it = Tc_new
            for it in range(30):
                stn = dict(Mh=Mh_new, Th=Th_new, Mc=Mc_new, Tc=Tc_it)
                Tg_n = Tgas(cfg, stn); Vg_n = gas_volume(cfg, stn)
                mN_n, mv_n, Hg_n, Sg_n, gi_n = gas_state(cfg, Tg_n, Vg_n)
                dN = mN_n - mN_o
                if dN >= 0:      # admit dry N2 at T0 and p (U-601)
                    m_adm, m_vN, m_vv = dN, 0.0, 0.0
                else:            # vent at old composition (V-702)
                    m_adm, m_vN = 0.0, -dN; m_vv = m_vN * mv_o / mN_o
                m_evap = mv_n - mv_o + m_vv          # liquid -> vapour inside the CV
                pN_adm = cfg["p"]
                h_adm = cfg["h_adm"]
                hv_o = gi_o["hv"]
                hN_o = gi_o["hN"]
                E_gasflow = m_adm * h_adm - m_vN * hN_o - m_vv * hv_o
                # liquid that evaporated leaves the hot zone (water); oil capacity is held fixed (make-up replaces it)
                cold_gas = cfg["gas"] in ("tk", "cold")
                Mh_iter = Mh + dMh - (m_evap if (kind == "water" and not cold_gas) else 0.0)
                Mc_iter = Mc + dMc - (m_evap if (kind == "water" and cold_gas) else 0.0)
                if cold_gas:
                    # gas on the cold side (TK-302 at fixed T, or base variant M3 with the cushion at T_c):
                    # gas flows and gas-enthalpy change are exchanged with the cold zone
                    Tc_iter = Tm(cfg, (Mc * hm(cfg, Tc) + dHc + E_gasflow - (Hg_n - Hg_o)) / Mc_iter)
                    Th_iter = Tm(cfg, (Hh_old + dHh) / Mh_iter)
                else:
                    Tc_iter = Tc_it
                    Th_iter = Tm(cfg, (Hh_old + Hg_o + dHh + E_gasflow - Hg_n) / Mh_iter)
                done = abs(Mh_iter - Mh_new) < 1e-8 and abs(Th_iter - Th_new) < 1e-9 and abs(Tc_iter - Tc_it) < 1e-9 and abs(Mc_iter - Mc_new) < 1e-8
                if done: break
                Mh_new, Th_new, Tc_it, Mc_new = Mh_iter, Th_iter, Tc_iter, Mc_iter
            if not done:   # keep the state at which the gas inventory was evaluated (mass bookkeeping exact)
                Mh_new, Th_new, Tc_it, Mc_new = stn["Mh"], stn["Th"], stn["Tc"], stn["Mc"]
            add("it_max", 0); acc["it_max"] = max(acc["it_max"], it); add("n_steps", 1)
            if not done: add("n_unconv", 1); add("unconv_dT", abs(Th_iter - Th_new))
            Tc_new = Tc_it
            Mh_new = Mh_iter
            # constructive S_gen of N2 admission (heating + mixing to partial pressure) — tank internal
            if m_adm > 0:
                s_adm = cfg["s_adm"]; Tg2 = Tg_n
                sg["n2_adm"] = m_adm * ((gi_n["sN"] - s_adm) - (gi_n["hN"] - h_adm) / Tg2)
            add("m_U601", m_adm); add("H_U601", m_adm * h_adm); add("S_U601", m_adm * cfg["s_adm"])
            add("m_V702N", m_vN); add("m_V702v", m_vv); add("H_V702", m_vN * hN_o + m_vv * hv_o)
            add("S_V702t", m_vN * gi_o["sN"] + m_vv * gi_o["sv"]); add("H_V702N", m_vN * hN_o); add("S_V702N", m_vN * gi_o["sN"]); add("mT_V702", (m_vN + m_vv) * Tg_old)
            add("m_evap", m_evap)
            st.update(Mh=Mh_new, Th=Th_new, Mc=Mc_new, Tc=Tc_new)
            for kk, vv in sg.items(): add("sg_" + kk, vv)
            if record and k % 10 == 0:
                log.append((t_a + k * dt / HR, Th, Tc, Mh, Mc, Vg_n, mN_n, mv_n))
        H_b, S_b, mN_b, mv_b, Vg_b = state_HS(st)
        per[name] = dict(mode=mode, t=(t_a, t_b), acc={k: acc.get(k, 0.0) - a0.get(k, 0.0) for k in acc},
                         H=(H_a, H_b), S=(S_a, S_b), stA=stA, stB=dict(st), gas=((mN_a, mv_a, Vg_a), (mN_b, mv_b, Vg_b)))
    return st, acc, per, log, mu

def periodic(cfg, LM, opt, verbose=False):
    """Fixed-point iteration for the cyclic steady state."""
    cn = cfg["cn"]
    if cfg["kind"] == "water":
        st = dict(Th=483.0, Tc=423.0, Mh=0.30 * cfg["Mw"], Mc=0.70 * cfg["Mw"])
    else:
        Tc0 = cfg["Tret_hx"] + cfg["dint"]
        st = dict(Th=cfg["T101"] - cfg["dint"], Tc=Tc0, Mh=0.30 * cfg["M_store"], Mc=0.70 * cfg["M_store"])
    mch = cfg["mdot_field_n"] * 0.95
    mk = (0.0, 0.0)
    hist = []
    for it in range(60):
        st_end, acc, per, log, mu = run_cycle(cfg, st, LM, mch, mk, opt)
        dM = st["Mh"] - st_end["Mh"]
        # charge-flow update (energy-equivalent of the hot-inventory mismatch)
        if cfg["kind"] == "water":
            dm = dM / (7 * HR) * (cfg["W"].H(st["Th"]) - cfg["W"].H(st["Tc"])) / (cfg["W"].H(cfg["T101"]) - cfg["W"].H(st["Tc"]))
        else:
            dm = dM / (7 * HR) * (cfg["mat"].H(st["Th"]) - cfg["mat"].H(st["Tc"])) / (OIL.H(cfg["T101"]) - OIL.H(st["Tc"] + cfg["dint"]))
        dT = max(abs(st_end["Th"] - st["Th"]), abs(st_end["Tc"] - st["Tc"]))
        hist.append((it, mch, dM, dT))
        if verbose: print(cn, it, round(mch, 6), dM, dT)
        # make-up = drained + vented condensables (cycle average), applied next cycle
        if cfg["kind"] == "water":
            m_dr = A["water_sample_kg"] / (24 * HR)
            m_mu = (acc.get("m_V702v", 0) + A["water_sample_kg"]) / (24 * HR)
        else:
            m_dr = A["oil_degr_frac_yr"] * cfg["M_oil"] / A["cycles_yr"] / (24 * HR)
            m_mu = m_dr + acc.get("m_V702v", 0) / (24 * HR)
        mk_new = (m_mu, m_dr)
        conv = abs(dM) / cfg["M_store"] < 1e-7 and dT < 1e-4 and abs(mk_new[0] - mk[0]) <= 1e-6 * max(mk_new[0], 1e-12) + 1e-12
        mk = mk_new
        mch += dm
        # keep the hot-zone reserve: shift the start inventory so that min(Mh) over the cycle ≈ reserve
        st = dict(st_end); st["Mh"] = st["Mh"] + dM * 0  # periodicity via mch; inventory shift below
        if conv: break
    return st, mch, mk, hist

def shift_to_reserve(cfg, LM, opt, st, mch, mk):
    """Run the converged cycle with logging; shift initial inventory so min hot inventory = reserve."""
    if cfg["kind"] == "water":
        res_h = 0.5 * cfg["dead"] + 0.5 * (1 - F_USE["Base"]) * cfg["M_act"]
    else:
        res_h = 0.5 * (1 - F_USE[cfg["cn"]]) * cfg["M_store"]
    for _ in range(3):
        st_end, acc, per, log, mu = run_cycle(cfg, st, LM, mch, mk, opt, record=True)
        mh_min = min(r[3] for r in log)
        shift = res_h - mh_min
        if abs(shift) < 1.0: break
        st = dict(st); st["Mh"] += shift; st["Mc"] -= shift
    return st, res_h

def solve(cn, Ta=300.15, t_ins_add=0.0, t_pipe=0.075, vfd=True, gas=None, verbose=False):
    cfg = build(cn)
    if gas: cfg["gas"] = gas
    LM = LossModel(cn, Ta, cfg["t_ins"] + t_ins_add, t_pipe)
    opt = dict(vfd=vfd, Wu=WU)
    st, mch, mk, hist = periodic(cfg, LM, opt, verbose)
    st, res_h = shift_to_reserve(cfg, LM, opt, st, mch, mk)
    st, mch, mk, hist2 = periodic_from(cfg, LM, opt, st, mch, mk)
    st_end, acc, per, log, mu = run_cycle(cfg, st, LM, mch, mk, opt, record=True)
    return dict(cfg=cfg, LM=LM, st0=st, st_end=st_end, mch=mch, mk=mk, acc=acc, per=per, log=log, mu=mu,
                hist=hist + hist2, res_h=res_h, opt=opt)

def periodic_from(cfg, LM, opt, st, mch, mk):
    hist = []
    for it in range(40):
        st_end, acc, per, log, mu = run_cycle(cfg, st, LM, mch, mk, opt)
        dM = st["Mh"] - st_end["Mh"]
        if cfg["kind"] == "water":
            dm = dM / (7 * HR) * (cfg["W"].H(st["Th"]) - cfg["W"].H(st["Tc"])) / (cfg["W"].H(cfg["T101"]) - cfg["W"].H(st["Tc"]))
            m_dr = A["water_sample_kg"] / (24 * HR); m_mu = (acc.get("m_V702v", 0) + A["water_sample_kg"]) / (24 * HR)
        else:
            dm = dM / (7 * HR) * (cfg["mat"].H(st["Th"]) - cfg["mat"].H(st["Tc"])) / (OIL.H(cfg["T101"]) - OIL.H(st["Tc"] + cfg["dint"]))
            m_dr = A["oil_degr_frac_yr"] * cfg["M_oil"] / A["cycles_yr"] / (24 * HR); m_mu = m_dr + acc.get("m_V702v", 0) / (24 * HR)
        dT = max(abs(st_end["Th"] - st["Th"]), abs(st_end["Tc"] - st["Tc"]))
        hist.append((100 + it, mch, dM, dT))
        dmk = abs(m_mu - mk[0])
        mk = (m_mu, m_dr)
        if abs(dM) / cfg["M_store"] < 1e-8 and dT < 1e-5 and dmk <= 1e-6 * m_mu + 1e-12: break
        mch += dm
        st = dict(st_end); st["Mh"] += dM; st["Mc"] -= dM   # keep inventory position fixed
    return st, mch, mk, hist

WU = WaterP(A["p_u"], 470.0)

if __name__ == "__main__":
    import time
    t = time.time()
    r = solve(sys.argv[1] if len(sys.argv) > 1 else "Base", verbose=True)
    print("time", time.time() - t, "mch", r["mch"], "mk", r["mk"], r["st0"], r["st_end"])
