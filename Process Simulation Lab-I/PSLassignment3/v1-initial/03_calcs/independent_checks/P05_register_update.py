import csv
R = "/home/claude/ENERGY025/01_registers"
NS = "PRELIMINARY — NOT VERIFIED (P05)"

# ---------------- Source register v2 (P§22 fields + access status)
H = ["Source ID", "Authors/organisation", "Title", "Year", "Publisher/journal", "DOI or URL (opened)", "Data extracted",
     "T/P range", "Units", "Applicability", "Quality/limitations", "Status"]
new = [
 ["SRC-01","NIST (Lemmon, McLinden, Friend)","NIST Chemistry WebBook SRD 69 — water isobar 2.5 MPa and saturation table","2026 (accessed)","NIST","https://webbook.nist.gov/cgi/fluid.cgi (IsoBar P=2.5 MPa; SatP 140–250 °C)","ρ, cₚ, μ, k, h, s, p_sat","140–250 °C; 2.5 MPa / saturation","SI","Base case water properties","Evaluated (IAPWS-95, IAPWS-2008 μ, IAPWS-2011 k); stated u(ρ)≈0.001 %, u(cₚ)≈0.1 %, u(p_sat)≈0.025 %","OPENED (P05 research task)"],
 ["SRC-02","IAPWS","Releases list: R6-95(2018), R7-97(2012) IF97, R12-08 viscosity, R15-11 thermal conductivity","2026 (accessed)","IAPWS","https://iapws.org/documents/release","Current editions of water formulations","IF97: 273.15–1073.15 K, ≤100 MPa","—","Reference formulations","Official; coefficients not transcribed","OPENED (list); IF97 PDF snippet only"],
 ["SRC-03","Solutia Inc. (now Eastman)","Therminol 66 Technical Bulletin 7239146D","2004","Solutia","https://www.ing.unp.edu.ar/asignaturas/operaciones_fisicas_2/Versiones%20PDF/therminol_66.pdf (third-party copy)","Full ρ, cₚ, k, μ, ν, p_v, h table; flash/fire/AIT/pour; max bulk/film","−7 to 371 °C","SI/US","Alt-1, Alt-2 HTF — REFERENCE","Manufacturer 'typical, not guaranteed'; older edition via mirror; current Eastman TF8695 NOT ACCESSED","OPENED"],
 ["SRC-04","Eastman/Solutia Europe (attributed)","Therminol 66 European data sheet","n.d.","via cheresources.com","(snippet only)","k(T) correlation; closed-cup flash 170 °C; AIT 399 °C","not stated","SI","Cross-check","Same manufacturer → not independent","NOT ACCESSED (snippet)"],
 ["SRC-05","CoolProp developers (Bell et al.)","CoolProp 8.0.0 (HEOS::Water IAPWS-95; INCOMP::T66)","2026","coolprop.org","https://coolprop.org/fluid_properties/Incompressibles.html (search result)","Software evaluation of water and T66 properties","T66 fit 0–380 °C","SI","Implementation cross-check; MATLAB/Python property engine candidate","T66 fit derived from Therminol data → not independent","Library executed locally (v8.0.0); docs snippet"],
 ["SRC-06","Pacheco, Showalter, Kolb (Sandia)","Development of a Molten-Salt Thermocline Thermal Storage System for Parabolic Trough Plants","2002","ASME J. Sol. Energy Eng. 124:153–159, doi 10.1115/1.1464123","https://www.jkearney.com/~dwk/TES_Papers/Pacheco_Thermocline.pdf (proof copy)","Void fraction 0.22–0.25; filler sizes; cycling; 2.3 MWh test data; Solar One data; costs","290–400 °C (salt)","SI","Alt-1 filler, packing, validation","Peer-reviewed (proof copy); salt not oil","OPENED"],
 ["SRC-07","Brosseau et al. (Sandia)","Testing Thermocline Filler Materials and Molten-Salt HTFs… SAND2004-3207","2004","Sandia/OSTI","https://www.osti.gov/servlets/purl/919178","Quartzite and silica sand durable in salt","≤~500 °C salt","—","Alt-1 filler durability","Salt, not oil","Snippet only"],
 ["SRC-08","Sandia","Thermocline Thermal Storage Test for Large-scale Solar Thermal Power Plants (OSTI 761869)","~2000","OSTI","(robots block)","2:1 quartzite:sand; salt ≈$800/t vs rock/sand ≈$70/t","—","USD","Alt-1 cost","—","NOT ACCESSED (snippet)"],
 ["SRC-09","Laing, Lehmann (DLR), Bahl (Züblin)","Concrete Storage for Solar Thermal Power Plants and Industrial Process Heat","2008","IRES III, Berlin","http://www.stratosolar.com/uploads/5/6/7/1/5671050/26_2008_ires_iii_concrete_storage_laing_et_al.pdf","20 m³ module; 300–400 °C; ≈50 cycles; 474 kWh; 25.6 kWh/m³; first-heating moisture damage","300–400 °C","SI","Alt-2 design and validation","Conference paper; no k, cₚ values","OPENED"],
 ["SRC-10","Hoivik et al.","Demonstration of EnergyNest thermal energy storage (TES) technology","2017","AIP Conf. Proc. 1850, 080011, doi 10.1063/1.4984432","https://ui.adsabs.harvard.edu/abs/2017AIPC.1850h0011H/abstract","2×500 kWh Masdar pilot; HEATCRETE stable to 450 °C","≤390 °C oil","—","Alt-2 validation","Abstract only","ABSTRACT OPENED; full text NOT ACCESSED"],
 ["SRC-11","EnergyNest","Brochure; Masdar case study","2015–2018","EnergyNest","https://energy-nest.com/portfolio/case-study-masdar/ (search result)","DNV GL validation of pilot; 75 % quartz aggregate","≤390 °C","—","Alt-2","Vendor marketing","Snippets"],
 ["SRC-12","MDPI Energies 10(1):33","Experimental Study on Specific Heat of Concrete at High Temperatures…","2017","MDPI, doi 10.3390/en10010033","(search snippet)","Concrete ρ≈2250; cₚ≈1097–1162 J/kg·K at 400 °C","20–600 °C","SI","Alt-2 cₚ","Snippet only","Snippet"],
 ["SRC-13","(ResearchGate 308574738)","Testing of High Thermal Cycling Stability of Low Strength Concrete as a TES Material","2016","journal not confirmed","(search snippet)","cₚ 1026/1181/1216; k 1.53/1.50/1.37 at 200/400/600 °C","200–600 °C","SI","Alt-2 cross-check","Different concrete; snippet","Snippet"],
 ["SRC-14","Solarlite GmbH","Heineken Brewery Seville project page","2023","Solarlite","https://www.solarlite.de/en/project_heinekensevilla.cfm","814 m³, 68.8 MWh_th tank farm; ≈30 GWh/yr","—","—","Base analogue","EPC/vendor","Snippet"],
 ["SRC-15","IEA SHC Task 64 / solarthermalworld (Epp)","Technical tour to Europe's largest solar industrial heat plant; SHC Solar Update Dec 2023","2023","IEA SHC","https://solarthermalworld.org/news/technical-tour-to-europes-largest-solar-industrial-heat-plant-at-heineken-spain/","8 stratified pressurised tanks; 210 °C, 25 bar","210 °C / 25 bar","—","Base analogue","Trade/IEA newsletter","Snippets"],
 ["SRC-16","DLR","Developments in Solar Heat Applications (SolarPACES)","2024–2025","DLR","https://www.researchgate.net/publication/397980931 (search result)","8 × ≈100 m³ tanks; 210 °C limited by PN40; 4–5 h (conflicts 5–6 h)","—","—","Base analogue","Snippet","Snippet"],
 ["SRC-17","Government of India","The Boilers Act, 2025 (Act No. 12 of 2025)","2025","Gazette of India","https://taxguru.in/corporate-law/boilers-act-2025.html (summary); official PDF fetch failed","s.2(c) boiler definition and exclusions","—","—","Base regulatory","Statute; full text not opened","Snippets"],
 ["SRC-18","Government of India","The Petroleum Act, 1934","1934","India Code","https://www.indiacode.nic.in/bitstream/123456789/2401/1/A1934-30.pdf","Class definitions; s.11 exemption flash ≥93 °C","—","°C","Alt-1/2 oil storage","Statute","Snippet"],
 ["SRC-19","PESO","SMPV(U) Rules 2016 r.2 definitions; PESO SOP","2016/2024","PESO","https://indiankanoon.org/doc/143409438/","'Pressure vessel' and exclusions","—","—","All cases","Rules text","Snippets"],
 ["SRC-20","API","API 650 12th ed. errata and Addendum 2","2013–2016","API","https://www.api.org/~/media/files/publications/addenda-and-errata/650%20e12%20errata.pdf","Annex M: >93 °C to ≤260 °C; Annex F ≤18 kPa","—","°C, kPa","Tank scope","Official errata; current edition NOT ACCESSED","Snippets"],
 ["SRC-21","CEA","CO₂ Baseline Database user guides v20–v22","2024–2026","CEA","https://cea.nic.in/wp-content/uploads/baseline/2025/12/User_Guide_V_21.0.pdf","Grid factors 0.727/0.710/0.675 tCO₂/MWh","FY23-24…FY25-26","tCO₂/MWh","Emissions","Official","Snippets"],
 ["SRC-22","FBIL","Reference rate","2026","FBIL","https://www.fbil.org.in/","₹94.1997/USD (13 Nov 2026)","—","INR/USD","Cost","Official","Snippet"],
 ["SRC-23","Mercom India; JdVVNL tariff copy","Rajasthan FY2026 tariff","2025","Mercom; cescrajasthan.co.in","https://www.mercomindia.com/rajasthan-sets-%E2%82%B96-50-kwh-base-tariff-for-large-industries-voltage-rebates-stay","₹6.50/kWh; demand ₹300/kVA/month (conflict ₹380)","FY2025-26","INR","OPEX","RERC order NOT ACCESSED","Partial"],
 ["SRC-24","Chemical Engineering magazine","Inflationary pressures push 2025 CEPCI annual average higher than 2024","2026","Access Intelligence","https://www.chemengonline.com/inflationary-pressures-push-2025-cepci-annual-average-higher-than-2024/","2025 = 2024 × 1.016; absolute paywalled","—","index","Escalation","Paywalled","Snippet; values NOT ACCESSED"],
 ["SRC-25","IMD (Jaipur MC)","Jodhpur (42339) climatological information 1991–2020; extremes","2020s","IMD","https://mausam.imd.gov.in/jaipur/mcdata/extreme_jodhpur.pdf","Mean max/min 34.0/20.4 °C; Jan record min 1.8 °C","—","°C","Climate","Official","OPENED"],
 ["SRC-26","Qbits Energy (citing Global Solar Atlas)","Solar irradiance data India state-wise","2026","Qbits","https://qbitsenergy.com/blog/solar-irradiance-data-india-statewise/","Jodhpur GHI 2,020 kWh/m²/yr","—","kWh/m²","Climate","Secondary","OPENED"],
 ["SRC-27","Octal Steel; Therness (secondary)","API 620 scope summaries","2025–2026","web","https://www.octalsteel.com/resources/api-620/","≤15 psig; metal T ≤250 °F (121 °C)","—","—","Tank scope","Secondary; API 620 text NOT ACCESSED","Snippets"],
 ["SRC-28","Jacobs R., Bruno F. (UniSA Future Industries Institute; ARENA 2019/CRD004)","Thermophysical Properties of Quartzite for High Temperature Thermal Storage","2021","ARENA Knowledge Bank","https://arena.gov.au/assets/2021/11/thermophysical-properties-of-quartzite-for-high-temperature-thermal-storage-report.pdf","cₚ[J/g·K]=5.5e-4·T[°C]+0.83 (125–550 °C, DSC per ASTM E1269); 200–700 °C cycling mass loss ≈0.4 %; literature ρ 2500 kg/m³, k 5.69 W/m·K (Xu et al. 2012)","125–550 °C (cₚ)","J/(g·K)","Alt-1 filler cₚ(T)","Measured on Australian quartzite (air, not oil); ρ and k are literature values quoted by the report","OPENED (P05, this session)"],
 ["SRC-29","CoolProp 8.0.0 (pseudo-pure air model per CoolProp documentation)","Air properties at 101.325 kPa","2026","CoolProp","(library executed locally)","ρ, cₚ, μ, k, Pr 0–350 °C","60–2000 K","SI","External convection","Evaluated EOS; underlying primary paper not opened in P05 (DOI not recorded)","Library executed"],
 ["SRC-30","World Weather Attribution (citing Times of India)","Record high temperatures in India, 2016","2016","WWA","(search result)","Jodhpur 48.8 °C, May 2016 (date conflict 19/20 May)","—","°C","Extreme ambient","Secondary; IMD confirmation pending","Snippet"],
 ["SRC-31","ISHRAE (via climate.onebuilding.org)","ISHRAE 2014 EPW processing locations","2014","onebuilding","https://climate.onebuilding.org/sources/ISHRAE2014_EPW_Processing_locations.kml","99 % heating DB 9.8 °C; 1 % cooling DB 41.4 °C","—","°C","Design ambient","Snippet","Snippet"],
]
status = {
 "SP-03":"NOT ACCESSED (UNDP-GEF article not found)","SP-06":"CORRECTED → replaced by SRC-25 (IMD 1991–2020)",
 "SP-10":"NOT ACCESSED (VP-1 not carried forward)","SP-16":"CONFIRMED/CORRECTED → SRC-14/15/16 (814 m³, 68.8 MWh; '120 °C' not confirmed; consumer line ≈110/145 °C)",
 "SP-17":"NOT ACCESSED (SEGS I two-tank Caloria ≈175–295 °C corroborated by SRC-06)","SP-18":"CONFIRMED via SRC-06 (182 MWh, 218–302 °C); Kolb SAND90-3142C NOT ACCESSED",
 "SP-19":"CORRECTED → SRC-03 (TB 7239146D); TF8695 NOT ACCESSED","SP-20":"PARTLY CONFIRMED → SRC-10/11 (Masdar 2×500 kWh); Yara/30 MWh NOT ACCESSED",
 "SP-21":"PARTLY → SRC-07/08 snippets","SP-25":"CONFIRMED → SRC-09",
}
old = list(csv.reader(open(f"{R}/Source_Register.csv")))
rows = []
for r in old[1:]:
    if r[-1] == NS:
        r[-1] = status.get(r[0], "NOT ACCESSED in P05 — screening-only, not to be used as design input")
    rows.append(r)
