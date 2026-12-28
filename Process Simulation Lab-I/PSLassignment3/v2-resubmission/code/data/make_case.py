"""Writes data/default_case.json: the ENERGY-025 design basis (engineering units; the engine converts to SI).

Every input carries unit, status (GIVEN / SOURCED / CHOSEN / ASSUMED), note and allowed range (the GUI spin-box limits).
The statement names the system (CSP thermal storage, storage vessel and pressure drop) but gives no plant data, so the
design basis is an illustrative Indian case (statement Section 4: "create an illustrative design basis, mark assumptions").
Run:  python data/make_case.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def v(value, unit, status, note, rng):
    return {"value": value, "unit": unit, "status": status, "note": note, "range": rng}


CASE = {
    "_about": "ENERGY-025 base case: direct two-tank molten-salt storage of a solar tower in western Rajasthan (illustrative "
              "design basis). Engineering units here; the engine converts to SI at input.",
    "case_name": "Base case: two-tank direct storage, solar salt 290/565 degC, 8 h at 120 MWth",
    "plant": {
        "Q_sgs": v(120.0, "MWth", "CHOSEN", "thermal duty to the steam generator (about 50 MWe at 41.7 % cycle efficiency)", [20, 400]),
        "t_storage": v(8.0, "h", "CHOSEN", "full-load storage hours (usable capacity = Q_sgs x t_storage)", [2, 16]),
        "SM": v(2.5, "-", "CHOSEN", "design-day solar multiple: peak receiver absorbed power / Q_sgs (covers 18 h dispatch plus losses)", [1.0, 3.5]),
        "load": v(1.0, "-", "CHOSEN", "steam-generator load during the dispatch window (turndown case 0.3)", [0.2, 1.1]),
        "cycles": v(330.0, "1/y", "ASSUMED", "equivalent full storage cycles per year (clear and partly clear days)", [200, 365]),
    },
    "site": {
        "T_amb": v(25.0, "degC", "ASSUMED", "annual mean dry-bulb, western Rajasthan (Jodhpur/Bikaner about 26-27 degC)", [0, 45]),
        "wind": v(3.0, "m/s", "ASSUMED", "mean wind at tank height", [0.5, 15]),
        "dT_sky": v(10.0, "K", "ASSUMED", "effective sky temperature below ambient for radiation", [0, 25]),
        "t_sunrise": v(6.5, "h", "CHOSEN", "receiver start (clock hour, design day)", [5, 9]),
        "t_sunset": v(18.5, "h", "CHOSEN", "receiver stop (clock hour, design day)", [16, 20]),
        "rec_min": v(0.15, "-", "ASSUMED", "minimum receiver load for operation (fraction of peak)", [0.05, 0.4]),
        "t_on": v(8.0, "h", "CHOSEN", "steam-generator dispatch start (clock hour)", [0, 23]),
        "t_run": v(17.5, "h", "CHOSEN", "steam-generator dispatch duration (8:00 to 1:30)", [4, 24]),
        "cloudy": v(0, "-", "CHOSEN", "1 = winter cloudy design day (disturbance case)", [0, 1]),
    },
    "salt": {
        "type": v(0, "-", "CHOSEN", "0 = solar salt 60/40 NaNO3/KNO3, 1 = Hitec XL (Ca/Na/K nitrate)", [0, 1]),
        "T_hot": v(565.0, "degC", "CHOSEN", "receiver outlet / hot-tank set point (solar salt limit about 600 degC)", [400, 600]),
        "T_cold": v(290.0, "degC", "CHOSEN", "steam-generator salt outlet / cold-tank temperature", [200, 330]),
        "T_heat_set": v(280.0, "degC", "CHOSEN", "immersion-heater set point (cold tank; hot tank 20 K lower than T_hot never reached)", [150, 320]),
        "makeup": v(0.001, "1/y", "ASSUMED", "salt replaced per year (nitrite/oxide degradation, spills)", [0.0, 0.01]),
    },
    "tanks": {
        "concept": v(0, "-", "CHOSEN", "0 = two tanks (hot + cold), 1 = single thermocline tank with quartzite filler", [0, 1]),
        "H_liq": v(12.0, "m", "CHOSEN", "maximum salt height (Gemasolar / Andasol class tanks: 10-14 m)", [6, 16]),
        "h_heel": v(1.0, "m", "CHOSEN", "minimum salt height (pump submergence, immersion heaters covered)", [0.5, 2.0]),
        "freeboard": v(0.8, "m", "CHOSEN", "shell height above maximum level (sloshing, roof knuckle)", [0.3, 2.0]),
        "margin": v(0.10, "-", "CHOSEN", "volume margin on the usable salt volume", [0.0, 0.3]),
        "course": v(2.44, "m", "CHOSEN", "shell course height (2.5 m plate width)", [1.8, 3.0]),
        "E_joint": v(0.85, "-", "ASSUMED", "weld joint efficiency (spot radiography)", [0.7, 1.0]),
        "life": v(30.0, "y", "CHOSEN", "design life for corrosion allowance", [10, 40]),
        "t_ins_hot": v(0.45, "m", "CHOSEN", "hot-tank wall insulation thickness (mineral wool)", [0.1, 0.8]),
        "t_ins_cold": v(0.30, "m", "CHOSEN", "cold-tank wall insulation thickness", [0.1, 0.8]),
        "t_roof_hot": v(0.40, "m", "CHOSEN", "hot-tank roof insulation", [0.1, 0.8]),
        "t_roof_cold": v(0.25, "m", "CHOSEN", "cold-tank roof insulation", [0.1, 0.8]),
        "dT_ullage": v(15.0, "K", "ASSUMED", "roof and dry wall run this much below the salt", [0, 60]),
        "t_ifb": v(0.25, "m", "CHOSEN", "insulating firebrick under the floor", [0.1, 0.6]),
        "t_foam": v(0.30, "m", "CHOSEN", "cellular glass / perlite layer under the firebrick", [0.1, 0.6]),
        "t_conc": v(0.15, "m", "CHOSEN", "concrete between foamglas and cooling ducts", [0.05, 0.5]),
        "h_duct": v(15.0, "W/(m2 K)", "ASSUMED", "foundation cooling-air duct coefficient (forced air)", [5, 40]),
        "dT_duct": v(15.0, "K", "ASSUMED", "cooling-air rise above ambient (mean)", [5, 30]),
        "T_conc_max": v(90.0, "degC", "ASSUMED", "concrete temperature limit (long-term strength; ACI 349 order)", [65, 150]),
        "bearing": v(260.0, "kPa", "ASSUMED", "allowable soil bearing pressure (dense sand, after improvement)", [150, 500]),
    },
    "hydraulics": {
        "H_tower": v(140.0, "m", "CHOSEN", "receiver inlet header above grade (Gemasolar class tower)", [40, 250]),
        "L_riser": v(120.0, "m", "CHOSEN", "horizontal run, cold tank to tower base", [20, 500]),
        "L_down": v(120.0, "m", "CHOSEN", "horizontal run, tower base to hot tank", [20, 500]),
        "L_hot": v(150.0, "m", "CHOSEN", "hot tank to steam generator", [20, 500]),
        "L_ret": v(150.0, "m", "CHOSEN", "steam generator to cold tank", [20, 500]),
        "z_sgs": v(6.0, "m", "CHOSEN", "steam-generator salt inlet above grade", [0, 30]),
        "v_design": v(2.5, "m/s", "CHOSEN", "design velocity used to pick the pipe size (economic range 1.5-3)", [1.0, 4.0]),
        "eps": v(45.0, "um", "ASSUMED", "absolute pipe roughness (commercial steel)", [5, 200]),
        "P_rec_out": v(2.5, "bar(a)", "CHOSEN", "receiver outlet pressure held by the downcomer drag valve PV-102", [1.5, 8]),
        "dP_cv": v(1.5, "bar", "CHOSEN", "control-valve pressure drop at design flow", [0.5, 4]),
        "dP_sgs": v(3.0, "bar", "ASSUMED", "salt-side pressure drop of the steam generator train", [1, 8]),
        "n_paths": v(2, "-", "CHOSEN", "receiver parallel flow paths", [1, 4]),
        "n_panels": v(9, "-", "CHOSEN", "receiver panels in series per path", [4, 14]),
        "n_tubes": v(52, "-", "CHOSEN", "tubes per panel", [20, 120]),
        "d_tube": v(42.2, "mm", "CHOSEN", "receiver tube outside diameter", [20, 60]),
        "w_tube": v(1.65, "mm", "CHOSEN", "receiver tube wall", [1.0, 3.0]),
        "L_panel": v(12.0, "m", "CHOSEN", "panel (tube) length", [5, 20]),
        "t_ins_pipe": v(0.15, "m", "CHOSEN", "pipe insulation thickness (mineral wool), all salt lines", [0.05, 0.4]),
        "dT_abs": v(40.0, "K", "ASSUMED", "absorber surface above the local salt temperature (receiver exergy only)", [10, 120]),
    },
    "pumps": {
        "eta_p": v(0.80, "-", "ASSUMED", "pump hydraulic efficiency at duty", [0.6, 0.88]),
        "eta_m": v(0.95, "-", "ASSUMED", "motor + VFD efficiency", [0.88, 0.97]),
        "sf": v(1.15, "-", "ASSUMED", "motor service factor", [1.0, 1.3]),
        "n_run": v(2, "-", "CHOSEN", "running pumps per service (plus one installed spare)", [1, 4]),
        "npshr": v(3.0, "m", "ASSUMED", "required NPSH at duty (vendor value needed)", [1, 8]),
        "min_flow": v(0.25, "-", "ASSUMED", "minimum continuous flow per pump, fraction of duty flow", [0.1, 0.4]),
    },
    "economics": {
        "price_el": v(6.5, "INR/kWh", "ASSUMED", "industrial electricity tariff (Rajasthan, 2026)", [3, 10]),
        "price_heat": v(2.2, "INR/kWh", "ASSUMED", "value of solar heat (replaces heat lost from storage)", [1, 5]),
        "interest": v(0.10, "1/y", "ASSUMED", "discount rate (real)", [0.05, 0.15]),
        "life": v(25.0, "y", "ASSUMED", "economic life", [15, 35]),
        "maint": v(0.015, "1/y", "ASSUMED", "maintenance, fraction of CAPEX per year", [0.005, 0.04]),
        "insurance": v(0.005, "1/y", "ASSUMED", "insurance and overheads, fraction of CAPEX", [0.0, 0.015]),
        "fte": v(4.0, "-", "ASSUMED", "storage operators and technicians (full-time equivalent)", [1, 12]),
        "salary": v(1.2, "M INR/y", "ASSUMED", "loaded salary", [0.6, 2.5]),
        "f_install": v(0.40, "-", "ASSUMED", "installation factor on pumps and heaters", [0.2, 0.8]),
        "f_ic": v(0.10, "-", "ASSUMED", "instrumentation and control, fraction of direct cost", [0.05, 0.2]),
        "f_elec": v(0.06, "-", "ASSUMED", "electrical, fraction of direct cost", [0.03, 0.12]),
        "f_civil": v(0.04, "-", "ASSUMED", "civil and structural beyond tank foundations", [0.02, 0.1]),
        "f_eng": v(0.10, "-", "ASSUMED", "engineering and commissioning", [0.05, 0.2]),
        "f_cont": v(0.20, "-", "ASSUMED", "contingency (Class 5 screening)", [0.1, 0.4]),
        "price_fuel": v(1300.0, "INR/GJ", "ASSUMED", "natural gas / LPG for the one-off salt melting at first fill", [600, 2500]),
        "grid_co2": v(0.71, "t/MWh", "ASSUMED", "grid emission factor (CEA CO2 baseline order of magnitude)", [0.5, 0.9]),
        "P_aux": v(40.0, "kW", "ASSUMED", "instrument air, DCS/SIS, lighting, HVAC of the storage area", [10, 150]),
        "waste_price": v(8.0, "INR/kg", "ASSUMED", "disposal of degraded salt / sludge (authorised recycler)", [0, 30]),
    },
}

if __name__ == "__main__":
    with open(os.path.join(HERE, "default_case.json"), "w", encoding="utf-8") as f:
        json.dump(CASE, f, indent=1, ensure_ascii=False)
    print("wrote default_case.json")
