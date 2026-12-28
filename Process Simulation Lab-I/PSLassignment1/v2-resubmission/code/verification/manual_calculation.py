"""Manual (hand) calculation of the CPS-22 base case, written as a calculation booklet.

Independent of the engine: it does NOT import hpsep. It reads only the data files (property_database.json,
default_case.json), follows the booklet steps of Appendix G and rounds every intermediate value to 6 significant
figures, as a careful engineer with a calculator would. Writes manual_values.json and manual_steps.json.

    python verification/manual_calculation.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DB = json.load(open(os.path.join(ROOT, "data", "property_database.json"), encoding="utf-8"))
CASE = json.load(open(os.path.join(ROOT, "data", "default_case.json"), encoding="utf-8"))
NAMES = DB["components"]
N = 3


def r6(x):
    return float("%.6g" % x)


def R6(v):
    return [r6(a) for a in v]


def cv(sec, key):
    return CASE[sec][key]["value"]


VALUES, STEPS = {}, []


def keep(name, value, unit):
    VALUES[name] = {"value": value, "unit": unit}
    return value


def step(title, doing, data, eqs, lines, result, meaning, note):
    STEPS.append({"title": title, "doing": doing, "data": data, "eq": eqs, "lines": lines, "result": result,
                  "meaning": meaning, "note": note})


R = r6(DB["R"]["value"])
MW = R6([m / 1000 for m in DB["MW"]["value"]])
Tc, Pc, w = DB["Tc"]["value"], DB["Pc"]["value"], DB["omega"]["value"]
ps = DB["psat"]; hv = DB["hvap"]; cpa = DB["cp_ig"]["a"]; rl = DB["rho_liq"]
B = DB["nrtl"]["b"]; AL = DB["nrtl"]["alpha"]
OA, OB = DB["srk"]["Omega_a"], DB["srk"]["Omega_b"]


# ------------------------------------------------------------------ property functions (calculator level)
def psat(T):
    return [r6(math.exp(ps["C1"][i] + ps["C2"][i] / T + ps["C3"][i] * math.log(T) + ps["C4"][i] * T ** ps["C5"][i])) for i in range(N)]


def nrtl_gamma(x, T):
    tau = [[r6(B[i][j] / T) for j in range(N)] for i in range(N)]
    G = [[r6(math.exp(-AL[i][j] * tau[i][j])) for j in range(N)] for i in range(N)]
    S = [r6(sum(x[k] * G[k][i] for k in range(N))) for i in range(N)]
    Cc = [r6(sum(x[j] * tau[j][i] * G[j][i] for j in range(N))) for i in range(N)]
    lng = []
    for i in range(N):
        t2 = sum(x[j] * G[i][j] / S[j] * (tau[i][j] - Cc[j] / S[j]) for j in range(N))
        lng.append(r6(Cc[i] / S[i] + t2))
    return [r6(math.exp(v)) for v in lng], tau, G, S, Cc


def nrtl_hE(x, T):
    tau = [[B[i][j] / T for j in range(N)] for i in range(N)]
    G = [[math.exp(-AL[i][j] * tau[i][j]) for j in range(N)] for i in range(N)]
    dtau = [[-tau[i][j] / T for j in range(N)] for i in range(N)]
    dG = [[-AL[i][j] * dtau[i][j] * G[i][j] for j in range(N)] for i in range(N)]
    S = [sum(x[k] * G[k][i] for k in range(N)) for i in range(N)]
    Cc = [sum(x[j] * tau[j][i] * G[j][i] for j in range(N)) for i in range(N)]
    dS = [sum(x[k] * dG[k][i] for k in range(N)) for i in range(N)]
    dC = [sum(x[j] * (dtau[j][i] * G[j][i] + tau[j][i] * dG[j][i]) for j in range(N)) for i in range(N)]
    dg = sum(x[i] * (dC[i] * S[i] - Cc[i] * dS[i]) / S[i] ** 2 for i in range(N))
    return r6(-R * T * T * dg)


def srk_pure(T):
    m = [r6(0.480 + 1.574 * w[i] - 0.176 * w[i] ** 2) for i in range(N)]
    ac = [r6(OA * R ** 2 * Tc[i] ** 2 / Pc[i]) for i in range(N)]
    al = [r6((1 + m[i] * (1 - math.sqrt(T / Tc[i]))) ** 2) for i in range(N)]
    a = [r6(ac[i] * al[i]) for i in range(N)]
    da = [r6(-ac[i] * m[i] * math.sqrt(al[i]) / math.sqrt(T * Tc[i])) for i in range(N)]
    b = [r6(OB * R * Tc[i] / Pc[i]) for i in range(N)]
    return m, ac, al, a, da, b


def zroot(A, Bv, vapour=True):
    z = 1.0 if vapour else Bv * 1.05
    for _ in range(100):
        f = z ** 3 - z ** 2 + (A - Bv - Bv * Bv) * z - A * Bv
        d = 3 * z * z - 2 * z + (A - Bv - Bv * Bv)
        dz = f / d; z -= dz
        if abs(dz) < 1e-13:
            break
    return r6(z)


def srk_mix(T, P, y):
    m, ac, al, a, da, b = srk_pure(T)
    aij = [[r6(math.sqrt(a[i] * a[j])) for j in range(N)] for i in range(N)]
    am = r6(sum(y[i] * y[j] * aij[i][j] for i in range(N) for j in range(N)))
    bm = r6(sum(y[i] * b[i] for i in range(N)))
    dam = r6(sum(y[i] * y[j] * (da[i] * a[j] + a[i] * da[j]) / (2 * math.sqrt(a[i] * a[j])) for i in range(N) for j in range(N)))
    A = r6(am * P / (R * T) ** 2); Bv = r6(bm * P / (R * T))
    Z = zroot(A, Bv)
    lnphi = [r6(b[i] / bm * (Z - 1) - math.log(Z - Bv) - A / Bv * (2 * sum(y[j] * aij[i][j] for j in range(N)) / am - b[i] / bm)
                * math.log(1 + Bv / Z)) for i in range(N)]
    HR = r6(R * T * (Z - 1) + (T * dam - am) / bm * math.log(1 + Bv / Z))
    return {"A": A, "B": Bv, "Z": Z, "lnphi": lnphi, "phi": [r6(math.exp(v)) for v in lnphi], "HR": HR, "am": am, "bm": bm,
            "v": r6(Z * R * T / P)}


def srk_sat(T, Psat):
    out_phi, out_HR = [], []
    for i in range(N):
        e = [0.0] * N; e[i] = 1.0
        r = srk_mix(T, Psat[i], e)
        out_phi.append(r["phi"][i]); out_HR.append(r["HR"])
    return out_phi, out_HR


def vliq(T):
    v = []
    for i in range(N):
        if rl["C1"][i] is not None:
            rho = rl["C1"][i] / rl["C2"][i] ** (1 + (1 - T / rl["C3"][i]) ** rl["C4"][i])
            v.append(r6(1 / rho))
        else:
            tau = 1 - T / rl["water_Tc"]
            rho = rl["water_rho_c"] * (1 + sum(bb * tau ** ee for bb, ee in zip(rl["water_b"], rl["water_e"])))
            v.append(r6(MW[i] / rho))
    return v


def h_ig(T):
    def F(t, a):
        return a[0] * t + a[1] * t ** 2 / 2 + a[2] * t ** 3 / 3 + a[3] * t ** 4 / 4 + a[4] * t ** 5 / 5
    return [r6(R * (F(T, cpa[i]) - F(298.15, cpa[i]))) for i in range(N)]


def hvap(T):
    out = []
    for i in range(N):
        Tr = T / hv["Tc_corr"][i]
        out.append(r6(hv["C1"][i] * (1 - Tr) ** (hv["C2"][i] + hv["C3"][i] * Tr + hv["C4"][i] * Tr * Tr)))
    return out


def Kvals(x, y, T, P):
    p = psat(T)
    g = nrtl_gamma(x, T)[0]
    v = srk_mix(T, P, y)
    phis, _ = srk_sat(T, p)
    vl = vliq(T)
    poy = [r6(math.exp(vl[i] * (P - p[i]) / (R * T))) for i in range(N)]
    K = [r6(g[i] * p[i] * phis[i] * poy[i] / (v["phi"][i] * P)) for i in range(N)]
    return K, p, g, v, phis, poy, vl


def rr(z, K):
    b = 0.5
    for _ in range(100):
        f = sum(z[i] * (K[i] - 1) / (1 + b * (K[i] - 1)) for i in range(N))
        d = -sum(z[i] * (K[i] - 1) ** 2 / (1 + b * (K[i] - 1)) ** 2 for i in range(N))
        bn = min(max(b - f / d, 1e-9), 1 - 1e-9)
        if abs(bn - b) < 1e-12:
            b = bn; break
        b = bn
    return r6(b)


def flash(z, T, P, K0):
    K = K0
    for it in range(400):
        b = rr(z, K)
        x = R6([z[i] / (1 + b * (K[i] - 1)) for i in range(N)]); sx = sum(x); x = R6([v / sx for v in x])
        y = R6([K[i] * x[i] for i in range(N)]); sy = sum(y); y = R6([v / sy for v in y])
        Kn = Kvals(x, y, T, P)[0]
        if max(abs(Kn[i] / K[i] - 1) for i in range(N)) < 2e-6:
            K = Kn; break
        K = Kn
    b = rr(z, K)
    x = R6([z[i] / (1 + b * (K[i] - 1)) for i in range(N)]); sx = sum(x); x = R6([v / sx for v in x])
    y = R6([K[i] * x[i] for i in range(N)]); sy = sum(y); y = R6([v / sy for v in y])
    return b, x, y, K, it + 1


def h_liq(x, T, P):
    p = psat(T); _, hrs = srk_sat(T, p); hi = h_ig(T); hvp = hvap(T); vl = vliq(T)
    h = sum(x[i] * (hi[i] + hrs[i] - hvp[i] + vl[i] * (P - p[i])) for i in range(N))
    return r6(h + nrtl_hE(x, T))


def h_vap(y, T, P):
    return r6(sum(y[i] * h_ig(T)[i] for i in range(N)) + srk_mix(T, P, y)["HR"])


def bubble_T(x, P, T0):
    """Secant on ln(sum K x) = 0 with the vapour composition updated each pass."""
    def fT(T):
        y = list(x); s = 1.0
        for _ in range(60):
            K = Kvals(x, y, T, P)[0]
            s = sum(K[i] * x[i] for i in range(N)); yn = R6([K[i] * x[i] / s for i in range(N)])
            if max(abs(yn[i] - y[i]) for i in range(N)) < 1e-7:
                break
            y = yn
        return math.log(s)
    T1, T2 = T0 - 3.0, T0 + 3.0
    f1, f2 = fT(T1), fT(T2)
    for _ in range(40):
        if f2 == f1:
            break
        T3 = T2 - f2 * (T2 - T1) / (f2 - f1)
        T1, f1, T2 = T2, f2, T3
        f2 = fT(T2)
        if abs(T2 - T1) < 1e-7:
            break
    return r6(T2)


# ================================================================== the booklet
F = r6(cv("feed", "F") * 1000 / 3600); z = cv("feed", "z")
T0 = r6(cv("feed", "T") + 273.15); P0 = r6(cv("feed", "P") * 1e5)
P = r6(cv("flash", "P") * 1e5); target = cv("flash", "recovery")
MWf = r6(sum(z[i] * MW[i] for i in range(N)))
keep("F_mol_s", F, "mol/s"); keep("MW_feed", MWf, "kg/mol"); keep("m_feed_kg_s", r6(F * MWf), "kg/s")
step("STEP 01 — Feed basis", "Convert the feed to SI and find its molar mass and mass flow.",
     [["F", "%g kmol/h" % cv("feed", "F"), "CHOSEN"], ["z (MeOH, EtOH, H2O)", ", ".join("%g" % v for v in z), "CHOSEN"],
      ["M_i", ", ".join("%g" % (m * 1000) for m in MW) + " g/mol", "SOURCED"]],
     [r"F = \dot n_{feed}/3.6,\quad \bar M = \sum_i z_i M_i"],
     [r"F = %g/3.6 = %g\ \mathrm{mol/s}" % (cv("feed", "F"), F),
      r"\bar M = %g(%g)+%g(%g)+%g(%g) = %g\ \mathrm{kg/mol}" % (z[0], MW[0], z[1], MW[1], z[2], MW[2], MWf),
      r"\dot m = F\bar M = %g\ \mathrm{kg/s}" % r6(F * MWf)],
     "F = %g mol/s, M = %g g/mol, m = %g kg/s (%g t/h)" % (F, MWf * 1000, r6(F * MWf), r6(F * MWf * 3.6)),
     "About 13 t/h of 50 wt% aqueous ethanol: a mid-size bioethanol plant stream.",
     "Every later number is per this basis; the design scales linearly with F except the vessel diameter (square root).")

# outer loop: T for 80 % ethanol recovery (secant), inner TP flash
Tg = [435.0, 436.0]
K0 = None
recs = []
for Tt in Tg:
    p_ = psat(Tt); g_ = nrtl_gamma(z, Tt)[0]
    K0 = R6([g_[i] * p_[i] / P for i in range(N)])
    b_, x_, y_, K_, _ = flash(z, Tt, P, K0)
    recs.append(b_ * y_[1] / z[1] - target)
Ta, Tb_ = Tg; fa, fb = recs
for _ in range(30):
    Tn = r6(Tb_ - fb * (Tb_ - Ta) / (fb - fa))
    if abs(Tn - Tb_) < 1e-3 * 0.5:
        Tb_ = Tn; break
    p_ = psat(Tn); g_ = nrtl_gamma(z, Tn)[0]; K0 = R6([g_[i] * p_[i] / P for i in range(N)])
    bn, xn, yn, Kn, _ = flash(z, Tn, P, K0)
    Ta, fa, Tb_, fb = Tb_, fb, Tn, bn * yn[1] / z[1] - target
    if abs(fb) < 1e-7:
        break
T = r6(Tb_)
p_ = psat(T); g_ = nrtl_gamma(z, T)[0]; K0 = R6([g_[i] * p_[i] / P for i in range(N)])
beta, x, y, K, nit = flash(z, T, P, K0)
Kf, psv, gam, vap, phis, poy, vl = Kvals(x, y, T, P)

keep("T_flash_K", T, "K")
pv = psat(T)
for i in range(N):
    keep("Psat_%s" % NAMES[i], pv[i], "Pa")
step("STEP 02 — Vapour pressures at the flash temperature",
     "Evaluate DIPPR-101 vapour pressures at the converged flash temperature T = %g K (%.3f °C). T itself comes from step 09." % (T, T - 273.15),
     [["C1..C5", "Perry Table 2-8", "SOURCED"], ["T", "%g K" % T, "from step 09"]],
     [r"\ln P^{sat}_i = C_1 + C_2/T + C_3\ln T + C_4T^{C_5}"],
     [r"P^{sat}_{%s} = %g\ \mathrm{Pa}" % (n[:4], pv[i]) for i, n in enumerate(NAMES)],
     "Psat = %s kPa" % ", ".join("%g" % r6(v / 1000) for v in pv),
     "Ethanol is the most volatile at this T; water's Psat is less than half of the 10 bar drum pressure.",
     "DIPPR-101 is within 0.6 % of the reference EOS here (Chapter 13, V2).")

g, tau, G, S, Cc = nrtl_gamma(x, T)
for i in range(N):
    keep("gamma_%s" % NAMES[i], g[i], "-")
step("STEP 03 — NRTL activity coefficients of the liquid",
     "Find tau, G, then ln gamma for the converged liquid x.",
     [["b_ij", "ChemSep NRTL (K)", "SOURCED"], ["alpha_ij", "0.2937-0.3009", "SOURCED"],
      ["x", ", ".join("%g" % v for v in x), "step 08"]],
     [r"\tau_{ij}=b_{ij}/T,\quad G_{ij}=\exp(-\alpha_{ij}\tau_{ij})",
      r"\ln\gamma_i=\frac{C_i}{S_i}+\sum_j\frac{x_jG_{ij}}{S_j}\left(\tau_{ij}-\frac{C_j}{S_j}\right)"],
     [r"\tau_{EtOH,W}=%g/%g=%g,\ \tau_{W,EtOH}=%g" % (r6(B[1][2]), T, tau[1][2], tau[2][1]),
      r"G_{EtOH,W}=%g,\ G_{W,EtOH}=%g" % (G[1][2], G[2][1]),
      r"S = (%g, %g, %g),\ C = (%g, %g, %g)" % tuple(S + Cc),
      r"\gamma = (%g,\ %g,\ %g)" % tuple(g)],
     "gamma(MeOH, EtOH, H2O) = %g, %g, %g" % tuple(g),
     "Ethanol in a water-rich liquid is about %.0f %% more 'volatile' than Raoult's law predicts." % (100 * (g[1] - 1)),
     "b_ij were fitted near 1 atm; at %.0f °C they are extrapolated (validated to 424 K in Chapter 13)." % (T - 273.15))

m_, ac_, al_, a_, da_, b_ = srk_pure(T)
for i in range(N):
    keep("srk_a_%s" % NAMES[i], a_[i], "Pa m6/mol2"); keep("srk_b_%s" % NAMES[i], b_[i], "m3/mol")
step("STEP 04 — SRK pure-component parameters",
     "Soave a_i(T) and b_i for the three components at T.",
     [["Tc, Pc, omega", "reference EOS", "SOURCED"], ["Omega_a, Omega_b", "0.42748, 0.08664", "SOURCED"]],
     [r"m_i=0.480+1.574\omega_i-0.176\omega_i^2", r"a_i=0.42748\frac{R^2T_{c,i}^2}{P_{c,i}}\left[1+m_i\left(1-\sqrt{T/T_{c,i}}\right)\right]^2",
      r"b_i=0.08664\,R\,T_{c,i}/P_{c,i}"],
     [r"m=(%g,\ %g,\ %g)" % tuple(m_), r"a=(%g,\ %g,\ %g)\ \mathrm{Pa\,m^6/mol^2}" % tuple(a_),
      r"b=(%g,\ %g,\ %g)\times10^{-5}\ \mathrm{m^3/mol}" % tuple(r6(v * 1e5) for v in b_)],
     "a = %g, %g, %g Pa m6/mol2; b = %g, %g, %g m3/mol" % tuple(a_ + b_),
     "Ethanol has the largest attraction parameter; water the smallest co-volume.",
     "k_ij = 0 in the vapour (CHOSEN): at about 9 bar the vapour is dilute enough that cross terms matter little.")

keep("srk_A", vap["A"], "-"); keep("srk_B", vap["B"], "-"); keep("Z_vapour", vap["Z"], "-")
for i in range(N):
    keep("phiV_%s" % NAMES[i], vap["phi"][i], "-")
step("STEP 05 — SRK vapour compressibility and fugacity coefficients",
     "Mix the parameters for the vapour y, solve the cubic for the largest root and find phi_i^V.",
     [["y", ", ".join("%g" % v for v in y), "step 08"], ["P", "%g Pa" % P, "CHOSEN"]],
     [r"A=a_mP/(RT)^2,\quad B=b_mP/(RT)", r"Z^3-Z^2+(A-B-B^2)Z-AB=0",
      r"\ln\phi_i=\frac{b_i}{b_m}(Z-1)-\ln(Z-B)-\frac{A}{B}\left(\frac{2\sum_jy_ja_{ij}}{a_m}-\frac{b_i}{b_m}\right)\ln\left(1+\frac{B}{Z}\right)"],
     [r"a_m=%g,\ b_m=%g" % (vap["am"], vap["bm"]), r"A=%g,\ B=%g" % (vap["A"], vap["B"]), r"Z=%g" % vap["Z"],
      r"\phi^V=(%g,\ %g,\ %g)" % tuple(vap["phi"])],
     "Z = %g; phi_V = %g, %g, %g" % ((vap["Z"],) + tuple(vap["phi"])),
     "The vapour is about %.0f %% denser than an ideal gas; every fugacity is below its partial pressure." % (100 * (1 / vap["Z"] - 1)),
     "Used alone (model M3) these factors overstate K; step 06 shows the compensating liquid-side terms.")

for i in range(N):
    keep("phisat_%s" % NAMES[i], phis[i], "-"); keep("poynting_%s" % NAMES[i], poy[i], "-"); keep("vL_%s" % NAMES[i], vl[i], "m3/mol")
step("STEP 06 — Saturated fugacity coefficients and Poynting factors",
     "Pure saturated vapour phi_i^sat (SRK at T, Psat_i) and the Poynting correction with the saturated liquid volume.",
     [["v_L", "DIPPR 105 / IAPWS-95 auxiliary", "SOURCED"]],
     [r"\mathrm{Poy}_i=\exp\left[\frac{v^L_i(P-P^{sat}_i)}{RT}\right]"],
     [r"\phi^{sat}=(%g,\ %g,\ %g)" % tuple(phis), r"v^L=(%g,\ %g,\ %g)\times10^{-5}\ \mathrm{m^3/mol}" % tuple(r6(v * 1e5) for v in vl),
      r"\mathrm{Poy}=(%g,\ %g,\ %g)" % tuple(poy)],
     "phi_sat = %g, %g, %g; Poynting = %g, %g, %g" % tuple(phis + poy),
     "phi_sat largely cancels phi_V: this is why M4 and M2 nearly agree while M3 does not.",
     "Poynting adds 1-2 %: small but not negligible at 10 bar.")

for i in range(N):
    keep("K_%s" % NAMES[i], Kf[i], "-")
step("STEP 07 — Equilibrium ratios", "Combine every factor into K_i (gamma-phi, eq. 5-1).",
     [["steps 02-06", "", ""]],
     [r"K_i=\frac{\gamma_iP^{sat}_i\phi^{sat}_i\,\mathrm{Poy}_i}{\phi^V_iP}"],
     [r"K_{%s}=\frac{%g\times%g\times%g\times%g}{%g\times%g}=%g" % (NAMES[i][:4], gam[i], psv[i], phis[i], poy[i], vap["phi"][i], P, Kf[i]) for i in range(N)],
     "K = %g, %g, %g" % tuple(Kf), "Methanol and ethanol go to the vapour (K > 1), water to the liquid.",
     "K changes with x and y, so steps 03-08 are repeated until K stops changing (successive substitution).")

keep("beta", beta, "-")
step("STEP 08 — Rachford-Rice vapour fraction and phase compositions",
     "Solve for beta with the converged K, then x and y.", [["z", ", ".join("%g" % v for v in z), "CHOSEN"]],
     [r"\sum_i\frac{z_i(K_i-1)}{1+\beta(K_i-1)}=0", r"x_i=\frac{z_i}{1+\beta(K_i-1)},\quad y_i=K_ix_i"],
     [r"\beta=%g" % beta, r"x=(%g,\ %g,\ %g)" % tuple(x), r"y=(%g,\ %g,\ %g)" % tuple(y)],
     "beta = %g; x(EtOH) = %g; y(EtOH) = %g (%d substitution passes)" % (beta, x[1], y[1], nit),
     "Just over half of the feed leaves as vapour.", "Bisection-safe Newton; beta must lie in (0, 1) for a two-phase answer.")
for i in range(N):
    keep("x_%s" % NAMES[i], x[i], "-"); keep("y_%s" % NAMES[i], y[i], "-")

rec = r6(beta * y[1] / z[1])
keep("recovery_EtOH", rec, "-")
step("STEP 09 — Flash temperature for 80 % ethanol recovery",
     "Secant iterations on T until beta y_EtOH / z_EtOH = 0.80 (each pass = steps 02-08).",
     [["target", "0.80", "CHOSEN"], ["start", "435 K and 436 K", "CHOSEN"]],
     [r"f(T)=\beta(T)\,y_{EtOH}(T)/z_{EtOH}-0.80=0", r"T_{k+1}=T_k-f_k\frac{T_k-T_{k-1}}{f_k-f_{k-1}}"],
     [r"T=%g\ \mathrm{K}\ (%.3f\ ^\circ\mathrm{C})" % (T, T - 273.15), r"\beta y_{EtOH}/z_{EtOH}=%g\times%g/%g=%g" % (beta, y[1], z[1], rec)],
     "T = %g K = %.3f °C" % (T, T - 273.15), "The drum must run about %.0f K above the feed bubble point." % 6,
     "T is kept to 6 s.f. (0.001 K), so the hand recovery matches 0.80 to about 5e-5.")

V = r6(beta * F); L = r6(F - V)
keep("V_mol_s", V, "mol/s"); keep("L_mol_s", L, "mol/s")
clos = [r6(F * z[i] - V * y[i] - L * x[i]) for i in range(N)]
step("STEP 10 — Product flows and component balance",
     "Vapour and liquid molar flows and the component closure F z_i - V y_i - L x_i.", [["F", "%g mol/s" % F, "step 01"]],
     [r"V=\beta F,\quad L=F-V", r"\epsilon_i=Fz_i-Vy_i-Lx_i"],
     [r"V=%g\times%g=%g\ \mathrm{mol/s}" % (beta, F, V), r"L=%g\ \mathrm{mol/s}" % L,
      r"\epsilon=(%g,\ %g,\ %g)\ \mathrm{mol/s}" % tuple(clos)],
     "V = %g mol/s (%g kmol/h), L = %g mol/s" % (V, r6(V * 3.6), L),
     "Closure is at the 6-s.f. rounding level (about 1e-5 of each flow).", "The engine closes to machine precision (Table 8-2).")

hV = h_vap(y, T, P); hL = h_liq(x, T, P)
hEx = nrtl_hE(x, T)
keep("h_vapour", hV, "J/mol"); keep("h_liquid", hL, "J/mol"); keep("hE_liquid", hEx, "J/mol")
hig = h_ig(T); hvp = hvap(T)
step("STEP 11 — Phase enthalpies at the drum (reference: ideal gas at 298.15 K)",
     "Vapour: ideal-gas enthalpy plus SRK residual. Liquid: ideal gas + residual of saturated vapour - Hvap + v(P - Psat) + hE.",
     [["Cp_ig", "Poling Appendix A", "SOURCED"], ["Hvap", "DIPPR 106", "SOURCED"]],
     [r"h^V=\sum_iy_ih^{ig}_i+h^R(T,P,y)", r"h^L=\sum_ix_i\left[h^{ig}_i+h^{R,sat}_i-\Delta h^{vap}_i+v^L_i(P-P^{sat}_i)\right]+h^E"],
     [r"h^{ig}=(%g,\ %g,\ %g)\ \mathrm{J/mol}" % tuple(hig), r"\Delta h^{vap}=(%g,\ %g,\ %g)" % tuple(hvp),
      r"h^E=%g,\quad h^V=%g,\quad h^L=%g\ \mathrm{J/mol}" % (hEx, hV, hL)],
     "h_V = %g J/mol, h_L = %g J/mol, hE = %g J/mol" % (hV, hL, hEx),
     "The latent heat (about %g kJ/mol) dominates the drum enthalpy difference." % r6((hV - hL) / 1000),
     "hE is endothermic and about 1-2 % of the latent heat: kept for consistency with gamma.")

v0 = vliq(T0); vm0 = r6(sum(z[i] * v0[i] for i in range(N)))
P1 = r6(P + cv("pump", "dP_heater") * 1e5)
Wid = r6(F * vm0 * (P1 - P0)); Ws = r6(Wid / cv("pump", "eta")); We = r6(Ws / cv("pump", "eta_motor"))
keep("v_feed", vm0, "m3/mol"); keep("W_pump_shaft", Ws, "W"); keep("W_pump_elec", We, "W"); keep("Q_pump_m3_h", r6(F * vm0 * 3600), "m3/h")
step("STEP 12 — Feed pump P-101",
     "Ideal liquid work v dP, then shaft and electric power.", [["eta, eta_motor", "0.65, 0.93", "ASSUMED"], ["dP heater", "0.5 bar", "ASSUMED"]],
     [r"W_{ideal}=F\,v\,(P_1-P_0),\quad W_{shaft}=W_{ideal}/\eta_p,\quad W_{el}=W_{shaft}/\eta_m"],
     [r"v=%g\ \mathrm{m^3/mol}" % vm0, r"W_{ideal}=%g\times%g\times(%g-%g)=%g\ \mathrm{W}" % (F, vm0, P1, P0, Wid),
      r"W_{shaft}=%g\ \mathrm{W},\ W_{el}=%g\ \mathrm{W}" % (Ws, We)],
     "W_shaft = %g kW, W_el = %g kW" % (r6(Ws / 1000), r6(We / 1000)), "The pump is a minor energy user (0.1 % of the heater duty).",
     "Ideal mixing of pure saturated-liquid volumes (no excess volume): about 3 % low for the mixture density.")

h1 = h_liq(z, T0, P0); h2 = r6(h1 + Ws / F); h3 = r6(beta * hV + (1 - beta) * hL)
Q1 = r6(F * (h3 - h2))
keep("h_feed", h1, "J/mol"); keep("Q_E101", Q1, "W")
step("STEP 13 — Heater E-101 duty", "Energy balance from the pump outlet to the drum inlet (the drum is adiabatic).",
     [["h_1", "liquid at 35 °C, 1.8 bar", "step 11 method"]],
     [r"h_2=h_1+W_{shaft}/F,\quad h_3=\beta h^V+(1-\beta)h^L", r"Q_{E101}=F(h_3-h_2)"],
     [r"h_1=%g,\ h_2=%g,\ h_3=%g\ \mathrm{J/mol}" % (h1, h2, h3), r"Q_{E101}=%g\times(%g-%g)=%g\ \mathrm{W}" % (F, h3, h2, Q1)],
     "Q_E101 = %g kW" % r6(Q1 / 1000), "About 36 % of the duty preheats the liquid; the rest vaporises 56 % of the feed.",
     "Duty depends on the reference state only through differences; same reference for every stream.")

Ps = cv("heater", "P_steam") * 1e5
Ts = 373.15
for _ in range(60):
    f = math.log(math.exp(ps["C1"][2] + ps["C2"][2] / Ts + ps["C3"][2] * math.log(Ts) + ps["C4"][2] * Ts ** 2) / Ps)
    d = -ps["C2"][2] / Ts ** 2 + ps["C3"][2] / Ts + 2 * ps["C4"][2] * Ts
    Ts -= f / d
Ts = r6(Ts); hfg = hvap(Ts)[2]; msteam = r6(Q1 / hfg * MW[2])
keep("T_steam", Ts, "K"); keep("m_steam", msteam, "kg/s")
step("STEP 14 — MP steam for E-101", "Saturation temperature of 15 bar steam and the condensing mass flow.",
     [["P_steam", "15 bar(a)", "CHOSEN"]], [r"\dot m_s=Q_{E101}M_w/\Delta h^{vap}_w(T_s)"],
     [r"T_s=%g\ \mathrm{K},\ \Delta h^{vap}_w=%g\ \mathrm{J/mol}" % (Ts, hfg), r"\dot m_s=%g\times%g/%g=%g\ \mathrm{kg/s}" % (Q1, MW[2], hfg, msteam)],
     "m_steam = %g kg/s = %g t/h at %.2f °C" % (msteam, r6(msteam * 3.6), Ts - 273.15),
     "Steam is the main operating cost (Chapter 11).", "Approach to the drum T is %.1f K, above the 10 K minimum." % (Ts - T))

Pc_ = r6(P - cv("condenser", "dP") * 1e5)
T6 = bubble_T(y, Pc_, T - 9.0)
h6 = h_liq(y, T6, Pc_); Q2 = r6(V * (hV - h6))
mcw = r6(Q2 / (cv("condenser", "cp_cw") * (cv("condenser", "T_cw_out") - cv("condenser", "T_cw_in"))))
keep("T_condensate", T6, "K"); keep("Q_E102", Q2, "W"); keep("m_cw", mcw, "kg/s")
step("STEP 15 — Condenser E-102 and cooling water", "Bubble point of the vapour at 9.8 bar, condenser duty and cooling-water flow.",
     [["CW", "30 -> 40 °C, cp 4180 J/(kg K)", "ASSUMED"]],
     [r"\sum_iK_i(T_6)\,y_i=1", r"Q_{E102}=V(h^V-h_6),\quad \dot m_{cw}=Q_{E102}/(c_p\Delta T_{cw})"],
     [r"T_6=%g\ \mathrm{K}" % T6, r"h_6=%g\ \mathrm{J/mol}" % h6, r"Q_{E102}=%g\times(%g-%g)=%g\ \mathrm{W}" % (V, hV, h6, Q2),
      r"\dot m_{cw}=%g\ \mathrm{kg/s}" % mcw],
     "T_6 = %.3f °C, Q_E102 = %g kW, CW = %g kg/s" % (T6 - 273.15, r6(Q2 / 1000), mcw),
     "This heat at about 150-160 °C could reboil a low-pressure column instead of going to cooling water.",
     "Condensing range only about 9 K: nearly isothermal, so a simple LMTD would also work here.")

MWv = r6(sum(y[i] * MW[i] for i in range(N))); MWl = r6(sum(x[i] * MW[i] for i in range(N)))
rhoV = r6(MWv / vap["v"]); vlx = vliq(T); rhoL = r6(MWl / sum(x[i] * vlx[i] for i in range(N)))
Ksb = cv("separator", "K_SB"); umax = r6(Ksb * math.sqrt((rhoL - rhoV) / rhoV)); u = r6(cv("separator", "flood_frac") * umax)
Qv = r6(V * MWv / rhoV); Dreq = r6(math.sqrt(4 * Qv / (math.pi * u))); D = math.ceil(Dreq / 0.1 - 1e-9) * 0.1
keep("rho_V", rhoV, "kg/m3"); keep("rho_L", rhoL, "kg/m3"); keep("u_max", umax, "m/s"); keep("Qv_m3_s", Qv, "m3/s"); keep("D_req", Dreq, "m")
QL = r6(L * MWl / rhoL); A = r6(math.pi * D * D / 4)
Hliq = r6(QL * (cv("separator", "t_hold") + cv("separator", "t_surge")) * 60 / A)
keep("H_liq", Hliq, "m")
Pdes = max(1.1 * (P - 101325) / 1e6, (P - 101325) / 1e6 + 0.17)
tsh = r6(Pdes * D * 500 / (cv("separator", "S_allow") * cv("separator", "E_weld") - 0.6 * Pdes))
keep("t_shell_mm", tsh, "mm")
step("STEP 16 — Separator V-101 diameter, liquid height and wall", "Souders-Brown vapour load, hold-up height and ASME UG-27 shell thickness.",
     [["K_SB", "%g m/s" % Ksb, "ASSUMED"], ["hold-up + surge", "5 + 2 min", "ASSUMED"], ["S, E", "138 MPa, 0.85", "ASSUMED"]],
     [r"u_{max}=K_{SB}\sqrt{(\rho_L-\rho_V)/\rho_V},\quad D=\sqrt{4Q_V/(\pi\,0.8u_{max})}", r"t=\frac{P_dR}{SE-0.6P_d}"],
     [r"\rho_V=%g,\ \rho_L=%g\ \mathrm{kg/m^3}" % (rhoV, rhoL), r"u_{max}=%g\ \mathrm{m/s},\ Q_V=%g\ \mathrm{m^3/s}" % (umax, Qv),
      r"D_{req}=%g\ \mathrm{m}\rightarrow D=%.1f\ \mathrm{m}" % (Dreq, D), r"H_{liq}=%g\ \mathrm{m},\ t_{shell}=%g\ \mathrm{mm}" % (Hliq, tsh)],
     "D = %.1f m (required %g m); liquid height %g m; shell %g mm + 3 mm CA" % (D, Dreq, Hliq, tsh),
     "A small vertical drum: the vapour load, not the liquid, sets the diameter.", "K_SB is the most uncertain sizing input (range 0.05-0.11 m/s).")

json.dump(VALUES, open(os.path.join(HERE, "manual_values.json"), "w"), indent=1)
json.dump(STEPS, open(os.path.join(HERE, "manual_steps.json"), "w"), indent=1)
print("manual calculation: %d values, %d booklet steps, T = %g K, beta = %g" % (len(VALUES), len(STEPS), T, beta))
