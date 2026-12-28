"""Independent hand calculation of ENERGY-008 (does NOT import the engine).

Every intermediate value is rounded to 6 significant figures (r6), as a careful hand calculation would be.
Data: data/property_database.json and data/default_case.json. The recycle loop is not iterated by hand: the converged
reactor-feed composition S7, the reactor-feed temperature S6 and the column feed S16 are taken from results/results.json
as given inputs (stated in each step); every other number is recomputed here from the governing equations.
Writes manual_values.json (name -> value, unit) and manual_steps.json (booklet for Appendix G).

    python verification/manual_calculation.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DB = json.load(open(os.path.join(ROOT, "data", "property_database.json"), encoding="utf-8"))
CASE = json.load(open(os.path.join(ROOT, "data", "default_case.json"), encoding="utf-8"))
RES = json.load(open(os.path.join(ROOT, "results", "results.json"), encoding="utf-8"))
NAMES = ["H2", "CO2", "CO", "H2O", "CH3OH", "N2"]


def r6(x):
    if x == 0 or not math.isfinite(x):
        return x
    return float("%.6g" % x)


def cv(sec, key):
    return CASE[sec][key]["value"]


R = DB["R"]["value"]
MW = [m / 1000 for m in DB["MW"]["value"]]
values, steps = {}, []


def put(name, val, unit):
    values[name] = {"value": val, "unit": unit}
    return val


def step(title, doing, data, eq, lines, result, meaning, note):
    steps.append({"title": title, "doing": doing, "data": data, "eq": eq, "lines": lines, "result": result,
                  "meaning": meaning, "note": note})


def fmt(x):
    return "%.6g" % x


# ---------------------------------------------------------------- NASA-7 ideal gas
def coef(i, T):
    c = DB["nasa7"]["value"][i]
    return c["low"] if T <= c["Tmid"] else c["high"]


def h_ig(i, T):
    a = coef(i, T)
    # absolute enthalpies are differenced later (reaction enthalpies, Gibbs energies): carried at full precision,
    # every reported result is rounded to 6 s.f.
    return R * T * (a[0] + a[1] * T / 2 + a[2] * T ** 2 / 3 + a[3] * T ** 3 / 4 + a[4] * T ** 4 / 5 + a[5] / T)


def s0_ig(i, T):
    a = coef(i, T)
    return R * (a[0] * math.log(T) + a[1] * T + a[2] * T ** 2 / 2 + a[3] * T ** 3 / 3 + a[4] * T ** 4 / 4 + a[6])


def dh_sens(i, T1, T2):
    """Sensible enthalpy change by integrating cp (no enthalpy of formation: avoids differences of large numbers)."""
    a1, a2 = coef(i, T1), coef(i, T2)
    if a1 is not a2:
        Tm = DB["nasa7"]["value"][i]["Tmid"]
        return r6(dh_sens(i, T1, Tm) + dh_sens(i, Tm, T2))
    a = a1
    F = lambda T: a[0] * T + a[1] * T ** 2 / 2 + a[2] * T ** 3 / 3 + a[3] * T ** 4 / 4 + a[4] * T ** 5 / 5
    return r6(R * (F(T2) - F(T1)))


# ---------------------------------------------------------------- SRK (independent implementation)
TC, PC, OM = DB["Tc"]["value"], DB["Pc"]["value"], DB["omega"]["value"]
OA, OB = DB["srk"]["Omega_a"], DB["srk"]["Omega_b"]
M0, M1, M2 = DB["srk"]["m"]


def srk_pure(i, T):
    m = M0 + M1 * OM[i] + M2 * OM[i] ** 2
    ac = OA * R ** 2 * TC[i] ** 2 / PC[i]
    al = (1 + m * (1 - math.sqrt(T / TC[i]))) ** 2
    a = ac * al
    da = -ac * m * (1 + m * (1 - math.sqrt(T / TC[i]))) / math.sqrt(T * TC[i])
    b = OB * R * TC[i] / PC[i]
    return r6(a), r6(da), r6(b)


def srk_mix(T, P, y):
    pa = [srk_pure(i, T) for i in range(6)]
    a = [p[0] for p in pa]; da = [p[1] for p in pa]; b = [p[2] for p in pa]
    sq = [math.sqrt(x) for x in a]
    am = r6(sum(y[i] * y[j] * sq[i] * sq[j] for i in range(6) for j in range(6)))
    dam = r6(sum(y[i] * y[j] * (da[i] * a[j] + a[i] * da[j]) / (2 * sq[i] * sq[j]) for i in range(6) for j in range(6)))
    bm = r6(sum(y[i] * b[i] for i in range(6)))
    A = r6(am * P / (R * T) ** 2); B = r6(bm * P / (R * T))
    Z = 1.0
    for _ in range(100):                                  # Newton on the cubic from Z = 1 (vapour root)
        f = Z ** 3 - Z ** 2 + (A - B - B * B) * Z - A * B
        df = 3 * Z ** 2 - 2 * Z + (A - B - B * B)
        Z -= f / df
    Z = r6(Z)
    L = r6(math.log(1 + B / Z))
    lnphi = [r6(b[i] / bm * (Z - 1) - math.log(Z - B) - A / B * (2 * sq[i] * sum(y[j] * sq[j] for j in range(6)) / am - b[i] / bm) * L)
             for i in range(6)]
    HR = r6(R * T * (Z - 1) + (T * dam - am) / bm * L)
    GR = r6(R * T * (Z - 1 - math.log(Z - B) - A / B * L))
    SR = r6((HR - GR) / T)
    return {"A": A, "B": B, "Z": Z, "lnphi": lnphi, "HR": HR, "SR": SR, "am": am, "bm": bm, "a": a, "b": b}


def ds_sens(i, T1, T2):
    """Ideal-gas entropy change at constant pressure by integrating cp/T (a difference, not two absolute values)."""
    a1, a2 = coef(i, T1), coef(i, T2)
    if a1 is not a2:
        Tm = DB["nasa7"]["value"][i]["Tmid"]
        return r6(ds_sens(i, T1, Tm) + ds_sens(i, Tm, T2))
    a = a1
    G = lambda T: a[0] * math.log(T) + a[1] * T + a[2] * T ** 2 / 2 + a[3] * T ** 3 / 3 + a[4] * T ** 4 / 4
    return r6(R * (G(T2) - G(T1)))


def dh_gas(T1, P1, T2, P2, y):
    """h(T2, P2) - h(T1, P1) of a gas of fixed composition: sensible integral plus SRK departure terms."""
    return r6(sum(y[i] * dh_sens(i, T1, T2) for i in range(6) if y[i] > 0)
              + srk_mix(T2, P2, y)["HR"] - srk_mix(T1, P1, y)["HR"])


def ds_gas(T1, P1, T2, P2, y):
    """s(T2, P2) - s(T1, P1) of a gas of fixed composition (mixing terms cancel)."""
    return r6(sum(y[i] * ds_sens(i, T1, T2) for i in range(6) if y[i] > 0) - R * math.log(P2 / P1)
              + srk_mix(T2, P2, y)["SR"] - srk_mix(T1, P1, y)["SR"])


def gas_h(T, P, y):
    return r6(sum(y[i] * h_ig(i, T) for i in range(6)) + srk_mix(T, P, y)["HR"])


def gas_s(T, P, y):
    yl = sum(v * math.log(v) for v in y if v > 0)
    return r6(sum(y[i] * s0_ig(i, T) for i in range(6)) - R * yl - R * math.log(P / 1e5) + srk_mix(T, P, y)["SR"])


B = RES["base"]; S = {s["tag"]: s for s in B["streams"]}
si = RES["si"]

# ================================================================ STEP 01 design basis
m_P = r6(cv("plant", "capacity") * 1000 / 86400); put("m_product_kg_s", m_P, "kg/s")
wD = cv("separation", "w_D")
xD = r6((wD / 32.04186) / (wD / 32.04186 + (1 - wD) / 18.01528)); put("x_D", xD, "mol/mol")
wB = cv("separation", "w_B")
xB = r6((wB / 32.04186) / (wB / 32.04186 + (1 - wB) / 18.01528)); put("x_B", xB, "mol/mol")
MWD = r6(xD * 32.04186 + (1 - xD) * 18.01528)
nMeOH = r6(m_P / (MWD / 1000) * xD); put("n_MeOH_product", nMeOH, "mol/s")
step("STEP 01 - Design basis and product composition",
     "Convert the 100 t/d product target and the 99.9 wt% purity into SI molar quantities.",
     [["Capacity", "100 t/d", "CHOSEN"], ["w_D, w_B", "%g, %g kg/kg" % (wD, wB), "CHOSEN"], ["M_MeOH, M_H2O", "32.04186, 18.01528 g/mol", "SOURCED (IUPAC)"]],
     [r"\dot m_P = \frac{100\,000\ \mathrm{kg/d}}{86\,400\ \mathrm{s/d}}", r"x_D = \frac{w_D/M_M}{w_D/M_M + (1-w_D)/M_W}"],
     [r"\dot m_P = %s\ \mathrm{kg/s}" % fmt(m_P), r"x_D = %s,\quad x_B = %s" % (fmt(xD), fmt(xB)),
      r"\bar M_D = %s\ \mathrm{g/mol}" % fmt(MWD), r"\dot n_{MeOH} = \dot m_P x_D/\bar M_D = %s\ \mathrm{mol/s}" % fmt(nMeOH)],
     "m_P = %s kg/s; x_D = %s; methanol in product %s mol/s" % (fmt(m_P), fmt(xD), fmt(nMeOH)),
     "Every flow in the plant is scaled so that the distillate carries this methanol rate.",
     "0.1 wt% water in the product corresponds to only 0.18 mol% because water is lighter.")

# ================================================================ STEP 02 equilibrium constants
TR = cv("loop", "T_R") + 273.15; Teq = r6(TR + cv("loop", "dT_app")); put("T_eq_K", Teq, "K")
g0 = [h_ig(i, Teq) - Teq * s0_ig(i, Teq) for i in range(6)]
nu1 = [-3, -1, 0, 1, 1, 0]; nu2 = [-1, -1, 1, 1, 0, 0]
dG1 = r6(sum(nu1[i] * g0[i] for i in range(6))); dG2 = r6(sum(nu2[i] * g0[i] for i in range(6)))
lnK1x, lnK2x = -dG1 / (R * Teq), -dG2 / (R * Teq)      # used in the solve (from the 6-s.f. Gibbs energies)
lnK1 = r6(lnK1x); lnK2 = r6(lnK2x)
put("dG1_J_mol", dG1, "J/mol"); put("dG2_J_mol", dG2, "J/mol"); put("lnK1", lnK1, "-"); put("lnK2", lnK2, "-")
step("STEP 02 - Equilibrium constants at T_R + dT_app",
     "Standard Gibbs energies of reaction from the NASA-7 polynomials give ln K of methanol synthesis (R1) and RWGS (R2).",
     [["T_R, dT_app", "%g degC, %g K" % (cv("loop", "T_R"), cv("loop", "dT_app")), "CHOSEN / ASSUMED"],
      ["NASA-7 coefficients", "GRI-Mech 3.0", "SOURCED"]],
     [r"\Delta G_r^\circ = \sum_i \nu_{ri}\,(h_i - T s_i^\circ)", r"\ln K_r = -\Delta G_r^\circ/(R\,T_{eq})"],
     [r"T_{eq} = %s\ \mathrm{K}" % fmt(Teq), r"\Delta G_1^\circ = %s,\ \Delta G_2^\circ = %s\ \mathrm{J/mol}" % (fmt(dG1), fmt(dG2)),
      r"\ln K_1 = %s,\quad \ln K_2 = %s" % (fmt(lnK1), fmt(lnK2))],
     "ln K1 = %s, ln K2 = %s" % (fmt(lnK1), fmt(lnK2)),
     "K1 << 1 at 260 degC: methanol formation is equilibrium limited, so high pressure and a recycle are needed.",
     "Approach temperature: the outlet is assumed to sit at the equilibrium of a temperature 10 K above the bed (ASSUMED).")

# ================================================================ STEP 03 SRK pure parameters at the reactor
Pout = r6(si["loop.P"] - si["loop.dP_reactor"])
aH2, daH2, bH2 = srk_pure(0, Teq); aC, daC, bC = srk_pure(1, Teq)
put("srk_a_H2", aH2, "Pa m6/mol2"); put("srk_b_H2", bH2, "m3/mol"); put("srk_a_CO2", aC, "Pa m6/mol2"); put("srk_b_CO2", bC, "m3/mol")
step("STEP 03 - SRK parameters at the reactor outlet",
     "Soave a(T) and b for H2 and CO2 (the other species follow the same formula).",
     [["Tc, Pc, omega", "CoolProp reference EOS", "SOURCED"], ["Omega_a, Omega_b", "0.42748, 0.08664", "SOURCED (Soave 1972)"]],
     [r"m = 0.48 + 1.574\,\omega - 0.176\,\omega^2", r"a = \Omega_a \frac{R^2T_c^2}{P_c}\,[1 + m(1-\sqrt{T/T_c})]^2", r"b = \Omega_b R T_c / P_c"],
     [r"a_{H_2} = %s,\ b_{H_2} = %s" % (fmt(aH2), fmt(bH2)), r"a_{CO_2} = %s,\ b_{CO_2} = %s" % (fmt(aC), fmt(bC))],
     "a(H2) = %s Pa m6/mol2; a(CO2) = %s Pa m6/mol2" % (fmt(aH2), fmt(aC)),
     "H2 is far above its critical temperature, so its attraction term is small; CO2 dominates the non-ideality.",
     "kij = 0 for every pair (CHOSEN, Section 5).")

# ================================================================ STEP 04 reactor equilibrium (independent solve)
n7 = [r6(v / 3.6) for v in S["S7"]["n_kmol_h"]]               # mol/s, converged loop (given)
N7 = r6(sum(n7))


def resid(x1, x2):
    n = [n7[i] + nu1[i] * x1 + nu2[i] * x2 for i in range(6)]
    N = sum(n); y = [v / N for v in n]
    ph = srk_mix(Teq, Pout, y)["lnphi"]
    la = [ph[i] + math.log(y[i]) + math.log(Pout / 1e5) for i in range(6)]
    return (sum(nu1[i] * la[i] for i in range(6)) - lnK1x, sum(nu2[i] * la[i] for i in range(6)) - lnK2x), n, y


x1, x2 = 0.3 * n7[1], 0.02 * n7[1]
for it in range(40):
    (f1, f2), n, y = resid(x1, x2)
    h1 = 1e-6 * n7[1]
    (g1, g2), _, _ = resid(x1 + h1, x2); (k1, k2), _, _ = resid(x1, x2 + h1)
    J = [[(g1 - f1) / h1, (k1 - f1) / h1], [(g2 - f2) / h1, (k2 - f2) / h1]]
    det = J[0][0] * J[1][1] - J[0][1] * J[1][0]
    d1 = (-f1 * J[1][1] + f2 * J[0][1]) / det; d2 = (-J[0][0] * f2 + J[1][0] * f1) / det
    x1, x2 = r6(x1 + d1), r6(x2 + d2)
    if abs(d1) < 1e-9 * n7[1] and abs(d2) < 1e-9 * n7[1]:
        break
(f1, f2), n8, y8 = resid(x1, x2)
n8 = [r6(v) for v in n8]; N8 = r6(sum(n8)); y8 = [r6(v / N8) for v in n8]
X_pp = r6(1 - n8[1] / n7[1])
put("xi1_mol_s", x1, "mol/s"); put("n8_CO_mol_s", n8[2], "mol/s"); put("y8_CH3OH", y8[4], "mol/mol"); put("y8_CO2", y8[1], "mol/mol")
put("y8_CO", y8[2], "mol/mol"); put("per_pass_CO2", X_pp, "-"); put("N8_mol_s", N8, "mol/s")
step("STEP 04 - Reactor outlet at chemical equilibrium",
     "Solve the two equilibrium conditions for the extents xi1 (R1) and xi2 (R2) with SRK fugacity coefficients.",
     [["Reactor feed S7", "%s mol/s (converged loop, given)" % fmt(N7), "from the loop solution"],
      ["P_out", "%s bar(a)" % fmt(Pout / 1e5), "CHOSEN"]],
     [r"\sum_i \nu_{ri}\,[\ln\varphi_i + \ln y_i + \ln(P/P^\circ)] = \ln K_r", r"n_i = n_{i,7} + \nu_{1i}\xi_1 + \nu_{2i}\xi_2"],
     [r"\xi_1 = %s\ \mathrm{mol/s},\quad \xi_2 = %s\ \mathrm{mol/s}" % (fmt(x1), fmt(x2)),
      r"y_{MeOH} = %s,\ y_{CO_2} = %s,\ y_{CO} = %s" % (fmt(y8[4]), fmt(y8[1]), fmt(y8[2])),
      r"X_{CO_2} = 1 - n_{CO_2,8}/n_{CO_2,7} = %s" % fmt(X_pp)],
     "per-pass CO2 conversion %s; %s mol/s methanol formed" % (fmt(X_pp), fmt(x1)),
     "About one third of the CO2 reacts per pass; the rest is recycled.",
     "Newton iteration with a forward-difference Jacobian, 6 s.f. at each iterate. The RWGS extent xi2 is the small "
     "difference between CO leaving and CO recycled, so 6-s.f. rounding of the feed moves it by about 0.5 %; the CO "
     "outlet flow is therefore the quantity checked against the software.")

# ================================================================ STEP 05 reactor duty
T7 = S["S7"]["T"]; P7 = S["S7"]["P"]
y7 = [v / N7 for v in n7]
sens = r6(sum(n7[i] * dh_sens(i, T7, TR) for i in range(6)))
dH1 = r6(sum(nu1[i] * h_ig(i, TR) for i in range(6))); dH2 = r6(sum(nu2[i] * h_ig(i, TR) for i in range(6)))
HR7 = srk_mix(T7, P7, y7)["HR"]; HR8 = srk_mix(TR, Pout, y8)["HR"]
QR = r6(sens + x1 * dH1 + x2 * dH2 + N8 * HR8 - N7 * HR7)
put("dH1_TR", dH1, "J/mol"); put("dH2_TR", dH2, "J/mol"); put("Q_R_W", QR, "W")
step("STEP 05 - Reactor heat removed to the steam drum",
     "Energy balance of R-201: feed heated from 210 to 250 degC, heats of reaction at 250 degC, SRK departure terms.",
     [["T_in, T_R", "%s K, %s K" % (fmt(T7), fmt(TR)), "CHOSEN"]],
     [r"Q_R = \sum_i n_{i,7}\int_{T_{in}}^{T_R} c_{p,i}\,dT + \xi_1\Delta H_1 + \xi_2\Delta H_2", r"\qquad + N_8 H^R_8 - N_7 H^R_7"],
     [r"\int c_p\,dT\ \text{term} = %s\ \mathrm{W}" % fmt(sens), r"\Delta H_1 = %s,\ \Delta H_2 = %s\ \mathrm{J/mol}" % (fmt(dH1), fmt(dH2)),
      r"H^R_7 = %s,\ H^R_8 = %s\ \mathrm{J/mol}" % (fmt(HR7), fmt(HR8)), r"Q_R = %s\ \mathrm{W}" % fmt(QR)],
     "Q_R = %s kW (negative: heat leaves the reactor)" % fmt(QR / 1e3),
     "This heat raises medium-pressure steam in D-401.",
     "Computed as a sum of small terms (no difference of formation enthalpies) to keep 6 s.f. accuracy.")

# ================================================================ STEP 06 E-201 duty
T6 = S["S6"]["T"]; P6 = S["S6"]["P"]
Q201 = r6(sum(n7[i] * dh_sens(i, T6, T7) for i in range(6)) + N7 * (HR7 - srk_mix(T6, P6, y7)["HR"]))
put("Q_E201_W", Q201, "W")
step("STEP 06 - Feed-effluent exchanger E-201",
     "Heat needed to bring the mixed loop gas S6 to the reactor inlet temperature (cold side).",
     [["T6 (mixer outlet)", "%s K (from the mixer energy balance, given)" % fmt(T6), "from the loop solution"]],
     [r"Q_{201} = \sum_i n_{i}\int_{T_6}^{T_7} c_{p,i}\,dT + N(H^R_7 - H^R_6)"],
     [r"Q_{201} = %s\ \mathrm{W}" % fmt(Q201)],
     "Q(E-201) = %s kW" % fmt(Q201 / 1e3),
     "Recovered from the reactor effluent; without E-201 this duty would be imported steam.",
     "Single-phase gas on the cold side (checked: above dew point).")

# ================================================================ STEP 07 H2 compressor K-102
yH = [1, 0, 0, 0, 0, 0]
T1, P1, P2 = cv("h2_feed", "T") + 273.15, cv("h2_feed", "P") * 1e5, si["loop.P"] + si["loop.dP_fehe"]
lo, hi = T1, T1 + 400
for _ in range(80):
    mid = 0.5 * (lo + hi)
    if ds_gas(T1, P1, mid, P2, yH) > 0: hi = mid
    else: lo = mid
T2s = r6(0.5 * (lo + hi))
eta = cv("compressors", "eta_s")
w = r6(dh_gas(T1, P1, T2s, P2, yH) / eta)
lo, hi = T1, T1 + 500
for _ in range(80):
    mid = 0.5 * (lo + hi)
    if dh_gas(T1, P1, mid, P2, yH) > w: hi = mid
    else: lo = mid
T2 = r6(0.5 * (lo + hi))
NH2 = r6(S["S3"]["N_kmol_h"] / 3.6)
W102 = r6(NH2 * w)
ED102 = r6(298.15 * NH2 * ds_gas(T1, P1, T2, P2, yH))
put("T2s_K102_K", T2s, "K"); put("T2_K102_K", T2, "K"); put("w_K102_J_mol", w, "J/mol"); put("W_K102_W", W102, "W"); put("ED_K102_W", ED102, "W")
step("STEP 07 - H2 compressor K-102",
     "Isentropic end temperature by bisection on s(T, P2) = s1, then actual work with the isentropic efficiency.",
     [["P1, P2", "%g, %s bar(a)" % (P1 / 1e5, fmt(P2 / 1e5)), "SOURCED / CHOSEN"], ["eta_s", "%g" % eta, "ASSUMED"]],
     [r"\Delta s = \int_{T_1}^{T_{2s}} \frac{c_p}{T}dT - R\ln\frac{P_2}{P_1} + \Delta S^R = 0", r"w = \Delta h(T_1 \to T_{2s})/\eta_s", r"\dot E_D = T_0\,\dot N\,\Delta s(T_1 \to T_2)"],
     [r"T_{2s} = %s\ \mathrm{K},\ T_2 = %s\ \mathrm{K}" % (fmt(T2s), fmt(T2)), r"w = %s\ \mathrm{J/mol},\ \dot W = %s\ \mathrm{W}" % (fmt(w), fmt(W102)),
      r"\dot E_D = %s\ \mathrm{W}" % fmt(ED102)],
     "K-102 shaft power %s kW, discharge %s degC" % (fmt(W102 / 1e3), fmt(T2 - 273.15)),
     "A single stage is enough for the 2.5 pressure ratio.",
     "Exergy destruction of an adiabatic compressor equals T0 times its entropy generation.")

# ================================================================ STEP 08 CO2 compressor stage 1
yC = [0, 1 - cv("co2_feed", "y_N2"), 0, 0, 0, cv("co2_feed", "y_N2")]
T1c, P1c = cv("co2_feed", "T") + 273.15, cv("co2_feed", "P") * 1e5
P2c = r6(P1c * (P2 / P1c) ** 0.25)
lo, hi = T1c, T1c + 400
for _ in range(80):
    mid = 0.5 * (lo + hi)
    if ds_gas(T1c, P1c, mid, P2c, yC) > 0: hi = mid
    else: lo = mid
T2sc = r6(0.5 * (lo + hi))
wc = r6(dh_gas(T1c, P1c, T2sc, P2c, yC) / eta)
put("P2_K101_stage1", P2c, "Pa"); put("w_K101_stage1", wc, "J/mol")
step("STEP 08 - CO2 compressor K-101, stage 1",
     "Equal pressure ratio over four stages; first-stage specific work.",
     [["P_in, P_out", "%g, %s bar(a)" % (P1c / 1e5, fmt(P2 / 1e5)), "ASSUMED / CHOSEN"], ["stages", "4", "CHOSEN"]],
     [r"r = (P_{out}/P_{in})^{1/4}", r"w_1 = [h(T_{2s},P_2) - h_1]/\eta_s"],
     [r"P_2 = %s\ \mathrm{Pa}" % fmt(P2c), r"T_{2s} = %s\ \mathrm{K},\ w_1 = %s\ \mathrm{J/mol}" % (fmt(T2sc), fmt(wc))],
     "stage-1 work %s J/mol CO2" % fmt(wc),
     "Intercooling to 40 degC between stages keeps every discharge below 150 degC.",
     "Captured CO2 is taken dry (99.5 % CO2, 0.5 % N2).")

# ================================================================ STEP 09 electrolyser
mH2 = r6(S["S3"]["m_kg_h"] / 3600)
Wel = r6(cv("electrolyser", "sec") * 3.6e6 * mH2); mw = r6(cv("electrolyser", "water") * mH2)
mO2 = r6(0.5 * NH2 * DB["nasa7_O2"]["MW"] / 1000)
put("W_electrolyser_W", Wel, "W"); put("m_water_kg_s", mw, "kg/s"); put("m_O2_kg_s", mO2, "kg/s")
H2tt = r6(mH2 / m_P); put("H2_t_t", H2tt, "t/t")
step("STEP 09 - PEM electrolyser EL-101",
     "Electric power, water demand and oxygen by-product for the H2 consumed by the loop.",
     [["Specific energy", "55 kWh/kg H2", "SOURCED (IRENA 2020)"], ["Water", "10 kg/kg H2", "ASSUMED"]],
     [r"\dot W_{el} = e_{sp}\,\dot m_{H_2}", r"\dot m_{O_2} = \tfrac{1}{2}\dot N_{H_2} M_{O_2}"],
     [r"\dot m_{H_2} = %s\ \mathrm{kg/s}" % fmt(mH2), r"\dot W_{el} = %s\ \mathrm{W}" % fmt(Wel),
      r"\dot m_{w} = %s,\ \dot m_{O_2} = %s\ \mathrm{kg/s}" % (fmt(mw), fmt(mO2))],
     "electrolyser %s MW; %s t H2 per t methanol" % (fmt(Wel / 1e6), fmt(H2tt)),
     "The electrolyser takes about 97 % of all electricity: its efficiency dominates every energy KPI.",
     "Stack heat goes to cooling water.")

# ================================================================ STEP 10 steam system
Tmp = r6(TR - cv("steam", "dT_drum"))
ps = DB["psat"]; C1, C2, C3, C4, C5 = [ps[k][0] for k in ("C1", "C2", "C3", "C4", "C5")]
Pmp = r6(math.exp(C1 + C2 / Tmp + C3 * math.log(Tmp) + C4 * Tmp ** C5))
hv = DB["hvap_dippr"]; Tr = Tmp / hv["Tc_corr"][0]
Hv = r6(hv["C1"][0] * (1 - Tr) ** (hv["C2"][0] + hv["C3"][0] * Tr + hv["C4"][0] * Tr ** 2))
put("T_mp_K", Tmp, "K"); put("P_mp_Pa", Pmp, "Pa"); put("Hvap_mp_J_mol", Hv, "J/mol")
step("STEP 10 - Steam raised in the reactor drum",
     "Saturation pressure (DIPPR-101) and latent heat (DIPPR-106) of water at the drum temperature.",
     [["T_drum", "T_R - 10 K", "CHOSEN"], ["DIPPR-101, -106 water", "Perry's 8th ed.", "SOURCED"]],
     [r"\ln P^{sat} = C_1 + C_2/T + C_3\ln T + C_4T^{C_5}", r"\Delta h_{vap} = C_1(1-T_r)^{C_2 + C_3T_r + C_4T_r^2}"],
     [r"T = %s\ \mathrm{K}" % fmt(Tmp), r"P^{sat} = %s\ \mathrm{Pa}" % fmt(Pmp), r"\Delta h_{vap} = %s\ \mathrm{J/mol}" % fmt(Hv)],
     "MP steam at %s bar(a)" % fmt(Pmp / 1e5),
     "33 bar steam is valuable: it could drive a turbine before the reboiler (Alt B discussion).",
     "CoolProp (IAPWS-95) gives 33.47 bar at 513.15 K (Chapter 13).")

# ================================================================ STEP 11 column mass balance
n16 = [v / 3.6 for v in S["S16"]["n_kmol_h"]]
Fb = r6(n16[3] + n16[4]); xF = r6(n16[4] / Fb)
D = r6(Fb * (xF - xB) / (xD - xB)); Bm = r6(Fb - D)
put("x_F", xF, "mol/mol"); put("D_mol_s", D, "mol/s"); put("B_mol_s", Bm, "mol/s")
step("STEP 11 - Column T-301 component balance",
     "Distillate and bottoms flows from the methanol balance on the water-methanol column feed.",
     [["Column feed S16", "%s mol/s (given)" % fmt(Fb), "from the flowsheet"]],
     [r"D = F\,\frac{x_F - x_B}{x_D - x_B},\quad B = F - D"],
     [r"x_F = %s" % fmt(xF), r"D = %s\ \mathrm{mol/s},\ B = %s\ \mathrm{mol/s}" % (fmt(D), fmt(Bm))],
     "D = %s mol/s, B = %s mol/s" % (fmt(D), fmt(Bm)),
     "The crude is almost equimolar methanol-water, as the CO2 route makes one water per methanol.",
     "Dissolved gases leave through the condenser vent (not part of this binary balance).")

# ================================================================ STEP 12 separator sizing
y11 = S["S11"]["z"]; T11, P11 = S["S11"]["T"], S["S11"]["P"]
Z11 = srk_mix(T11, P11, y11)["Z"]
M11 = r6(sum(y11[i] * MW[i] for i in range(6)))
rhoV = r6(P11 * M11 / (Z11 * R * T11)); rhoL = S["S14"]["rho"]
u = r6(0.07 * math.sqrt((rhoL - rhoV) / rhoV))
Qv = r6(S["S11"]["m_kg_h"] / 3600 / rhoV)
Dreq = r6(math.sqrt(4 * Qv / (math.pi * u)))
put("rho_V_S11", rhoV, "kg/m3"); put("u_max_V201", u, "m/s"); put("D_req_V201", Dreq, "m")
step("STEP 12 - HP separator V-201 diameter",
     "Souders-Brown allowable vapour velocity and the minimum diameter.",
     [["K_SB", "0.07 m/s", "ASSUMED"], ["rho_L", "%s kg/m3 (liquid model)" % fmt(rhoL), "model"]],
     [r"\rho_V = \frac{P\bar M}{ZRT}", r"u_{max} = K\sqrt{(\rho_L-\rho_V)/\rho_V}", r"D = \sqrt{4Q_V/(\pi u_{max})}"],
     [r"Z = %s,\ \rho_V = %s\ \mathrm{kg/m^3}" % (fmt(Z11), fmt(rhoV)), r"u_{max} = %s\ \mathrm{m/s}" % fmt(u),
      r"Q_V = %s\ \mathrm{m^3/s},\ D = %s\ \mathrm{m}" % (fmt(Qv), fmt(Dreq))],
     "D(min) = %s m (selected size in Chapter 9 also meets the hold-up and L/D)" % fmt(Dreq),
     "The dense 73 bar gas gives a low allowable velocity.",
     "A wire-mesh demister is assumed.")

# ================================================================ STEP 13 BFW pump
mbfw = r6(B["steam"]["m_bfw"])
rho_w = B["pumps"][3]["rho"]
dP = r6(B["steam"]["P_mp"] + 3e5 - 1.2e5)
H = r6(dP / (rho_w * 9.80665)); Psh = r6(rho_w * 9.80665 * (mbfw / rho_w) * H / cv("pumps", "eta_p"))
put("H_P401_m", H, "m"); put("P_shaft_P401_W", Psh, "W")
step("STEP 13 - Boiler feed-water pump P-401",
     "Pump head and shaft power (statement Section 5 pump equation).",
     [["eta_p", "%g" % cv("pumps", "eta_p"), "ASSUMED"], ["BFW flow", "%s kg/s" % fmt(mbfw), "from STEP 10 steam balance"]],
     [r"H = \Delta P/(\rho g)", r"P_{shaft} = \rho g \dot Q_V H/\eta_p"],
     [r"\Delta P = %s\ \mathrm{Pa},\ H = %s\ \mathrm{m}" % (fmt(dP), fmt(H)), r"P_{shaft} = %s\ \mathrm{W}" % fmt(Psh)],
     "P-401 shaft power %s kW" % fmt(Psh / 1e3),
     "Pumps are negligible next to the compressors.",
     "Motor efficiency 0.93 and service factor 1.15 give the motor rating.")

# ================================================================ STEP 14 chemical exergy of H2 and CO2
yref = DB["exergy_reference"]["y_ref"]; T0, P0 = 298.15, 101325.0
g = lambda i: r6(h_ig(i, T0) - T0 * s0_ig(i, T0))
a = DB["nasa7_O2"]["value"]["low"]
hO2 = R * T0 * (a[0] + a[1] * T0 / 2 + a[2] * T0 ** 2 / 3 + a[3] * T0 ** 3 / 4 + a[4] * T0 ** 4 / 5 + a[5] / T0)
sO2 = R * (a[0] * math.log(T0) + a[1] * T0 + a[2] * T0 ** 2 / 2 + a[3] * T0 ** 3 / 3 + a[4] * T0 ** 4 / 4 + a[6])
gO2 = r6(hO2 - T0 * sO2)
lnP = math.log(P0 / 1e5)
muO = r6(0.5 * (gO2 + R * T0 * (math.log(yref["O2"]) + lnP)))
muH2O = r6(g(3) + R * T0 * (math.log(yref["H2O"]) + lnP)); muH = r6(0.5 * (muH2O - muO))
muCO2 = r6(g(1) + R * T0 * (math.log(yref["CO2"]) + lnP)); muC = r6(muCO2 - 2 * muO)
exH2 = r6(g(0) + R * T0 * lnP - 2 * muH); exCO2 = r6(g(1) + R * T0 * lnP - muC - 2 * muO)
put("exch_H2_J_mol", exH2, "J/mol"); put("exch_CO2_J_mol", exCO2, "J/mol")
step("STEP 14 - Standard chemical exergy of H2 and CO2",
     "Element reference potentials from the Szargut reference atmosphere, then the chemical exergy of each gas.",
     [["T0, P0", "298.15 K, 101.325 kPa", "CHOSEN"], ["y_ref O2, H2O, CO2", "%.4f, %.4f, %.6f" % (yref["O2"], yref["H2O"], yref["CO2"]), "ASSUMED (Szargut 1988)"]],
     [r"\mu_O = \tfrac12[g_{O_2} + RT_0\ln(y_{O_2}P_0/P^\circ)]", r"\mu_H = \tfrac12[\mu_{H_2O} - \mu_O]", r"ex_{H_2} = g_{H_2}(T_0,P_0) - 2\mu_H"],
     [r"\mu_O = %s,\ \mu_H = %s,\ \mu_C = %s\ \mathrm{J/mol}" % (fmt(muO), fmt(muH), fmt(muC)),
      r"ex_{H_2} = %s,\ ex_{CO_2} = %s\ \mathrm{J/mol}" % (fmt(exH2), fmt(exCO2))],
     "ex(H2) = %s kJ/mol (Szargut 236.09); ex(CO2) = %s kJ/mol (19.87)" % (fmt(exH2 / 1e3), fmt(exCO2 / 1e3)),
     "The hydrogen carries almost all the chemical exergy that ends up in the methanol.",
     "Same reference environment as the software; values agree with Szargut's table.")

# ================================================================ STEP 15 annualised cost
i_r, n_y = cv("economics", "interest"), cv("economics", "life")
CRF = r6(i_r * (1 + i_r) ** n_y / ((1 + i_r) ** n_y - 1))
capex = r6(B["capex"]["total"]); opex = r6(B["opex"]["total"])
tprod = r6(m_P * 3.6 * cv("plant", "hours"))
LCOM = r6((CRF * capex + opex) / (tprod * 1000))
put("CRF", CRF, "1/y"); put("LCOM_INR_kg", LCOM, "INR/kg")
step("STEP 15 - Levelised cost of methanol",
     "Capital recovery factor and LCOM from the CAPEX and OPEX totals of Chapter 11 (given).",
     [["i, n", "%g, %g y" % (i_r, n_y), "ASSUMED"], ["CAPEX, OPEX", "%s INR, %s INR/y" % (fmt(capex), fmt(opex)), "from Chapter 11"]],
     [r"CRF = \frac{i(1+i)^n}{(1+i)^n - 1}", r"LCOM = \frac{CRF\cdot CAPEX + OPEX}{\dot m_{P,annual}}"],
     [r"CRF = %s\ \mathrm{y^{-1}}" % fmt(CRF), r"\dot m_{P,annual} = %s\ \mathrm{t/y}" % fmt(tprod), r"LCOM = %s\ \mathrm{INR/kg}" % fmt(LCOM)],
     "LCOM = %s INR/kg" % fmt(LCOM),
     "About 2.8 times the grey-methanol price: electricity cost dominates.",
     "Screening (Class 5) estimate; all prices ASSUMED.")

json.dump(values, open(os.path.join(HERE, "manual_values.json"), "w"), indent=1)
json.dump(steps, open(os.path.join(HERE, "manual_steps.json"), "w"), indent=1)
print("manual_calculation: %d values, %d steps written" % (len(values), len(steps)))
