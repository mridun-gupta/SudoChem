"""Writes data/default_case.json: the ENERGY-008 design basis. Every input carries value, unit, status and note."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def v(value, unit, status, note, lo=None, hi=None):
    d = {"value": value, "unit": unit, "status": status, "note": note}
    if lo is not None:
        d["range"] = [lo, hi]
    return d


CASE = {
    "_about": "ENERGY-008 base case: 100 t/d green methanol from captured CO2 and PEM electrolytic H2 (illustrative design "
              "basis for an Indian site). Engineering units here; the engine converts to SI at input.",
    "case_name": "Base case: 75 bar boiling-water reactor loop, 250 degC, 1 % purge",
    "plant": {
        "capacity": v(100.0, "t/d", "CHOSEN", "methanol product; about 33 kt/y, a first-of-a-kind demonstration scale (CRI George Olah plant: ~4 kt/y; Pérez-Fortes 2016 case: 440 kt/y)", 10, 1000),
        "hours": v(8000.0, "h/y", "ASSUMED", "stream factor 0.913; 760 h/y downtime incl. electrolyser stack service", 6000, 8600),
        "load": v(1.0, "-", "CHOSEN", "fraction of design throughput (turndown case: 0.4)", 0.3, 1.1),
    },
    "co2_feed": {
        "T": v(40.0, "degC", "ASSUMED", "after the capture-plant product cooler", 20, 50),
        "P": v(1.2, "bar(a)", "ASSUMED", "amine-stripper CO2 product (Carbon Clean / NTPC Vindhyachal type unit)", 1.05, 3.0),
        "y_N2": v(0.005, "mol/mol", "ASSUMED", "balance CO2, dry basis (water knocked out); 99.5 % CO2 purity", 0.0, 0.03),
    },
    "h2_feed": {
        "T": v(40.0, "degC", "ASSUMED", "after the electrolyser gas cooler and dryer", 20, 50),
        "P": v(30.0, "bar(a)", "SOURCED", "PEM stacks deliver H2 at up to ~30 bar (IRENA 2020: <70 bar)", 10, 70),
    },
    "electrolyser": {
        "sec": v(55.0, "kWh/kg H2", "SOURCED", "system specific energy, PEM 2020 range 50-83 kWh/kg (IRENA 2020, Table ES1)", 47, 70),
        "water": v(10.0, "kg/kg H2", "ASSUMED", "demineralised water incl. losses (stoichiometric 8.94 kg/kg)", 9.0, 14.0),
        "capex": v(1100.0, "USD/kW", "SOURCED", "installed PEM system 700-1400 USD/kW (IRENA 2020, Table ES1); mid value", 500, 1600),
        "stack_life": v(60000.0, "h", "SOURCED", "PEM stack lifetime 30 000-90 000 h (IRENA 2020)", 30000, 90000),
    },
    "loop": {
        "P": v(75.0, "bar(a)", "CHOSEN", "reactor inlet pressure (industrial Cu/ZnO/Al2O3 loops: 50-100 bar)", 40, 100),
        "T_R": v(250.0, "degC", "CHOSEN", "boiling-water reactor temperature (Cu/ZnO catalyst: 200-280 degC, sintering above ~280 degC)", 210, 280),
        "dT_app": v(10.0, "K", "ASSUMED", "approach to equilibrium: outlet composition at equilibrium for T_R + dT_app", 0, 30),
        "T_in": v(210.0, "degC", "CHOSEN", "reactor inlet after the feed-effluent exchanger E-201", 180, 240),
        "T_sep": v(40.0, "degC", "CHOSEN", "HP separator temperature (cooling water 30 -> 40 degC, 10 K approach to its return would need 35 degC; 40 degC used with 33 degC supply)", 30, 50),
        "purge": v(0.01, "mol/mol", "CHOSEN", "fraction of separator vapour purged (Nyári 2018: 0.5 %)", 0.002, 0.05),
        "H2_CO2": v(3.0, "mol/mol", "CHOSEN", "fresh H2 / fresh CO2 (stoichiometric for methanol from CO2)", 2.8, 3.2),
        "dP_fehe": v(0.5, "bar", "ASSUMED", "per side of E-201", 0.2, 1.0),
        "dP_reactor": v(1.0, "bar", "ASSUMED", "catalyst-tube pressure drop", 0.5, 3.0),
        "dP_cooler": v(0.5, "bar", "ASSUMED", "E-202", 0.2, 1.0),
        "GHSV": v(8000.0, "1/h", "ASSUMED", "gas hourly space velocity at STP (industrial 4000-12000 1/h)", 4000, 12000),
        "rho_cat": v(1200.0, "kg/m3", "ASSUMED", "Cu/ZnO/Al2O3 bulk density (1100-1300 kg/m3)", 1000, 1400),
    },
    "compressors": {
        "eta_s": v(0.78, "-", "ASSUMED", "isentropic efficiency, centrifugal/reciprocating (0.72-0.85)", 0.65, 0.88),
        "eta_motor": v(0.95, "-", "ASSUMED", "motor and drive efficiency", 0.90, 0.97),
        "n_CO2": v(4, "-", "CHOSEN", "CO2 compressor stages (pressure ratio about 2.8 per stage)", 3, 6),
        "T_ic": v(40.0, "degC", "CHOSEN", "intercooler outlet temperature", 30, 50),
        "min_flow": v(0.7, "-", "ASSUMED", "anti-surge minimum flow as a fraction of design flow", 0.5, 0.8),
    },
    "separation": {
        "P_lp": v(1.5, "bar(a)", "CHOSEN", "let-down (LP) flash drum V-202", 1.2, 5.0),
        "P_col": v(1.2, "bar(a)", "CHOSEN", "column T-301 pressure (constant along the column)", 1.05, 2.0),
        "w_D": v(0.999, "kg/kg", "CHOSEN", "methanol in product; IMPCA / ASTM D1152 grade AA requires >= 99.85 wt%", 0.9985, 0.9999),
        "w_B": v(0.0005, "kg/kg", "CHOSEN", "methanol in bottoms (wastewater COD limit driver)", 0.0001, 0.002),
        "R_factor": v(1.3, "-", "CHOSEN", "reflux ratio / minimum reflux ratio", 1.1, 2.0),
        "eff_tray": v(0.70, "-", "ASSUMED", "overall tray efficiency (methanol-water sieve trays 0.6-0.8)", 0.5, 0.85),
        "tray_spacing": v(0.6, "m", "CHOSEN", "", 0.45, 0.75),
        "C_sb": v(0.08, "m/s", "ASSUMED", "Souders-Brown flooding factor at 0.6 m spacing (0.07-0.10)", 0.06, 0.11),
        "flood": v(0.80, "-", "CHOSEN", "design fraction of flooding", 0.6, 0.85),
        "dTmin": v(10.0, "K", "CHOSEN", "minimum approach in process-process exchangers", 5, 20),
        "V_min": v(0.5, "-", "ASSUMED", "minimum vapour load (weeping limit) as a fraction of design", 0.3, 0.7),
    },
    "steam": {
        "dT_drum": v(10.0, "K", "CHOSEN", "reactor temperature minus steam saturation temperature", 5, 20),
        "T_bfw": v(105.0, "degC", "ASSUMED", "deaerator outlet", 100, 130),
        "blowdown": v(0.02, "kg/kg", "ASSUMED", "steam drum blowdown fraction", 0.01, 0.05),
        "P_lp": v(3.5, "bar(a)", "CHOSEN", "LP steam to the reboiler (Tsat about 139 degC)", 2.5, 6.0),
        "turbine": v(0, "-", "CHOSEN", "1 = back-pressure turbine MP -> LP instead of the let-down valve (Alt B)", 0, 1),
        "eta_turb": v(0.70, "-", "ASSUMED", "back-pressure turbine isentropic efficiency", 0.6, 0.8),
        "reboiler_from_effluent": v(0, "-", "CHOSEN", "1 = reactor effluent heats a side reboiler before E-202 (Alt B)", 0, 1),
        "bottoms_to_electrolyser": v(0, "-", "CHOSEN", "1 = treated bottoms water recycled as electrolyser make-up (Alt B)", 0, 1),
    },
    "cooling_water": {
        "T_in": v(32.0, "degC", "ASSUMED", "Indian cooling-tower supply (wet bulb ~28 degC)", 28, 35),
        "T_out": v(40.0, "degC", "ASSUMED", "return limit", 38, 45),
    },
    "pumps": {
        "eta_p": v(0.65, "-", "ASSUMED", "small centrifugal pump efficiency", 0.5, 0.8),
        "eta_m": v(0.93, "-", "ASSUMED", "motor efficiency", 0.88, 0.96),
        "service_factor": v(1.15, "-", "ASSUMED", "motor sizing margin", 1.1, 1.25),
    },
    "heat_transfer": {
        "U_fehe": v(300.0, "W/(m2 K)", "ASSUMED", "high-pressure gas-gas / condensing, shell-and-tube", 150, 500),
        "U_cooler": v(450.0, "W/(m2 K)", "ASSUMED", "HP gas with condensation vs cooling water", 250, 700),
        "U_ic": v(150.0, "W/(m2 K)", "ASSUMED", "low-pressure gas vs cooling water (intercoolers)", 80, 300),
        "U_cond": v(800.0, "W/(m2 K)", "ASSUMED", "condensing methanol vs cooling water", 500, 1200),
        "U_reb": v(1000.0, "W/(m2 K)", "ASSUMED", "condensing steam vs boiling water", 700, 1500),
        "U_liq": v(600.0, "W/(m2 K)", "ASSUMED", "liquid-liquid interchanger", 300, 900),
        "U_reactor": v(250.0, "W/(m2 K)", "ASSUMED", "catalyst bed (tube side) to boiling water", 150, 400),
    },
    "economics": {
        "cepci": v(800.0, "-", "ASSUMED", "CEPCI 2024 (about 800; Turton base 397 for 2001)", 700, 900),
        "usd_inr": v(85.0, "INR/USD", "ASSUMED", "2024-25 average", 80, 90),
        "location": v(0.85, "-", "ASSUMED", "India location factor on US Gulf Coast costs", 0.7, 1.0),
        "price_el": v(4.5, "INR/kWh", "ASSUMED", "round-the-clock renewable power PPA incl. storage and open-access charges", 2.5, 7.0),
        "price_co2": v(3000.0, "INR/t", "ASSUMED", "captured CO2 at the fence (about 35 USD/t)", 0, 6000),
        "price_water": v(60.0, "INR/m3", "ASSUMED", "demineralised water", 20, 120),
        "price_cw": v(4.0, "INR/m3", "ASSUMED", "cooling water circulated (incl. fan and pump power)", 2, 8),
        "price_steam": v(2200.0, "INR/t", "ASSUMED", "imported LP steam (or credit for exported steam)", 1200, 3500),
        "price_o2": v(0.0, "INR/kg", "ASSUMED", "oxygen by-product credit (0 = vented; 5 INR/kg if sold)", 0, 8),
        "price_ww": v(50.0, "INR/m3", "ASSUMED", "wastewater treatment", 20, 150),
        "price_meoh": v(32.0, "INR/kg", "ASSUMED", "grey methanol import parity price (Indian market 2024)", 25, 45),
        "cat_cost": v(2500.0, "INR/kg", "ASSUMED", "Cu/ZnO/Al2O3 catalyst (about 30 USD/kg)", 1500, 4000),
        "cat_life": v(4.0, "y", "ASSUMED", "catalyst life", 2, 6),
        "operators": v(5, "per shift", "ASSUMED", "5 shifts", 3, 8),
        "salary": v(1.2e6, "INR/(person y)", "ASSUMED", "loaded cost", 0.8e6, 2.0e6),
        "maint": v(0.03, "1/y", "ASSUMED", "maintenance as a fraction of fixed capital", 0.02, 0.05),
        "interest": v(0.10, "1/y", "ASSUMED", "real discount rate", 0.06, 0.14),
        "life": v(20.0, "y", "ASSUMED", "plant life", 15, 30),
        "f_install": v(0.47, "-", "ASSUMED", "equipment erection (factorial method, Sinnott/Towler)", 0.3, 0.6),
        "f_piping": v(0.66, "-", "ASSUMED", "piping (fluids plant)", 0.4, 0.8),
        "f_ic": v(0.20, "-", "ASSUMED", "instrumentation and control", 0.1, 0.3),
        "f_elec": v(0.10, "-", "ASSUMED", "electrical", 0.05, 0.15),
        "f_civil": v(0.20, "-", "ASSUMED", "civil and structural", 0.1, 0.3),
        "f_eng": v(0.30, "-", "ASSUMED", "engineering, supervision and commissioning (on direct cost)", 0.2, 0.4),
        "f_cont": v(0.25, "-", "ASSUMED", "contingency for a Class 5 estimate (on direct + engineering)", 0.15, 0.4),
        "f_elec_ely": v(0.10, "-", "ASSUMED", "engineering + contingency on the (already installed) electrolyser price", 0.05, 0.25),
    },
}

if __name__ == "__main__":
    json.dump(CASE, open(os.path.join(HERE, "default_case.json"), "w"), indent=1, ensure_ascii=False)
    print("default_case.json written")