with open(f"{R}/Source_Register.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(H); w.writerows(new + rows)

# ---------------- Property register
PH = ["Property ID","Medium","Property","Correlation/value","Units","T range","P range","Source ID","Data type (measured/evaluated/correlation/assumed)","Uncertainty","Status"]
P = [
 ["PR-W01","Water","ρ, cₚ, μ, k, h, s (liquid)","IAPWS-95 EOS; IAPWS-2008 μ; IAPWS-2011 k — evaluate at (T,p); table 02_data/processed/water_IAPWS95_25bar.csv","SI","20–223 °C at 25 bar (liquid); EOS valid 273.16–1273 K","≤100 MPa","SRC-01, SRC-02, SRC-05","evaluated","ρ 0.001 %; cₚ 0.1 %; μ, k ≈1–2 % (IAPWS releases; confirm)","REFERENCE"],
 ["PR-W02","Water","p_sat(T)","Wagner–Pruss form P=Pc·exp[ΣNᵢΘ^tᵢ·Tc/T] (IAPWS-95)","Pa","0.01–373.9 °C","sat.","SRC-01","evaluated","0.025 %","REFERENCE"],
 ["PR-W03","Water","Phase check","At 25 bar T_sat = 223.95 °C; liquid at 250 °C needs ≥39.76 bar","—","—","—","SRC-01","evaluated","—","CONSTRAINT (DR-54)"],
 ["PR-T01","Therminol 66","ρ(T)","Table rows, linear interpolation (CoolProp INCOMP::T66 within 0.05 %)","kg/m³","−7 to 371 °C","≈atm","SRC-03 (ref), SRC-05 (check)","manufacturer","±3 % assumed (none stated)","REFERENCE"],
 ["PR-T02","Therminol 66","cₚ(T)","Table rows, linear interpolation (CoolProp within 0.16 %)","J/(kg·K)","−7 to 371 °C","≈atm","SRC-03, SRC-05","manufacturer","±3–5 % assumed","REFERENCE"],
 ["PR-T03","Therminol 66","μ(T)","Table rows; ln μ linear in 1/T between rows (CoolProp −5.7 % at 160 °C)","Pa·s","−7 to 371 °C","≈atm","SRC-03, SRC-05","manufacturer","±10 % assumed (U-21)","REFERENCE"],
 ["PR-T04","Therminol 66","k(T)","Table rows; SRC-04: k=−3.3e-5T−1.5e-7T²+0.118294 (T °C) within 0.4 %","W/(m·K)","−7 to 371 °C","≈atm","SRC-03, SRC-04","manufacturer","±5 % assumed","REFERENCE"],
 ["PR-T05","Therminol 66","p_v(T)","Table rows; ln p_v linear in 1/T between rows; 31 kPa at 300 °C (interp.)","Pa","149–360 °C","—","SRC-03","manufacturer","±10 % assumed","REFERENCE"],
 ["PR-T06","Therminol 66","Limits","Max bulk 345 °C; max film 375 °C; flash 184 °C (OC)/170 °C (CC); fire 212 °C; AIT 374 °C; pour −32 °C; pumpability (300 mm²/s) 11 °C; NBP 359 °C","°C","—","—","SRC-03, SRC-04","manufacturer","—","REFERENCE"],
 ["PR-F01","Quartzite","cₚ(T)","cₚ[J/g·K]=5.5e-4·T[°C]+0.83","J/(kg·K)","125–550 °C","—","SRC-28","correlation (measured DSC)","not stated; ±5 % assumed","REFERENCE (below 125 °C: room value 830 J/kg·K; linear blend registered A-041)"],
 ["PR-F02","Quartzite","ρ (particle)","2500","kg/m³","room T","—","SRC-28 (cites Xu 2012)","secondary literature","±5 % assumed","SCREENING"],
 ["PR-F03","Quartzite","k","5.69 (T not stated)","W/(m·K)","—","—","SRC-28 (cites Xu 2012)","secondary literature","±30 % assumed","SCREENING (weak, W-01)"],
 ["PR-F04","Quartzite/sand bed","Void fraction ε","0.25 (drum), 0.22 (as-built); base 0.25, range 0.22–0.30","—","—","—","SRC-06","measured (salt-filled)","range","REFERENCE"],
 ["PR-F05","Quartzite/sand bed","Particle size","quartzite 19 mm; sand 8×12 mesh (≈1.7–2.4 mm)","m","—","—","SRC-06","specification","Sauter mean diameter of mix undefined (W-05)","SCREENING"],
 ["PR-C01","Concrete","ρ","2250","kg/m³","—","—","SRC-12","secondary","±5 %","SCREENING"],
 ["PR-C02","Concrete","cₚ(T)","1026 J/kg·K at 200 °C, 1181 at 400 °C (linear between)","J/(kg·K)","200–400 °C","—","SRC-13","measured (snippet)","±10 %","SCREENING"],
 ["PR-C03","Concrete","k","base 1.5; band 1.2–2.0","W/(m·K)","300–400 °C","—","SRC-09/SRC-13/secondary","secondary","±30 %","SCREENING (weak, W-03)"],
 ["PR-C04","Concrete","Max operating T; first-heating","HEATCRETE stable to 450 °C; stepwise first heat-up mandatory","°C","—","—","SRC-09, SRC-10","measured/manufacturer","—","CONSTRAINT"],
 ["PR-A01","Air","ρ, cₚ, μ, k, Pr","CoolProp pseudo-pure air; table air_1atm.csv","SI","0–350 °C","101.325 kPa (scale ρ by P/P_ref at site)","SRC-29","evaluated","<1 % (typical for air EOS; confirm)","REFERENCE"],
 ["PR-S01","Carbon/stainless steel","Allowable stress S(T)","NOT OBTAINED — ASME II-D not accessed","MPa","—","—","—","—","—","OPEN (OI-21) — blocks CALC-07.4 numbers"],
 ["PR-S02","Steels, quartzite, concrete","Thermal expansion α","NOT OBTAINED from primary source","1/K","—","—","—","assumed (A-044)","±20 %","ASSUMPTION"],
 ["PR-I01","Insulation (mineral wool / calcium silicate)","k(T)","NOT OBTAINED — placeholder A-042","W/(m·K)","—","—","—","assumed","±20 %","ASSUMPTION"],
 ["PR-I02","Cladding","Emissivity","NOT OBTAINED — placeholder A-043","—","—","—","—","assumed","range 0.05–0.9","ASSUMPTION"],
 ["PR-H01","Commercial steel pipe","Absolute roughness","NOT OBTAINED from opened source — placeholder A-045 (0.045 mm)","m","—","—","—","assumed","±50 %","ASSUMPTION"],
]
with open(f"{R}/Property_Register.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(PH); w.writerows(P)

# ---------------- Assumptions append (A-035/36/37 superseded, new A-041..)
A = [
 ["A-035r","Thermocline bed porosity (supersedes A-035 = 0.30)","0.25 (range 0.22–0.30)","–","Measured 0.22–0.25 [SRC-06]; salt-filled bed","Alt-1 inventory, Ergun ΔP","Y","P05 revision"],
 ["A-036r","Quartzite filler ρ, cₚ (supersedes A-036)","2500; cₚ(T) per PR-F01","kg/m³; J/(kg·K)","[SRC-28] measured cₚ; ρ literature","Alt-1","Y","P05 revision"],
 ["A-037r","Concrete ρ, cₚ, k (supersedes A-037)","2250; 1026–1181 (200–400 °C); k 1.5 (1.2–2.0)","kg/m³; J/(kg·K); W/(m·K)","[SRC-12/13], secondary","Alt-2","Y","P05 revision"],
 ["A-041","Quartzite cₚ below 125 °C (cold start only)","linear between 830 J/kg·K at 25 °C and PR-F01 at 125 °C","J/(kg·K)","Bridges SRC-28 room value and fit; outside fit range","Alt-1 cold start only","N","P05 — registered extrapolation"],
 ["A-042","Insulation k(T): mineral wool","0.045 at 50 °C → 0.090 at 300 °C (linear); calcium silicate for hot faces >300 °C","W/(m·K)","[ASSUMED-ILLUSTRATIVE] pending manufacturer sheet / ASTM C547","Heat loss P08","Y","P05"],
 ["A-043","Cladding emissivity (aluminium, weathered)","0.15 (range 0.05–0.3); galvanised 0.3","–","[ASSUMED-ILLUSTRATIVE]","Radiation loss P08","Y","P05"],
 ["A-044","Linear thermal expansion","carbon steel 12.5e-6; stainless 17e-6; quartzite 11e-6; concrete 10e-6","1/K","[ASSUMED-ILLUSTRATIVE] typical handbook order of magnitude; not opened","Nozzle/ratcheting screening","Y","P05"],
 ["A-045","Commercial steel pipe roughness","4.5e-5","m","[ASSUMED-ILLUSTRATIVE] widely used Moody value; source not opened in P05","ΔP P09","Y","P05"],
 ["A-046","Extreme ambient maximum for surface/personnel checks","49","°C","Record 48.8 °C [SRC-30]; design max 46 °C retained for normal heat-loss case","P08","Y","P05"],
 ["A-047","Allowable stress for preliminary thickness","PARAMETRIC (no value assumed) until ASME II-D/IS 2062/IS 2002 data obtained","MPa","SR-1: allowable stresses must not be assumed","CALC-07.4","—","OPEN (OI-21)"],
 ["A-048","Therminol 66 cold-line protection","Heat tracing/keep-warm required where oil may fall below 11 °C (pumpability limit) — supersedes DBP-42 Alt statement","°C","[SRC-03] pumpability 11 °C (DR-52)","Alt-1/Alt-2 utilities","N","P05 correction"],
]
with open(f"{R}/Assumptions.csv", "a", newline="") as f:
    csv.writer(f).writerows(A)

# ---------------- Uncertainty append / revise
U = [
 ["U-09r","Quartzite cₚ; ρ; bed ε (supersedes U-09)","PR-F01; 2500; 0.25","±5 %; ±5 %; 0.22–0.30","Uniform","Measured cₚ (Australian rock, air); ρ literature; ε salt-filled","P15"],
 ["U-10r","Concrete cₚ; k (supersedes U-10)","1026–1181; 1.5","±10 %; 1.2–2.0","Uniform","Secondary/snippet data","P15"],
 ["U-21","Therminol 66 μ(T)","Table + ln μ–1/T","±10 %","Normal","Manufacturer only; CoolProp −5.7 % at 160 °C","P09/P15"],
 ["U-22","Therminol 66 p_v(T)","31 kPa at 300 °C","±10 %","Uniform","Manufacturer only","P07/P13"],
 ["U-23","Insulation k(T) (A-042)","0.045–0.090","±20 %","Uniform","Assumed","P08/P15"],
 ["U-24","Cladding emissivity (A-043)","0.15","0.05–0.3","Uniform","Assumed","P08"],
 ["U-25","Pipe roughness (A-045)","4.5e-5 m","±50 %","Uniform","Assumed","P09"],
 ["U-26","Wind speed (DBP-30)","5 m/s","1–10 m/s","Uniform","Not obtained from database","P08/P15"],
]
with open(f"{R}/Uncertainty.csv", "a", newline="") as f:
    csv.writer(f).writerows(U)

# ---------------- Open issues update
oi = list(csv.reader(open(f"{R}/Open_Issues.csv")))
upd = {
 "OI-12":"PARTLY ADDRESSED P05 (Boilers Act 2025 s.2(c); SMPV(U) 2016 definitions) — written determination from CIB Rajasthan/PESO still needed",
 "OI-13":"CLOSED P05 — scope gap CONFIRMED: API 650 Annex M ≤260 °C, API 620 ≤121 °C; 300 °C outside both (DR-55)",
 "OI-14":"PARTLY CLOSED P05 — quartzite cₚ measured (SRC-28), porosity measured (SRC-06); quartzite k, concrete k/cₚ remain secondary; oil and filler prices NOT OBTAINED",
 "OI-15":"PARTLY CLOSED P05 — 7 SP sources confirmed/corrected; rest marked NOT ACCESSED and barred as design inputs",
 "OI-16":"PARTLY CLOSED P05 — temperatures from IMD; DNI and wind NOT OBTAINED",
}
for r in oi[1:]:
    if r[0] in upd:
        r[-1] = upd[r[0]] if not upd[r[0]].startswith("CLOSED") else "CLOSED — " + upd[r[0]][7:]
oi += [
 ["OI-21","Obtain allowable stresses (SA-516 Gr 70 / IS 2062 / SA-106 B) at 230 °C and 330 °C","A-047, PR-S01","P07","P07","High","OPEN"],
 ["OI-22","Obtain current Eastman TF8695 to refresh T66 table","PR-T01…T06","P07 (before Alt freeze)","P16","Medium","OPEN"],
 ["OI-23","Obtain insulation k(T) manufacturer data and cladding emissivity","A-042, A-043","P08","P08","Medium","OPEN"],
 ["OI-24","Obtain RERC tariff order (demand charge conflict ₹300 vs ₹380/kVA·month) and absolute CEPCI","SRC-23, SRC-24","P14","P14","Medium","OPEN"],
 ["OI-25","Obtain primary pipe-roughness and K-value sources (Crane TP-410 / Hooper 2-K / Darby 3-K)","A-045","P09","P09","Medium","OPEN"],
 ["OI-26","Alt-1/Alt-2 tank design basis at 300 °C (no API tank scope) — decide route","DR-55, R-15","User → P07","P07","High","OPEN"],
]
with open(f"{R}/Open_Issues.csv", "w", newline="") as f:
    csv.writer(f).writerows(oi)
print("registers ok", len(new), len(P), len(A), len(U))
