<!--
================================================================================
ESMAP MULTI-TIER FRAMEWORK (MTF) AUTOMATED REPORT TEMPLATE — PLACEHOLDER INVENTORY
================================================================================
This master comment block documents every placeholder recognized and processed
by the automated MTF reporting pipeline (mtf_calibrator.py, 07_export.do, and
inject_report.py).

Placeholders follow standard mustache syntax: double curly braces enclosing the variable name.
All placeholders are replaced dynamically during calibration and report injection.

--------------------------------------------------------------------------------
1. METADATA & ADMINISTRATIVE CONFIGURATION PLACEHOLDERS
--------------------------------------------------------------------------------
{{COUNTRY_NAME}}               : Full official name of client country (e.g. Liberia, Guinea-Bissau)
{{SURVEY_YEAR}}                : Survey implementation / fieldwork year (e.g. 2024)
{{CURRENCY_CODE}}              : ISO 3-letter local currency code (e.g. LRD, NAD, XOF)
{{ADMIN1_COUNT}}               : Total count of Admin 1 subnational divisions (e.g. 15, 9)
{{ADMIN1_UNIT_LABEL}}          : Singular Admin 1 unit name capitalized (e.g. County, Region)
{{ADMIN1_UNIT_LABEL_PLURAL}}   : Plural Admin 1 unit name capitalized (e.g. Counties, Regions)
{{STRATA_COUNT}}               : Total survey sampling strata count (Admin 1 × Locality)
{{COOKSTOVE_TYPOLOGY_TABLE}}   : Pre-rendered Markdown table for Box 3 from cookstove_calibration.csv
{{COOKSTOVE_STATS_TABLE_ROWS}} : Pre-rendered Markdown rows for Table 3.1 from cookstove_calibration.csv

--------------------------------------------------------------------------------
2. PUBLICATION VISUALIZATION CHARTS (14 SEQUENTIAL SUITE FIGURES)
--------------------------------------------------------------------------------
{{CHART_ELEC_TIERS}}           : Figure 1  — Electricity Tier Distribution (01_elec_tier_distribution.png)
{{CHART_SOURCE_MIX}}           : Figure 2  — Technology Source Mix & Dry-Cell Exclusion (11_electricity_source_mix.png)
{{CHART_SOLAR_TYPOLOGY}}       : Figure 2B — Off-Grid Solar Device Typology (02b_solar_device_breakdown.png)
{{CHART_QUINTILE_CURVE}}       : Figure 3  — Access Across Expenditure Quintiles (04_quintile_access_curve.png)
{{CHART_UNDER_GRID}}           : Figure 4  — Under-the-Grid Densification Funnel (10_under_the_grid_funnel.png)
{{CHART_GRID_BARRIERS}}        : Figure 5  — Stated Barriers to Gaining Grid Connection (06_grid_barriers_wtp.png)
{{CHART_WTP_GRID}}             : Figure 6  — Grid Connection WTP Cumulative Demand Curve (12a_wtp_grid_connection.png)
{{CHART_WTP_SOLAR}}            : Figure 7  — Off-Grid Solar WTP Cumulative Demand Curve (12b_wtp_solar_device.png)
{{CHART_STOVE_FUELS}}          : Figure 8  — Primary Cookstove Typology & Fuel Mix (07_stove_technology_fuels.png)
{{CHART_COOKING_TIERS}}        : Figure 9  — MECS Cooking Tier Distribution (02_cooking_tier_distribution.png)
{{CHART_STOVE_STACKING}}       : Figure 10 — Clean Cooking Stacking & Exposure Dilution (14_stove_stacking_matrix.png)
{{CHART_WTP_COOKSTOVE}}        : Figure 11 — Clean Cookstove WTP Cumulative Demand Curve (12c_wtp_cookstove.png)
{{CHART_GENDER_ACCESS}}        : Figure 12 — Gender Demographics, Credit & Access Parity (08_gender_demographics_access.png)
{{CHART_GENDER_FUEL}}          : Figure 13 — Gender Time-Use Burden for Fuel Collection (05_gender_fuel_collection_time.png)

--------------------------------------------------------------------------------
3. EXECUTIVE SUMMARY & TABLE 1.1 DASHBOARD PLACEHOLDERS
--------------------------------------------------------------------------------
{{ELEC_ACC_NAT}}               : Electricity access rate (Tier 1+) nationwide (%) [JSON: ELEC_ACC_NAT]
{{ELEC_ACC_URB}}               : Electricity access rate (Tier 1+) urban (%) [JSON: ELEC_ACC_URB]
{{ELEC_ACC_RUR}}               : Electricity access rate (Tier 1+) rural (%) [JSON: ELEC_ACC_RUR]
{{ELEC_T0_NAT}}                : Electricity Tier 0 rate nationwide (%) [JSON: ELEC_T0_NAT]
{{ELEC_T0_URB}}                : Electricity Tier 0 rate urban (%) [JSON: ELEC_T0_URB]
{{ELEC_T0_RUR}}                : Electricity Tier 0 rate rural (%) [JSON: ELEC_T0_RUR]
{{ELEC_T45_NAT}}               : High electricity access rate (Tier 4–5) nationwide (%) [JSON: ELEC_T45_NAT]
{{ELEC_T45_URB}}               : High electricity access rate (Tier 4–5) urban (%) [JSON: ELEC_T45_URB]
{{ELEC_T45_RUR}}               : High electricity access rate (Tier 4–5) rural (%) [JSON: ELEC_T45_RUR]
{{GRID_ACC_NAT}}               : Main electricity source: national grid nationwide (%) [JSON: GRID_ACC_NAT]
{{GRID_ACC_URB}}               : Main electricity source: national grid urban (%) [JSON: GRID_ACC_URB]
{{GRID_ACC_RUR}}               : Main electricity source: national grid rural (%) [JSON: GRID_ACC_RUR]
{{SOLAR_ACC_NAT}}              : Main electricity source: off-grid solar nationwide (%) [JSON: SOLAR_ACC_NAT]
{{SOLAR_ACC_URB}}              : Main electricity source: off-grid solar urban (%) [JSON: SOLAR_ACC_URB]
{{SOLAR_ACC_RUR}}              : Main electricity source: off-grid solar rural (%) [JSON: SOLAR_ACC_RUR]
{{MECS_ACC_NAT}}               : Modern Energy Cooking Services (MECS Tier 1+) nationwide (%) [JSON: MECS_ACC_NAT]
{{MECS_ACC_URB}}               : Modern Energy Cooking Services (MECS Tier 1+) urban (%) [JSON: MECS_ACC_URB]
{{MECS_ACC_RUR}}               : Modern Energy Cooking Services (MECS Tier 1+) rural (%) [JSON: MECS_ACC_RUR]
{{TRANS_COOK_NAT}}             : Transitional cooking (MECS Tier 2–3) nationwide (%) [JSON: TRANS_COOK_NAT]
{{TRANS_COOK_URB}}             : Transitional cooking (MECS Tier 2–3) urban (%) [JSON: TRANS_COOK_URB]
{{TRANS_COOK_RUR}}             : Transitional cooking (MECS Tier 2–3) rural (%) [JSON: TRANS_COOK_RUR]
{{COOK_T0_NAT}}                : Cooking Tier 0 (unimproved/high exposure) nationwide (%) [JSON: COOK_T0_NAT]
{{COOK_T0_URB}}                : Cooking Tier 0 (unimproved/high exposure) urban (%) [JSON: COOK_T0_URB]
{{COOK_T0_RUR}}                : Cooking Tier 0 (unimproved/high exposure) rural (%) [JSON: COOK_T0_RUR]
{{COOK_T01_NAT}}               : Cooking Tiers 0-1 (No Access) nationwide (%) [JSON: COOK_T01_NAT]
{{COOK_T01_URB}}               : Cooking Tiers 0-1 (No Access) urban (%) [JSON: COOK_T01_URB]
{{COOK_T01_RUR}}               : Cooking Tiers 0-1 (No Access) rural (%) [JSON: COOK_T01_RUR]
{{CLEAN_STOVE_NAT}}            : Primary stove clean fuels (LPG/Electric) nationwide (%) [JSON: CLEAN_STOVE_NAT]
{{CLEAN_STOVE_URB}}            : Primary stove clean fuels (LPG/Electric) urban (%) [JSON: CLEAN_STOVE_URB]
{{CLEAN_STOVE_RUR}}            : Primary stove clean fuels (LPG/Electric) rural (%) [JSON: CLEAN_STOVE_RUR]
{{THREESTONE_NAT}}             : Primary stove three-stone fire / open flame nationwide (%) [JSON: THREESTONE_NAT]
{{THREESTONE_URB}}             : Primary stove three-stone fire / open flame urban (%) [JSON: THREESTONE_URB]
{{THREESTONE_RUR}}             : Primary stove three-stone fire / open flame rural (%) [JSON: THREESTONE_RUR]
{{UNDER_THE_GRID_NAT}}         : Households residing in electrified EAs nationwide (%) [JSON: UNDER_THE_GRID_NAT]
{{UNDER_THE_GRID_URB}}         : Households residing in electrified EAs urban (%) [JSON: UNDER_THE_GRID_URB]
{{UNDER_THE_GRID_RUR}}         : Households residing in electrified EAs rural (%) [JSON: UNDER_THE_GRID_RUR]
{{UNDER_GRID_UNCONNECTED_NAT}} : Households in electrified EAs without connection nationwide (%) [JSON: UNDER_GRID_UNCONNECTED_NAT]
{{UNDER_GRID_UNCONNECTED_URB}} : Households in electrified EAs without connection urban (%) [JSON: UNDER_GRID_UNCONNECTED_URB]
{{UNDER_GRID_UNCONNECTED_RUR}} : Households in electrified EAs without connection rural (%) [JSON: UNDER_GRID_UNCONNECTED_RUR]
{{GRID_UPTAKE_NAT}}            : Grid connection uptake rate in electrified EAs nationwide (%) [JSON: GRID_UPTAKE_NAT]
{{GRID_UPTAKE_URB}}            : Grid connection uptake rate in electrified EAs urban (%) [JSON: GRID_UPTAKE_URB]
{{GRID_UPTAKE_RUR}}            : Grid connection uptake rate in electrified EAs rural (%) [JSON: GRID_UPTAKE_RUR]
{{AVG_OUTAGES_PER_WEEK}}       : Average weekly unexpected power outages for grid users [JSON: AVG_OUTAGES_PER_WEEK]
{{OUTAGES_LT3_WK}}             : Grid households experiencing <3 outages per week (%) [JSON: OUTAGES_LT3_WK]
{{OUTAGES_3TO14_WK}}           : Grid households experiencing 3–14 outages per week (%) [JSON: OUTAGES_3TO14_WK]
{{OUTAGES_GT14_WK}}            : Grid households experiencing >14 outages per week (%) [JSON: OUTAGES_GT14_WK]
{{PCT_VOLTAGE_DAMAGE}}         : Grid households reporting appliance voltage surge damage (%) [JSON: PCT_VOLTAGE_DAMAGE]
{{PCT_EVE_SHORTAGE}}           : Grid households with evening supply deficit (<4h) (%) [JSON: PCT_EVE_SHORTAGE]
{{BARRIER_COST_NAT}}           : Primary barrier: upfront connection fee too high (%) [JSON: BARRIER_COST_NAT]
{{BARRIER_DIST_NAT}}           : Primary barrier: distance to low-voltage network (%) [JSON: BARRIER_DIST_NAT]
{{WTP_GRID_UPFRONT_NAT}}       : Stated WTP for grid connection upfront nationwide (%) [JSON: WTP_GRID_UPFRONT_NAT]
{{WTP_GRID_12M_NAT}}           : Stated WTP for grid connection over 12 months nationwide (%) [JSON: WTP_GRID_12M_NAT]
{{WTP_GRID_WAIVED_NAT}}         : Stated WTP for grid connection if fee completely waived (%) [JSON: WTP_GRID_WAIVED_NAT]
{{WTP_GRID_NEVER_NAT}}         : Stated refusal rate even if connection fee waived (%) [JSON: WTP_GRID_NEVER_NAT]
{{REFUSE_WIRING_COST_NAT}}     : Refusing/hesitant households citing internal wiring barrier (%) [JSON: REFUSE_WIRING_COST_NAT]
{{PCT_SL_STUCK_T1}}            : Solar lantern users constrained to basic Tier 1 service (%) [JSON: PCT_SL_STUCK_T1]
{{STOVE_3STONE_R}}             : Three-stone open fire primary reliance rural (%) [JSON: STOVE_3STONE_R]
{{STOVE_3STONE_U}}             : Three-stone open fire primary reliance urban (%) [JSON: STOVE_3STONE_U]
{{STOVE_TRAD_N}}               : Traditional metal/ceramic stove primary reliance nationwide (%) [JSON: STOVE_TRAD_N]
{{STOVE_ICS_N}}                : Improved cookstove (ICS) primary reliance nationwide (%) [JSON: STOVE_ICS_N]
{{STOVE_ELEC_N}}               : Electric stove primary reliance nationwide (%) [JSON: STOVE_ELEC_N]
{{STOVE_ELEC_U}}               : Electric stove primary reliance urban (%) [JSON: STOVE_ELEC_U]
{{STOVE_ELEC_R}}               : Electric stove primary reliance rural (%) [JSON: STOVE_ELEC_R]
{{COOK_T5_URB}}                : Cooking Tier 5 access rate urban (%) [JSON: COOK_T5_URB]
{{COOK_T5_RUR}}                : Cooking Tier 5 access rate rural (%) [JSON: COOK_T5_RUR]
{{PCT_CLEAN_STOVE_OWNERSHIP}}  : Households owning at least one clean cooking device (%) [JSON: PCT_CLEAN_STOVE_OWNERSHIP]
{{PCT_STOVE_STACKING}}         : Clean stove owners who stack with traditional stoves (%) [JSON: PCT_STOVE_STACKING]
{{PCT_STACKING_DILUTION}}      : Clean owners remaining in Exposure Tier 0-1 due to stacking (%) [JSON: PCT_STACKING_DILUTION]
{{HR_3STONE_NAT}}              : Mean weekly cooking hours: Three-stone fire [JSON: HR_3STONE_NAT]
{{HR_TRAD_NAT}}                : Mean weekly cooking hours: Traditional charcoal stove [JSON: HR_TRAD_NAT]
{{HR_ICS_NAT}}                 : Mean weekly cooking hours: Improved cookstove (ICS) [JSON: HR_ICS_NAT]
{{HR_LPG_NAT}}                 : Mean weekly cooking hours: LPG stove [JSON: HR_LPG_NAT]
{{HR_ELEC_NAT}}                : Mean weekly cooking hours: Electric stove [JSON: HR_ELEC_NAT]
{{FHH_SHARE}}                  : Share of female-headed households nationwide (%) [JSON: FHH_SHARE]
{{MHH_SHARE}}                  : Share of male-headed households nationwide (%) [JSON: MHH_SHARE]
{{HEAD_AGE_FHH}}               : Average age of female household heads (years) [JSON: HEAD_AGE_FHH]
{{HEAD_AGE_MHH}}               : Average age of male household heads (years) [JSON: HEAD_AGE_MHH]
{{HEAD_MARITAL_WIDOW_FHH}}     : Widowed rate among female household heads (%) [JSON: HEAD_MARITAL_WIDOW_FHH]
{{HEAD_MARITAL_WIDOW_MHH}}     : Widowed rate among male household heads (%) [JSON: HEAD_MARITAL_WIDOW_MHH]
{{CREDIT_ACCESS_FHH}}          : Credit access from any source (formal or informal) among female heads (%) [JSON: CREDIT_ACCESS_FHH]
{{CREDIT_ACCESS_MHH}}          : Credit access from any source (formal or informal) among male heads (%) [JSON: CREDIT_ACCESS_MHH]
{{WTP_GRID_UPFRONT_FHH}}       : Upfront grid connection WTP among female-headed HHs (%) [JSON: WTP_GRID_UPFRONT_FHH]
{{WTP_GRID_UPFRONT_MHH}}       : Upfront grid connection WTP among male-headed HHs (%) [JSON: WTP_GRID_UPFRONT_MHH]
{{WTP_GRID_12M_FHH}}           : 12-month installment grid WTP among female-headed HHs (%) [JSON: WTP_GRID_12M_FHH]
{{COOK_DEC_FEMALE_NAT}}        : Cookstove purchase decisions made by female members (%) [JSON: COOK_DEC_FEMALE_NAT]
{{COOK_DEC_MALE_NAT}}          : Cookstove purchase decisions made by male members (%) [JSON: COOK_DEC_MALE_NAT]
{{COOK_DEC_JOINT_NAT}}         : Cookstove purchase decisions made jointly (%) [JSON: COOK_DEC_JOINT_NAT]
{{WOMEN_COOK_TIME}}            : Mean daily cooking time for adult women (minutes/day) [JSON: WOMEN_COOK_TIME]
{{MEN_COOK_TIME}}              : Mean daily cooking time for adult men (minutes/day) [JSON: MEN_COOK_TIME]
{{WOMEN_FUEL_TIME}}            : Mean daily fuelwood gathering time for adult women (min/day) [JSON: WOMEN_FUEL_TIME]
{{MEN_FUEL_TIME}}              : Mean daily fuelwood gathering time for adult men (min/day) [JSON: MEN_FUEL_TIME]
{{WOMEN_FUEL_WORKDAYS}}        : Annual full working days (8h) lost to fuelwood collection [JSON: WOMEN_FUEL_WORKDAYS]

--------------------------------------------------------------------------------
4. CHAPTER 2: ELECTRICITY DIAGNOSTIC & TABLE 2.1 PLACEHOLDERS
--------------------------------------------------------------------------------
{{ELEC_T0_N}} / {{ELEC_T0_U}} / {{ELEC_T0_R}} : Tier 0 National, Urban, Rural (%) [JSON: ELEC_T0_N / U / R]
{{ELEC_T1_N}} / {{ELEC_T1_U}} / {{ELEC_T1_R}} : Tier 1 National, Urban, Rural (%) [JSON: ELEC_T1_N / U / R]
{{ELEC_T2_N}} / {{ELEC_T2_U}} / {{ELEC_T2_R}} : Tier 2 National, Urban, Rural (%) [JSON: ELEC_T2_N / U / R]
{{ELEC_T3_N}} / {{ELEC_T3_U}} / {{ELEC_T3_R}} : Tier 3 National, Urban, Rural (%) [JSON: ELEC_T3_N / U / R]
{{ELEC_T4_N}} / {{ELEC_T4_U}} / {{ELEC_T4_R}} : Tier 4 National, Urban, Rural (%) [JSON: ELEC_T4_N / U / R]
{{ELEC_T5_N}} / {{ELEC_T5_U}} / {{ELEC_T5_R}} : Tier 5 National, Urban, Rural (%) [JSON: ELEC_T5_N / U / R]
{{Q1_ELEC_ACC}} ... {{Q5_ELEC_ACC}}           : Electricity access by expenditure quintile Q1–Q5 (%) [JSON: Q1_ELEC_ACC ... Q5_ELEC_ACC]
{{Q1_MECS_ACC}} ... {{Q5_MECS_ACC}}           : MECS cooking access by expenditure quintile Q1–Q5 (%) [JSON: Q1_MECS_ACC ... Q5_MECS_ACC]
{{IS_VERYLOW_NAT/URB/RUR}}                    : Ownership of Tier 1 Very Low-Load appliances (%) [JSON: IS_VERYLOW_NAT/URB/RUR]
{{IS_LOW_NAT/URB/RUR}}                        : Ownership of Tier 2 Low-Load appliances (%) [JSON: IS_LOW_NAT/URB/RUR]
{{IS_MED_NAT/URB/RUR}}                        : Ownership of Tier 3 Medium-Load appliances (%) [JSON: IS_MED_NAT/URB/RUR]
{{IS_HIGH_NAT/URB/RUR}}                       : Ownership of Tier 4 High-Load appliances (%) [JSON: IS_HIGH_NAT/URB/RUR]
{{IS_VERYHIGH_NAT/URB/RUR}}                   : Ownership of Tier 5 Very High-Load appliances (%) [JSON: IS_VERYHIGH_NAT/URB/RUR]
{{HAS_LIGHTS_NAT}}                            : Households with electric lighting points (%) [JSON: HAS_LIGHTS_NAT]
{{HAS_CHARGER_NAT}}                           : Households with mobile phone charger (%) [JSON: HAS_CHARGER_NAT]
{{HAS_RADIO_NAT}}                             : Households with radio / sound system (%) [JSON: HAS_RADIO_NAT]
{{HAS_TV_NAT}}                                : Households with television (%) [JSON: HAS_TV_NAT]
{{HAS_FAN_NAT}}                               : Households with electric fan (%) [JSON: HAS_FAN_NAT]
{{HAS_FRIDGE_NAT}}                            : Households with refrigerator / freezer (%) [JSON: HAS_FRIDGE_NAT]
{{HAS_IRON_NAT}}                              : Households with electric iron (%) [JSON: HAS_IRON_NAT]
{{HAS_MICRO_NAT}}                             : Households with microwave (%) [JSON: HAS_MICRO_NAT]
{{HAS_WASH_NAT}}                              : Households with washing machine (%) [JSON: HAS_WASH_NAT]
{{HAS_AC_NAT}}                                : Households with air conditioning (%) [JSON: HAS_AC_NAT]
{{HAS_GEYSER_NAT}}                            : Households with water heater / geyser (%) [JSON: HAS_GEYSER_NAT]
{{HAS_ELECTRIC_LIGHTS_NAT}}                    : Households with electric lighting points (%) [JSON: HAS_ELECTRIC_LIGHTS_NAT]
{{HAS_SOLAR_LIGHTS_NAT}}                       : Households with solar lighting points (%) [JSON: HAS_SOLAR_LIGHTS_NAT]
{{HAS_ANY_LIGHTS_NAT}}                         : Households with any electric or solar lights (%) [JSON: HAS_ANY_LIGHTS_NAT]
{{GRID_YEARS_NAT/URB/RUR}}                    : Mean years connected to national grid [JSON: GRID_YEARS_NAT/URB/RUR]
{{GRID_WAIT_DAYS_NAT}}                        : Mean days elapsed to obtain connection [JSON: GRID_WAIT_DAYS_NAT]
{{GRID_MONTHLY_SPEND_NAT/URB/RUR}}            : Mean monthly grid electricity spending (currency) [JSON: GRID_MONTHLY_SPEND_NAT/URB/RUR]
{{BARRIER_COST_URB/RUR}}                      : Connection fee barrier in urban/rural areas (%) [JSON: BARRIER_COST_URB/RUR]
{{BARRIER_DIST_URB/RUR}}                      : Grid distance barrier in urban/rural areas (%) [JSON: BARRIER_DIST_URB/RUR]
{{BARRIER_TARIFF_NAT/URB/RUR}}                : High monthly tariff barrier (%) [JSON: BARRIER_TARIFF_NAT/URB/RUR]
{{BARRIER_LANDLORD_NAT/URB/RUR}}              : Landlord permission / tenancy barrier (%) [JSON: BARRIER_LANDLORD_NAT/URB/RUR]
{{BARRIER_UNREL_NAT/URB/RUR}}                 : Unreliable service deterrent barrier (%) [JSON: BARRIER_UNREL_NAT/URB/RUR]
{{BARRIER_ADMIN_NAT/URB/RUR}}                 : Administrative delay / bureaucracy barrier (%) [JSON: BARRIER_ADMIN_NAT/URB/RUR]
{{WTP_GRID_UPFRONT_URB/RUR}}                  : Upfront grid WTP in urban/rural areas (%) [JSON: WTP_GRID_UPFRONT_URB/RUR]
{{WTP_GRID_3M_NAT}}                           : Grid connection WTP under 3-month plan (%) [JSON: WTP_GRID_3M_NAT]
{{WTP_GRID_6M_NAT}}                           : Grid connection WTP under 6-month plan (%) [JSON: WTP_GRID_6M_NAT]
{{WTP_GRID_WAIVED_NAT}}                       : Grid connection WTP if fee completely waived (%) [JSON: WTP_GRID_WAIVED_NAT]
{{WTP_SOLAR_UPFRONT_NAT}}                     : Solar Home System WTP upfront nationwide (%) [JSON: WTP_SOLAR_UPFRONT_NAT]
{{WTP_SOLAR_6M_NAT}}                          : Solar Home System WTP under 6-month plan (%) [JSON: WTP_SOLAR_6M_NAT]
{{WTP_SOLAR_12M_NAT}}                         : Solar Home System WTP under 12-month plan (%) [JSON: WTP_SOLAR_12M_NAT]
{{WTP_SOLAR_24M_NAT}}                         : Solar Home System WTP under 24-month plan (%) [JSON: WTP_SOLAR_24M_NAT]
{{WTP_SOLAR_NEVER_NAT}}                       : Share refusing solar purchase regardless of terms (%) [JSON: WTP_SOLAR_NEVER_NAT]
{{REFUSE_SOLAR_COST_NAT}}                     : Solar refusers citing unaffordable device cost (%) [JSON: REFUSE_SOLAR_COST_NAT]
{{OFF_GRID_FUND_AWARE_NAT/URB/RUR}}           : Awareness of government off-grid fund/revolving loan (%) [JSON: SRF_AWARE_* / OFF_GRID_FUND_AWARE_*]
{{GRID_BACKUP_CANDLE_NAT/URB/RUR}}            : Grid backup lighting: candles (%) [JSON: GRID_BACKUP_CANDLE_NAT/URB/RUR]
{{GRID_BACKUP_TORCH_NAT}}                     : Grid backup lighting: dry-cell torch (%) [JSON: GRID_BACKUP_TORCH_NAT]
{{GRID_BACKUP_SOLAR_NAT}}                     : Grid backup lighting: solar lantern / SHS (%) [JSON: GRID_BACKUP_SOLAR_NAT]
{{GRID_BACKUP_NONE_NAT}}                      : Grid backup lighting: no alternative source (%) [JSON: GRID_BACKUP_NONE_NAT]

--------------------------------------------------------------------------------
5. CHAPTER 3: MODERN ENERGY COOKING SOLUTIONS & TABLE 3.1 PLACEHOLDERS
--------------------------------------------------------------------------------
{{COOK_T0_NAT}} ... {{COOK_T5_NAT}}           : MECS Cooking Tiers 0 to 5 nationwide (%) [JSON: COOK_T0_NAT ... COOK_T5_NAT]
{{COOK_T0_URB}} ... {{COOK_T5_URB}}           : MECS Cooking Tiers 0 to 5 urban (%) [JSON: COOK_T0_URB ... COOK_T5_URB]
{{COOK_T0_RUR}} ... {{COOK_T5_RUR}}           : MECS Cooking Tiers 0 to 5 rural (%) [JSON: COOK_T0_RUR ... COOK_T5_RUR]
{{STOVE_3STONE_N/U/R}}                        : Three-stone open fire adoption National, Urban, Rural (%) [JSON: STOVE_3STONE_N / U / R]
{{STOVE_TRAD_N/U/R}}                          : Traditional stove adoption National, Urban, Rural (%) [JSON: STOVE_TRAD_N / U / R]
{{STOVE_ICS_N/U/R}}                           : Improved cookstove (ICS) adoption National, Urban, Rural (%) [JSON: STOVE_ICS_N / U / R]
{{STOVE_CLEAN_N/U/R}}                         : Clean fuel (LPG/Biogas) adoption National, Urban, Rural (%) [JSON: STOVE_CLEAN_N / U / R]
{{STOVE_ELEC_N/U/R}}                          : Electric stove adoption National, Urban, Rural (%) [JSON: STOVE_ELEC_N / U / R]
{{ELEC_STOVE_GRID_NAT}}                       : Electric stove ownership among grid-connected HHs (%) [JSON: ELEC_STOVE_GRID_NAT]

--------------------------------------------------------------------------------
6. CHAPTER 4: GENDER ANALYSIS & TABLE 4.1 PLACEHOLDERS
--------------------------------------------------------------------------------
{{MHH_SHARE}} / {{FHH_SHARE}}                  : Share of male / female-headed households (%) [JSON: MHH_SHARE / FHH_SHARE]
{{HEAD_AGE_MHH}} / {{HEAD_AGE_FHH}}           : Average age of male / female head (years) [JSON: HEAD_AGE_MHH / HEAD_AGE_FHH]
{{HEAD_AGE_NAT}}                              : National average age of household head (years) [JSON: HEAD_AGE_NAT]
{{HEAD_EDUC_NONE_MHH/FHH/NAT}}                : Head has no formal education for MHH, FHH, National (%) [JSON: MHH/FHH/NAT]
{{HEAD_EDUC_PRIM_MHH/FHH/NAT}}                : Head completed primary education for MHH, FHH, National (%) [JSON: MHH/FHH/NAT]
{{HEAD_EDUC_SEC_MHH/FHH/NAT}}                 : Head completed secondary education for MHH, FHH, National (%) [JSON: MHH/FHH/NAT]
{{HEAD_EDUC_HIGH_MHH/FHH/NAT}}                : Head completed higher education for MHH, FHH, National (%) [JSON: MHH/FHH/NAT]
{{HEAD_MARITAL_MARRIED_MHH/FHH/NAT}}          : Head is married / cohabiting for MHH, FHH, National (%) [JSON: MHH/FHH/NAT]
{{HEAD_MARITAL_WIDOW_MHH/FHH/NAT}}            : Head is widowed for MHH, FHH, National (%) [JSON: MHH/FHH/NAT]
{{CREDIT_ACCESS_MHH/FHH/NAT}}                 : Head has access to credit/loans for MHH, FHH, National (%) [JSON: MHH/FHH/NAT]
{{MHH_ELEC_ACC}} / {{FHH_ELEC_ACC}}           : Electricity access rate (Tier 1+) for MHH / FHH (%) [JSON: MHH_ELEC_ACC / FHH_ELEC_ACC]
{{MHH_MECS_ACC}} / {{FHH_MECS_ACC}}           : MECS cooking access rate for MHH / FHH (%) [JSON: MHH_MECS_ACC / FHH_MECS_ACC]
{{WTP_GRID_UPFRONT_MHH/FHH}}                  : Grid connection upfront WTP for MHH / FHH (%) [JSON: WTP_GRID_UPFRONT_MHH/FHH]
{{WTP_GRID_12M_MHH/FHH}}                      : Grid connection 12-month installment WTP for MHH / FHH (%) [JSON: WTP_GRID_12M_MHH/FHH]
{{WTP_SOLAR_UPFRONT_MHH/FHH}}                 : Solar Home System upfront WTP for MHH / FHH (%) [JSON: WTP_SOLAR_UPFRONT_MHH/FHH]

--------------------------------------------------------------------------------
7. REGIONAL / SUBNATIONAL PLACEHOLDERS (OPTIONAL MODULE / ANNEX)
--------------------------------------------------------------------------------
{{REG_<REGION>_ELEC}}                         : Electricity access rate in specific subnational region (%)
{{REG_<REGION>_GRID}}                         : Grid access rate in specific subnational region (%)
{{REG_<REGION>_SOLAR}}                        : Off-grid solar access rate in specific subnational region (%)
{{REG_<REGION>_T45}}                          : High electricity access rate (Tier 4-5) in region (%)
{{REG_<REGION>_MECS}}                         : MECS clean cooking access rate in region (%)
================================================================================
-->

# ESMAP | BEYOND CONNECTIONS: {{COUNTRY_NAME}} ENERGY ACCESS DIAGNOSTIC REPORT
## REPUBLIC OF {{COUNTRY_NAME}}
### National Household Energy Access Diagnostic Based on the Multi-Tier Framework
**World Bank Group | Energy Sector Management Assistance Program (ESMAP)**  
*In Collaboration with the National Ministry Responsible for Energy and Relevant Utility Entities*  
*Publication Series: Beyond Connections — Energy Access Redefined*

---

## ACKNOWLEDGMENTS

This Energy Access Diagnostic Report presents the empirical baseline findings of the {{SURVEY_YEAR}} Multi-Tier Framework (MTF) National Household Survey in {{COUNTRY_NAME}}. The World Bank Group and the Energy Sector Management Assistance Program (ESMAP) express their deep gratitude to the Government of {{COUNTRY_NAME}}, particularly the Ministry responsible for energy policy, the national power utility, regulatory authorities, and regional administrative directorates. The analytical team acknowledges the critical partnership of the National Bureau of Statistics and survey field enumerators who conducted extensive household interviews across all {{ADMIN1_COUNT}} administrative {{ADMIN1_UNIT_LABEL_PLURAL}} under challenging field conditions.

Special recognition is extended to the thousands of surveyed households across urban centers, formal settlements, peri-urban corridors, and rural communities who generously shared detailed information regarding their energy expenditures, lighting sources, cooking habits, and service quality constraints. The diagnostic report was prepared by a World Bank task team under the leadership of ESMAP, incorporating peer review and technical contributions from international energy specialists, utility engineers, and econometric modelers.

---

## TABLE OF ABBREVIATIONS

| Acronym | Definition |
| :--- | :--- |
| **AC** | Air Conditioner / Alternating Current |
| **AfDB** | African Development Bank |
| **AVR** | Automatic Voltage Regulator |
| **CAPI** | Computer-Assisted Personal Interviewing |
| **CFL** | Compact Fluorescent Lamp |
| **CI** | Confidence Interval (95% Logit-Transformed) |
| **CRM** | Cylinder Recirculation Model (LPG Distribution) |
| **DC** | Direct Current |
| **DRE** | Decentralized Renewable Energy |
| **EA** | Enumeration Area (Primary Sampling Unit) |
| **EPC** | Electric Pressure Cooker |
| **ESMAP** | Energy Sector Management Assistance Program |
| **FHH** | Female-Headed Household |
| **GDP** | Gross Domestic Product |
| **GEAP / GEAPP** | Global Energy Alliance for People and Planet |
| **HAP** | Household Air Pollution |
| **ICS** | Improved Cookstove |
| **IDA** | International Development Association (World Bank) |
| **IEC** | International Electrotechnical Commission |
| **IEA** | International Energy Agency |
| **LISGIS** | Liberia Institute of Statistics and Geo-Information Services |
| **ISO** | International Organization for Standardization |
| **kWh** | Kilowatt-hour |
| **LED** | Light-Emitting Diode |
| **LPG** | Liquefied Petroleum Gas |
| **M300** | Mission 300 Africa Energy Compact (World Bank / AfDB) |
| **MECS** | Modern Energy Cooking Services |
| **MHH** | Male-Headed Household |
| **MTF** | Multi-Tier Framework |
| **OPEC** | Organization of the Petroleum Exporting Countries |
| **PAYGo** | Pay-As-You-Go Mobile Digital Financing |
| **PM2.5** | Fine Particulate Matter (< 2.5 micrometers in aerodynamic diameter) |
| **PPS** | Probability Proportional to Size |
| **PSU** | Primary Sampling Unit |
| **PUE** | Productive Use of Energy |
| **RBF** | Results-Based Financing |
| **SDG** | Sustainable Development Goal |
| **SHS** | Solar Home System |
| **SLS** | Solar Lighting System |
| **SREP** | Scaling Up Renewable Energy Program in Low Income Countries |
| **STC** | Short-Term Consultant |
| **UNSD** | United Nations Statistics Division |
| **VAT** | Value-Added Tax |
| **VPT** | Voluntary Performance Targets (ISO Cookstove Standards) |
| **W** | Watt |
| **WHO** | World Health Organization |
| **WTP** | Willingness to Pay |

---

## CURRENCY EQUIVALENTS AND SURVEY METADATA

* **National Currency Unit:** `{{CURRENCY_CODE}}`
* **Currency Reporting:** All monetary figures relating to electricity tariffs, household grid expenditures, willingness-to-pay bidding thresholds, and cooking fuel costs are expressed in `{{CURRENCY_CODE}}` unless explicitly denominated in United States Dollars (US$).
* **Survey Reference Year:** `{{SURVEY_YEAR}}`
* **Geographic Coverage:** National representative sample across all `{{ADMIN1_COUNT}}` administrative `{{ADMIN1_UNIT_LABEL_PLURAL}}`, stratified into `{{STRATA_COUNT}}` distinct urban and rural sampling domains.

---

## EXECUTIVE SUMMARY

### 1. National Context, Survey Background, and SDG 7 Alignment

Access to affordable, reliable, sustainable, and modern energy is an indispensable foundation for economic development, human capital formation, poverty reduction, and industrial transformation. Sustainable Development Goal 7 (SDG 7) establishes two primary global access targets: Target 7.1.1 calls for universal access to electricity by 2030, while Target 7.1.2 mandates universal access to clean cooking fuels and modern technologies. For decades, international monitoring frameworks tracked progress toward these objectives through simplistic binary metrics—classifying households merely as connected or unconnected to the electric grid, and categorizing cooking practices broadly as clean or polluting.

However, binary metrics fail to capture the profound operational realities experienced by households on the ground. A grid connection that delivers erratic power characterized by frequent blackouts, severe voltage sags, and prolonged evening outages cannot operate productive machinery, refrigerate food, or support digital livelihoods. Similarly, a household that acquires a modern liquefied petroleum gas (LPG) stove but continues to cook staple foods over a traditional open biomass fire remains exposed to hazardous levels of fine particulate matter ($PM_{2.5}$) and carbon monoxide ($CO$).

To resolve these analytical deficiencies, the Energy Sector Management Assistance Program (ESMAP) and the World Bank developed the **Multi-Tier Framework (MTF)**. The MTF redefines energy access as a multi-dimensional continuum of service ranging from **Tier 0 (no access or sub-basic service)** to **Tier 5 (continuous, high-capacity, reliable, and safe modern energy)**.

This diagnostic report presents the comprehensive empirical findings of the **{{SURVEY_YEAR}} Multi-Tier Framework National Household Survey** in {{COUNTRY_NAME}}. The survey was administered using Computer-Assisted Personal Interviewing (CAPI) across a nationally representative sample covering all {{ADMIN1_COUNT}} administrative {{ADMIN1_UNIT_LABEL_PLURAL}} and {{STRATA_COUNT}} sampling strata. By evaluating the performance of electricity services across seven technical attributes and assessing cooking practices across six service dimensions, this diagnostic provides policymakers, utility managers, regulatory authorities, and international development financiers with an evidence-based roadmap.

### Core Diagnostic Highlights

Nationwide, `{{ELEC_ACC_NAT}}%` of households have electricity access at Tier 1 or above (`{{ELEC_ACC_URB}}%` in urban areas vs. `{{ELEC_ACC_RUR}}%` in rural areas), while `{{ELEC_T0_NAT}}%` remain in Tier 0. The national grid serves `{{GRID_ACC_NAT}}%` of households (`{{GRID_ACC_URB}}%` urban vs. `{{GRID_ACC_RUR}}%` rural), and off-grid solar systems serve `{{SOLAR_ACC_NAT}}%` (`{{SOLAR_ACC_URB}}%` urban vs. `{{SOLAR_ACC_RUR}}%` rural). Crucially, in electrified communities where the low-voltage distribution network is already physically present, `{{UNDER_GRID_UNCONNECTED_NAT}}%` of households remain unconnected. Raising the connection rate in those communities from the current `{{GRID_UPTAKE_NAT}}%` to 60% would add about `{{DENS_GAIN_60}}` percentage points to national grid access (Table 2.6).

Household connection demand is highly responsive to financing terms. Upfront willingness to pay for a grid connection stands at only `{{WTP_GRID_UPFRONT_NAT}}%`, but surges to `{{WTP_GRID_12M_NAT}}%` when offered a 12-month installment plan and reaches `{{WTP_GRID_WAIVED_NAT}}%` under fee waivers. Among the households declining connection even when connection fees are waived (`{{WTP_GRID_NEVER_NAT}}%`), `{{REFUSE_WIRING_COST_NAT}}%` identify the upfront capital cost of internal household wiring as the primary barrier.

In clean cooking, `{{STOVE_3STONE_N}}%` of households cook mainly on open (three-stone) fires and `{{STOVE_TRAD_N}}%` on traditional stoves; together `{{THREESTONE_NAT}}%` rely on these non-improved options. Modern clean cooking services (MECS Tiers 4–5, comprising LPG and electricity) reach `{{CLEAN_STOVE_NAT}}%` of households (`{{CLEAN_STOVE_URB}}%` urban vs. `{{CLEAN_STOVE_RUR}}%` rural), and electric cooking is used by `{{STOVE_ELEC_N}}%`; shares this small rest on few households and should be read with caution.

Fuel gathering places a time burden on women. While adult women average `{{WOMEN_FUEL_TIME}}` minutes per calendar day collecting firewood (compared to `{{MEN_FUEL_TIME}}` minutes for men), equivalent to `{{WOMEN_FUEL_WORKDAYS}}` eight-hour working days per woman per year. Access to credit from any source is `{{CREDIT_ACCESS_FHH}}%` for female-headed households and `{{CREDIT_ACCESS_MHH}}%` for male-headed households; from formal financial institutions it is `{{CREDIT_FORMAL_FHH}}%` and `{{CREDIT_FORMAL_MHH}}%`.

---

### Strategic Policy Recommendations

To achieve the SDG 7 access targets and maximize socioeconomic returns, national policy and development financing should focus on six core priorities. First, power utilities must prioritize distribution network quality and voltage surge protection to eliminate appliance damage (`{{PCT_VOLTAGE_DAMAGE}}%` of grid consumers) and address evening supply shortfalls (`{{PCT_EVE_SHORTAGE}}%`), which is also an indispensable technical prerequisite for future electric cooking adoption. Second, last-mile grid densification in electrified communities offers a large unconnected pool (see Section 2.5); programs should scale on-bill connection installment facilities spread over 12 to 24 months alongside standardized pre-wired 'ready boards' to overcome internal house wiring barriers. Third, for remote populations beyond network reach, off-grid strategies must transition from basic solar lanterns toward quality-certified multi-light Solar Home Systems and climate-resilient mini-grids, supported by PAYGo and RBF financing.

Fourth, utility regulatory frameworks must sustain progressive volumetric lifeline tariffs and flexible digital prepaid metering to prevent post-connection payment distress. Fifth, clean cooking strategy requires a dual-track transition: accelerating the commercial distribution of Improved Cookstoves (ICS) in biomass-dependent rural areas, expanding urban LPG cylinder retail networks, and conducting targeted e-cooking pilots in high-reliability grid zones, accompanied by public education on the health hazards of stove stacking. Finally, gender equity should be mainstreamed by investing in clean cooking to reduce the fuel-gathering time that falls mostly on women, and by targeting recommendations at gaps the data shows.

---

## CHAPTER 1: MEASURING ENERGY ACCESS IN {{COUNTRY_NAME}}

### 1.1 Country Context and Energy Sector Architecture

Modern energy services underpin macroeconomic resilience, agricultural productivity, educational outcomes, public healthcare delivery, and gender equality. In {{COUNTRY_NAME}}, expanding access to reliable and affordable power has been placed at the center of the national development agenda. However, power sector expansion takes place within a challenging physical and macroeconomic environment characterized by geographic dispersal, capital investment deficits, transmission bottlenecks, and currency volatility.

{{COUNTRY_CONTEXT}}


The governance of {{COUNTRY_NAME}}'s energy sector involves distinct institutional mandates across policy formulation, technical regulation, generation, transmission, and retail distribution. Sector policy is directed by the national Ministry responsible for energy, which establishes electrification roadmaps, renewable energy master plans, and national targets aligned with the United Nations Sustainable Development Goals. Technical and economic regulation is executed by the national energy regulatory authority, which oversees license issuance, tariff methodology determination, grid code enforcement, and service quality benchmarks.

Bulk power generation and high-voltage transmission are typically anchored by the national power utility. The generation asset base reflects the country's natural resource endowments, combining domestic hydropower resources, thermal heavy fuel oil or diesel plants, grid-connected solar photovoltaic installations, and cross-border regional power pool interconnectors. Retail distribution is managed either through centralized utility regional directorates, municipal electricity distributors, or public-private concessionaires operating licensed distribution service areas. In rural and peri-urban areas beyond the immediate reach of the transmission grid, dedicated rural electrification agencies coordinate decentralized mini-grids and off-grid solar initiatives.

Expanding energy access requires addressing the financial equilibrium of the power sector. Retail electricity tariffs must balance cost-reflectivity for utility financial viability against affordability for vulnerable and low-income consumer segments. Lifeline tariff blocks are commonly deployed to protect low-consumption residential consumers, while commercial and industrial tariffs provide cross-subsidies. High technical and commercial line losses, illegal connections, unmetered consumption, and bill collection challenges often constrain distribution utilities from financing last-mile service drops. Consequently, comprehensive diagnostic surveys such as the Multi-Tier Framework are vital to illuminate household demand elasticities, payment modalities, and service bottlenecks.

---

### 1.2 The Multi-Tier Framework (MTF) Global Methodology

The **Multi-Tier Framework (MTF)**, developed by ESMAP and the World Bank, conceptualizes energy access not as a binary condition (connected versus unconnected), but as a multi-dimensional continuum of service ranging from **Tier 0 (no access or sub-basic service)** to **Tier 5 (continuous, high-capacity, reliable, and safe modern energy)**.

#### The Seven Attributes of Electricity Access
Under MTF methodology, household electricity access is evaluated across **seven technical attributes**. A household's aggregate electricity tier is determined by applying the **Minimum-Attribute Rule**, which establishes that the overall tier is equal to the lowest tier attained across any of the seven individual dimensions:

$$\text{Aggregate Electricity Tier} = \min\Big(\text{Capacity}, \text{Availability}, \text{Reliability}, \text{Quality}, \text{Affordability}, \text{Formality}, \text{Safety}\Big)$$

1. **Capacity:** Evaluates the power output (in watts) of the household's electricity supply or the operational load of appliances that can be used simultaneously. Capacity thresholds range from Tier 0 (<3W) and Tier 1 (3–49W, task lighting and phone charging) up to Tier 4 (800–1,999W, heavy thermal appliances) and Tier 5 ($\ge$ 2,000W, air conditioning and electric cooking).
2. **Availability:** Measures the continuous duration of electricity supply delivered over a 24-hour cycle, with explicit evaluation of availability during the four peak evening hours (18:00 to 22:00) when lighting, domestic activities, and appliance usage are highest. Tier 1 requires at least 4 hours per day (including 1 evening hour), while Tier 5 mandates at least 23 hours per day (including all 4 evening hours).
3. **Reliability:** Evaluates the frequency and predictability of unscheduled power disruptions experienced by grid-connected households. Tiers 4 and 5 impose strict caps on weekly interruptions, requiring no more than 14 outages per week for Tier 4 and no more than 3 outages per week for Tier 5.
4. **Quality:** Assesses whether voltage fluctuations, frequency swings, and power surges occur with sufficient severity to damage consumer electronic appliances. Tiers 4 and 5 require the complete absence of voltage-induced appliance damage.
5. **Affordability:** Determines whether a basic standard electricity consumption package (defined as 365 kWh per year, or 1 kWh per day / 30.4 kWh per month) can be purchased without exceeding 5% of total household consumption expenditure.
6. **Formality:** Assesses the contractual and legal status of the connection, distinguishing between formal connections with registered utility meters (postpaid or prepaid) and informal, shared, or unregulated third-party hookups.
7. **Health and Safety:** Verifies the physical safety of household electrical installations, requiring the absence of electrical shocks, serious burn injuries, or electrical fire incidents during the preceding 12 months.

---

### Box 1: Minimum Requirements by Tier of Electricity Access

* **Tier 0 (No Access / Sub-Tier 1):** Electricity is unavailable or available for less than 4 hours per day (or less than 1 hour during evening peak hours), or system capacity is <3W. Households rely on candles, disposable dry-cell batteries, kerosene lamps, and open flames for lighting.
* **Tier 1 (Task Lighting & Phone Charging):** Peak capacity $\ge$ 3W; supply available $\ge$ 4 hours per day, including $\ge$ 1 hour during evening peak hours. Capable of powering task lighting and mobile phone charging (e.g., solar lanterns, basic solar lighting kits).
* **Tier 2 (General Lighting, Television, & Fan):** Peak capacity $\ge$ 50W; supply available $\ge$ 4 hours per day, including $\ge$ 2 hours during evening peak hours. Capable of operating multiple light points, television, and an electric fan (e.g., multi-light Solar Home Systems, entry-level mini-grids).
* **Tier 3 (Medium Load & Refrigeration):** Peak capacity $\ge$ 200W; supply available $\ge$ 8 hours per day, including $\ge$ 3 hours during evening peak hours. Enables domestic refrigeration, food processing, water pumping, and light productive applications. Standard 365 kWh annual consumption must meet the 5% affordability test.
* **Tier 4 (High Load & Productive Use):** Peak capacity $\ge$ 800W; supply available $\ge$ 16 hours per day, including all 4 evening peak hours. Capable of powering heavy thermal appliances (washing machines, electric irons, microwaves) with low weekly outage frequencies ($\le$ 14 disruptions/week), formal utility billing, and no appliance-damaging voltage swings.
* **Tier 5 (Continuous Full Modern Access):** Peak capacity $\ge$ 2,000W; supply available $\ge$ 23 hours per day, including all 4 evening peak hours. Capable of powering continuous commercial-grade loads, central air conditioning, space heating, and electric cooking with high reliability ($\le$ 3 disruptions/week), formal metering, and verified installation safety.

---

### Box 2: Typology of Off-Grid Solar Devices

Off-grid solar devices are classified by capacity, service level, and appliance load:
* **Solar Lanterns (SL):** Small portable single-light point devices (<3W to 10W) comprising an integrated photovoltaic panel, rechargeable lithium or nickel battery, and an LED lamp. Many units incorporate a 5V USB output for mobile phone charging. While delivering essential lighting that displaces kerosene and candles, solar lanterns provide service strictly within Tier 0 or Tier 1.
* **Solar Lighting Systems (SLS):** Packaged multi-point DC systems (10W to 49W) with a separate rooftop solar module, central battery control unit, and wiring for 2 to 4 fixed LED room bulbs, mobile charging, and occasionally a small radio. SLS units provide standardized Tier 1 service across the entire dwelling.
* **Solar Home Systems (SHS):** Component-based or plug-and-play DC systems ranging from 50W to several hundred watts. SHS installations incorporate high-capacity lithium ferro-phosphate (LiFePO4) or deep-cycle lead-acid battery banks capable of powering high-efficiency DC televisions, DC fans, and multiple interior light points (Tier 2). Larger SHS units equipped with AC inverters (300W–1,000W+) can support Tier 3 services, including DC refrigeration, agricultural water pumping, and small enterprise productive machinery.

---

### Box 3: Typology of Cookstoves in {{COUNTRY_NAME}}

<!-- AUTO-GENERATED: The following table is populated from cookstove_calibration.csv at report generation time.
     COORDINATOR ACTION REQUIRED: Confirm stove typology and ISO emission tier assignments with a cookstove expert
     before running the pipeline. Edit cookstove_calibration.csv in the Tools/ directory. -->

{{COOKSTOVE_TYPOLOGY_TABLE}}

---

### 1.3 Survey Implementation, Sample Design, and Weighting

{{SAMPLING_SUMMARY}}

---

## CHAPTER 2: ACCESS TO ELECTRICITY DIAGNOSTIC

### 2.1 Household Electrification by Technology and Locality

In {{COUNTRY_NAME}}, national grid infrastructure reaches `{{GRID_ACC_NAT}}%` of households nationwide (`{{GRID_ACC_URB}}%` in urban areas vs. `{{GRID_ACC_RUR}}%` in rural areas), while decentralized off-grid solar solutions (comprising Solar Home Systems and solar lighting kits) serve `{{SOLAR_ACC_NAT}}%` of households (`{{SOLAR_ACC_URB}}%` in urban areas vs. `{{SOLAR_ACC_RUR}}%` in rural communities). Isolated mini-grids and standalone fossil-fuel generators provide localized supply to the remaining electrified households.

Under the multi-dimensional Multi-Tier Framework (MTF) diagnostic, `{{ELEC_ACC_NAT}}%` of households achieve electricity access at Tier 1 or above (`{{ELEC_ACC_URB}}%` in urban centers vs. `{{ELEC_ACC_RUR}}%` in rural areas), leaving `{{ELEC_T0_NAT}}%` in Tier 0 (complete absence of modern electrical service). High-tier electricity access (Tier 4 or Tier 5)—capable of sustaining productive appliance loads and continuous commercial activity—is attained by `{{ELEC_T45_NAT}}%` of households nationally, reflecting a pronounced spatial divide between urban (`{{ELEC_T45_URB}}%`) and rural (`{{ELEC_T45_RUR}}%`) populations.

Figure 1 illustrates the distribution of households across Multi-Tier Framework electricity access tiers (Tier 0 to Tier 5) for national, urban, and rural populations.

![Figure 1: Multi-Tier Framework Electricity Access Tier Distribution Across National, Urban, and Rural Populations]({{CHART_ELEC_TIERS}})
*Figure 1: Distribution of households across Multi-Tier Framework electricity access tiers (Tier 0 to Tier 5) nationwide, in urban areas, and in rural areas.*

The national electrification profile reflects a diverse multi-source technological landscape. Under international monitoring guidelines established for SDG 7.1.1 and the Multi-Tier Framework, formal electricity access is defined across six qualifying modern technologies:
1. National central grid connections
2. Isolated mini-grids and micro-grids (solar, hydro, or hybrid diesel)
3. Standalone fossil-fuel generators (diesel or gasoline)
4. Solar Home Systems (SHS) and Solar Lighting Systems (SLS)
5. Rechargeable battery systems charged at external commercial charging stations
6. Standalone solar lanterns with task lighting and phone charging capabilities

Figure 2 delineates the primary electricity technology source mix across qualifying modern sources, explicitly contrasting modern solutions against excluded disposable battery devices.*

![Figure 2: Household Electricity Source Mix and Exclusion of Dry-Cell Torches Under SDG 7.1.1]({{CHART_SOURCE_MIX}})
*Figure 2: Electrification source breakdown across the six qualifying modern technologies and the exclusion of dry-cell battery lighting.*

*\*Note: Under international SDG 7.1.1 monitoring standards, disposable dry-cell battery torches, handheld flashlights, and single-use batteries are strictly excluded from electricity access metrics because they provide basic task illumination without appliance-powering capacity, carry high recurrent unit costs, and lack the attributes of modern electrical service.*

Among households utilizing decentralized off-grid solar energy, service capability varies substantially across device categories: (1) standalone solar lanterns, (2) multi-light Solar Lighting Systems (SLS), and (3) larger Solar Home Systems (SHS) equipped for domestic appliances. Figure 2B details the off-grid solar device typology across national, urban, and rural solar adopters.

![Figure 2B: Off-Grid Solar Device Typology Across National, Urban, and Rural Populations]({{CHART_SOLAR_TYPOLOGY}})
*Figure 2B: Distribution of primary off-grid solar devices (Solar Lanterns vs. Solar Lighting Systems vs. Solar Home Systems) among solar-adopter households.*

Table 2.1 presents the detailed distribution of households across electricity access tiers alongside typical appliance capabilities.

---

### Table 2.1: Electricity Tier Distribution Across National, Urban, and Rural Populations

| Electricity Access Tier | Nationwide (%) | Urban (%) | Rural (%) | Typical Appliance Service & Capabilities |
| :--- | :---: | :---: | :---: | :--- |
| **Tier 0** (No Access / Sub-Tier 1) | `{{ELEC_T0_N}}` | `{{ELEC_T0_U}}` | `{{ELEC_T0_R}}` | Dry-cell batteries, candles, flashlights, paraffin |
| **Tier 1** (Task Lighting & Phone Charging) | `{{ELEC_T1_N}}` | `{{ELEC_T1_U}}` | `{{ELEC_T1_R}}` | Basic Solar Lighting Systems (SLS, 3-49W, >=4h) |
| **Tier 2** (General Lighting, TV, Fan) | `{{ELEC_T2_N}}` | `{{ELEC_T2_U}}` | `{{ELEC_T2_R}}` | Multi-light SHS (50-199W, >=4h) |
| **Tier 3** (Medium Load & Refrigeration) | `{{ELEC_T3_N}}` | `{{ELEC_T3_U}}` | `{{ELEC_T3_R}}` | Refrigerator, freezer, water pump, grid (>=8h) |
| **Tier 4** (High Load & Productive Use) | `{{ELEC_T4_N}}` | `{{ELEC_T4_U}}` | `{{ELEC_T4_R}}` | Washing machine, electric iron, grid (>=16h) |
| **Tier 5** (Continuous Full Access) | `{{ELEC_T5_N}}` | `{{ELEC_T5_U}}` | `{{ELEC_T5_R}}` | Air conditioning, electric cooking, grid (>=23h) |
| **Tier 1+** | `{{ELEC_ACC_NAT}}` | `{{ELEC_ACC_URB}}` | `{{ELEC_ACC_RUR}}` | Universal electrification monitoring threshold |

---

### 2.2 Socioeconomic Equity and the Consumption Quintile Gradient

Electricity access in {{COUNTRY_NAME}} is strongly correlated with household consumption expenditure. Across expenditure quintiles, electrification rates expand steadily from `{{Q1_ELEC_ACC}}%` in the poorest quintile (Q1) to `{{Q2_ELEC_ACC}}%` in Q2, `{{Q3_ELEC_ACC}}%` in Q3, `{{Q4_ELEC_ACC}}%` in Q4, and `{{Q5_ELEC_ACC}}%` in the richest quintile (Q5). In the lowest quintile, the vast majority of households remain unserved, as high initial grid connection fees and internal house wiring costs present an insurmountable barrier to adoption. Conversely, in the richest quintile, higher disposable income and concentration in formal urban settlements enable extensive grid uptake.

This unequal access across income groups creates an **energy poverty penalty**. Low-income households residing in unserved settlements frequently spend a larger fraction of their monthly budget purchasing inferior lighting substitutes (such as candles, kerosene, and disposable dry-cell batteries) per unit of effective lumen-hour than grid-connected households spend on metered utility electricity. Expanding access to affordable off-grid solar kits and subsidized grid connections relieves this cash drain, freeing resources for nutrition, education, and healthcare.

##### Table 2.2: Energy Poverty Penalty — Monthly Coping Mechanism Lighting Expenditures Across Quintiles & Access Status

| Household Segment / Expenditure Quintile | Monthly Coping Fuel Spending (`{{CURRENCY_CODE}}`) | Share of Monthly Household Budget (%) |
| :--- | :---: | :---: |
| **Lowest Quintile (Q1) — Unelectrified** | `{{COPING_SPEND_Q1_UNEL}}` | `{{COPING_PCT_Q1_UNEL}}%` |
| **Lowest Quintile (Q1) — Grid Connected** | `{{COPING_SPEND_Q1_CONN}}` | `{{COPING_PCT_Q1_CONN}}%` |
| **Middle Quintile (Q3) — Unelectrified** | `{{COPING_SPEND_Q3_UNEL}}` | `{{COPING_PCT_Q3_UNEL}}%` |
| **Middle Quintile (Q3) — Grid Connected** | `{{COPING_SPEND_Q3_CONN}}` | `{{COPING_PCT_Q3_CONN}}%` |
| **Highest Quintile (Q5) — Unelectrified** | `{{COPING_SPEND_Q5_UNEL}}` | `{{COPING_PCT_Q5_UNEL}}%` |
| **Highest Quintile (Q5) — Grid Connected** | `{{COPING_SPEND_Q5_CONN}}` | `{{COPING_PCT_Q5_CONN}}%` |
| **National Average (All Unelectrified)** | `{{COPING_SPEND_NAT_UNEL}}` | `{{COPING_PCT_NAT_UNEL}}%` |
| **National Average (All Grid Connected)** | `{{COPING_SPEND_NAT_CONN}}` | `{{COPING_PCT_NAT_CONN}}%` |

*Note: Table 2.2 empirically illustrates the energy poverty penalty. Coping expenditures capture monthly purchases of non-electric lighting and power substitutes (dry-cell batteries, candles, kerosene, and fee-based mobile phone charging) expressed as a percentage of total household consumption expenditure.*

As documented in Table 2.2, unelectrified households in the lowest expenditure quintile spend `{{COPING_PCT_Q1_UNEL}}%` of their total monthly budget solely on coping lighting mechanisms. By contrast, grid-connected households in the same quintile spend just `{{COPING_PCT_Q1_CONN}}%` of their budget on electricity, illustrating that lack of electricity access forces the poor to pay an exorbitant premium for basic task lighting.

Figure 3 displays the progression of electricity and modern energy cooking access rates across consumption expenditure quintiles (Q1 to Q5).

![Figure 3: Household Electricity and Modern Energy Cooking Access Across National Consumption Expenditure Quintiles (Q1 to Q5)]({{CHART_QUINTILE_CURVE}})
*Figure 3: Progression of electricity and modern energy cooking access rates across consumption expenditure quintiles (Q1 to Q5).*

---

### 2.3 Evaluation of Electricity Access by Attribute

In the Multi-Tier Framework, access to electricity is measured by assessing service quality across seven multi-dimensional attributes. Each attribute is categorized from Tier 0 to Tier 5, with the aggregate tier determined by the lowest tier attained among the attributes.

#### 1. Capacity (Power Output and Appliance Operation)
The Capacity attribute evaluates whether the electricity supply provides sufficient power to operate appliances desired by households. Appliance ownership, which determines the capacity tier a household can use, varies widely:
* **Very Low-Load Appliances (Tier 1):** `{{IS_VERYLOW_NAT}}%` of households nationwide (`{{IS_VERYLOW_URB}}%` urban vs. `{{IS_VERYLOW_RUR}}%` rural) own Tier 1 appliances, such as mobile phone chargers (`{{HAS_CHARGER_NAT}}%`), radios (`{{HAS_RADIO_NAT}}%`), and electric lighting points (`{{HAS_LIGHTS_NAT}}%`, comprising incandescent, fluorescent tube, CFL, or LED light bulbs).
* **Low-Load Appliances (Tier 2):** `{{IS_LOW_NAT}}%` own Tier 2 appliances, dominated by flat-screen color televisions (`{{HAS_TV_NAT}}%`) and electric fans (`{{HAS_FAN_NAT}}%`).
* **Medium-Load Appliances (Tier 3):** `{{IS_MED_NAT}}%` own Tier 3 appliances, led by domestic refrigerators and freezers (`{{HAS_FRIDGE_NAT}}%`).
* **High & Very High-Load Appliances (Tiers 4–5):** `{{IS_HIGH_NAT}}%` own Tier 4 appliances (electric irons: `{{HAS_IRON_NAT}}%`; microwaves: `{{HAS_MICRO_NAT}}%`), while Tier 5 thermal appliances (air conditioners: `{{HAS_AC_NAT}}%`; water heaters: `{{HAS_GEYSER_NAT}}%`) are owned by only `{{IS_VERYHIGH_NAT}}%` nationwide (`{{IS_VERYHIGH_URB}}%` urban vs. `{{IS_VERYHIGH_RUR}}%` rural).

Overall lighting point ownership stands at `{{HAS_ELECTRIC_LIGHTS_NAT}}%` for electric bulbs, expanding to `{{HAS_ANY_LIGHTS_NAT}}%` when standalone solar lighting is included.

#### 2. Availability (Daily Duration and Evening Supply)
The Availability attribute captures electricity availability during the whole 24-hour day and specifically during the 4 peak evening hours (18:00 to 22:00) when household electricity demand is highest. `{{PCT_EVE_SHORTAGE}}%` of grid-connected households experience less than 4 hours of supply during the peak evening hours.

#### 3. Reliability (Unscheduled Power Outages)
Under MTF methodology, reliability evaluates the frequency of unscheduled power disruptions. Analysis of weekly outage intervals reveals that `{{OUTAGES_LT3_WK}}%` of grid-connected households experience fewer than 3 interruptions per week, fully satisfying the Tier 5 reliability benchmark ($\le$ 3 disruptions/week). An additional `{{OUTAGES_3TO14_WK}}%` experience 3 to 14 interruptions per week (Tier 4 standard), while `{{OUTAGES_GT14_WK}}%` experience more than 14 outages per week (average weekly disruptions: `{{AVG_OUTAGES_PER_WEEK}}`). Table 2.2b shows which attribute actually limits each connected household's tier.

#### 4. Quality (Voltage Stability and Appliance Damage)
The Quality attribute evaluates whether voltage fluctuations or surges occur with sufficient severity to damage electrical appliances. In general, household electronics and motor-driven appliances require stable voltage to operate safely. `{{PCT_VOLTAGE_DAMAGE}}%` of grid-connected households report that voltage fluctuations and power surges have caused permanent damage to their appliances (such as televisions, refrigerators, and sound systems).

#### 5. Affordability (Cost of Basic Electricity Consumption)
The Affordability attribute evaluates whether a standard electricity consumption package (defined under MTF guidelines as 365 kWh per year, or 30.4 kWh per month / 1 kWh per day) can be purchased without exceeding 5% of total household consumption expenditure. Nationwide, `{{PCT_AFFORDABLE_NAT}}%` of households satisfy the 5% affordability threshold (`{{PCT_AFFORDABLE_URB}}%` in urban areas and `{{PCT_AFFORDABLE_RUR}}%` in rural areas). The test uses a tariff of `{{TARIFF_PER_KWH}}` for the standard package (utility: {{TARIFF_UTILITY}}, effective {{TARIFF_EFFECTIVE}}). Source: {{TARIFF_SOURCE}} The result depends on this assumption: with the tariff 20% lower the share rises to `{{AFFORD_M20}}%`, and with it 20% higher the share falls to `{{AFFORD_P20}}%`. Section 2.4 reports actual spending by connected households.

#### 6. Formality and Legality
The Formality attribute assesses the legal and contractual status of the electricity connection. For `{{BINDING_LEGALITY_PCT}}%` of grid-connected households, legality is the attribute that sets (or ties for) the lowest tier.

#### 7. Health and Safety
The Health and Safety attribute assesses whether households have experienced serious electrical accidents, electrocutions, or fire incidents resulting from the connection during the past 12 months. For `{{BINDING_HEALTH_SAFETY_PCT}}%` of grid-connected households, health and safety is the attribute that sets (or ties for) the lowest tier.

#### Which Attribute Limits the Tier of Grid-Connected Households

For each grid-connected household (n = {{BINDING_N}}), the aggregate tier equals its lowest attribute tier. Table 2.2b shows the share of these households for which each attribute equals that lowest tier. A household can tie on more than one attribute, so shares add to more than 100%. The attribute with the largest share, `{{BINDING_TOP1}}` (`{{BINDING_TOP1_PCT}}%`), followed by `{{BINDING_TOP2}}` (`{{BINDING_TOP2_PCT}}%`), is where improvement would most often raise the household's tier.

##### Table 2.2b: Share of Grid-Connected Households by Limiting Attribute

| Attribute | Share of households where attribute equals the lowest tier (95% CI) |
| :--- | :---: |
{{TBL_BINDING_ROWS}}

---

### 2.4 Household Grid Electricity Expenditure and Appliance Ownership

This section describes spending and appliance ownership among grid-connected households (households with a grid connection and positive reported electricity spending: n = {{GRID_EXP_N}} for expenditure; all grid-connected households: n = {{APPLIANCE_N}} for appliances). All estimates are survey-weighted; confidence intervals account for the clustered, stratified design. Cells marked † have fewer than 30 observations and should be read as indicative only.

#### Monthly Grid Electricity Expenditure

Monthly grid electricity spending is derived from the recorded annual electricity expenditure divided by twelve. Among grid-connected households the mean is `{{GRID_MONTHLY_SPEND_MEAN}}` {{CURRENCY_CODE}} per month and the median is `{{GRID_MONTHLY_SPEND_MEDIAN}}` {{CURRENCY_CODE}} (about US$`{{GRID_MONTHLY_SPEND_MEDIAN_USD}}`). Households in the poorest expenditure quintile report a median of `{{GRID_EXP_Q1_MEDIAN}}` {{CURRENCY_CODE}}, compared with `{{GRID_EXP_Q5_MEDIAN}}` {{CURRENCY_CODE}} in the richest quintile. The mean is sensitive to a small number of very high reported values; the median is therefore the preferred summary.

##### Table 2.3: Monthly Grid Electricity Expenditure by Household Expenditure Quintile

| Expenditure quintile | n | Mean, {{CURRENCY_CODE}}/month (95% CI) | Median, {{CURRENCY_CODE}}/month | Median, US$/month |
| :--- | :---: | :---: | :---: | :---: |
{{TBL_GRID_EXP_ROWS}}

*Source: MTF household survey; survey-weighted. Quintile 1 is the poorest 20% by household expenditure.*

#### Appliance Ownership Among Grid-Connected Households

Table 2.4 reports ownership by expenditure quintile. The last two columns give the average change in ownership per quintile step (percentage points) and the p-value of a design-based trend test (weighted regression with PSU-clustered variance). Ownership rises significantly with expenditure for: {{APPLIANCE_SIG_LIST}}. No significant trend was found for: {{APPLIANCE_NONSIG_LIST}}.

##### Table 2.4: Appliance Ownership Among Grid-Connected Households by Expenditure Quintile (%)

| Appliance | Q1 | Q2 | Q3 | Q4 | Q5 | All | Change per quintile (pp) | Trend p-value |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
{{TBL_APPLIANCE_ROWS}}

#### Correlates of Electricity Expenditure

Table 2.5 shows a weighted least squares regression of the log of monthly grid electricity spending (n = {{REG_N}}) on expenditure quintile, household size, and ownership of selected appliances, with PSU-clustered standard errors. The coefficients are associations, not causal effects; "% effect" is the implied percentage difference in monthly spending, 100 x (exp(coefficient) - 1).

##### Table 2.5: Weighted Regression of Log Monthly Grid Electricity Spending

| Term | Coefficient | Std. error | % effect | p-value |
| :--- | :---: | :---: | :---: | :---: |
{{TBL_REG_ROWS}}

### 2.5 Improving access to electricity

#### The "Under-the-Grid" Densification Paradox
In {{COUNTRY_NAME}}, `{{UNDER_THE_GRID_NAT}}%` of households reside in electrified Enumeration Areas (EAs)—meaning low-voltage distribution transformers and lines already pass directly through their communities. However, only `{{GRID_UPTAKE_NAT}}%` of households living in these electrified EAs are connected to the grid (`{{GRID_UPTAKE_URB}}%` in urban areas and `{{GRID_UPTAKE_RUR}}%` in rural areas), leaving an unconnected deficit of `{{UNDER_GRID_UNCONNECTED_NAT}}%`.

Connecting an under-the-grid household requires only a service drop wire, an electric meter, and internal household wiring, bypassing the substantial capital expenditure required for high-voltage transmission lines, substations, and medium-voltage feeder extensions. Because `{{DENS_SHARE_ELECTRIFIED_EA}}%` of households live in electrified EAs and `{{DENS_UPTAKE_BASE}}%` of them are connected, raising the connection rate in those EAs to 60% would add about `{{DENS_GAIN_60}}` percentage points to national grid access (share of households in electrified EAs x increase in the connection rate). Table 2.6 shows the effect of alternative connection targets.

##### Table 2.6: Effect of Raising the Connection Rate in Electrified EAs on National Grid Access

| Connection rate reached in electrified EAs | Added national grid access (percentage points) |
| :--- | :---: |
{{TBL_SCENARIO_ROWS}}

Figure 4 visualizes the national densification funnel: progressing from total households to residence in electrified EAs, connected households, and the unconnected deficit.

![Figure 4: The Under-the-Grid Uptake Funnel and National Densification Deficit]({{CHART_UNDER_GRID}})
*Figure 4: National densification funnel: Total households → Households in Electrified EAs → Connected Households vs Unconnected Deficit.*

#### Stated Barriers to Gaining Connection
Unconnected households report that upfront connection costs and physical distance to distribution infrastructure represent the predominant obstacles to electrification. Figure 5 presents the primary stated barriers to gaining an electricity connection across national, urban, and rural populations.

![Figure 5: Primary Stated Barriers to Gaining Grid Connection]({{CHART_GRID_BARRIERS}})
*Figure 5: Primary stated obstacles to gaining a grid connection across national, urban, and rural unconnected households.*

Nationally, `{{BARRIER_COST_NAT}}%` of unconnected households (`{{BARRIER_COST_URB}}%` in urban areas vs. `{{BARRIER_COST_RUR}}%` in rural areas) identify the upfront connection fee as their primary obstacle, while `{{BARRIER_DIST_NAT}}%` (`{{BARRIER_DIST_URB}}%` urban vs. `{{BARRIER_DIST_RUR}}%` rural) report that physical distance from existing network lines is prohibitive. Because connection charges typically scale with the distance and infrastructure extensions required to hook up a dwelling, these two factors represent interrelated manifestations of the high initial capital hurdle. In contrast, high monthly electricity tariffs are cited by `{{BARRIER_TARIFF_NAT}}%` of unconnected households, indicating that recurrent payment affordability—while secondary to the upfront connection hurdle—remains an active concern. Even after overcoming upfront connection barriers, households face ongoing monthly electricity expenditures averaging `{{GRID_MONTHLY_SPEND_NAT}}` `{{CURRENCY_CODE}}` nationwide (`{{GRID_MONTHLY_SPEND_URB}}` `{{CURRENCY_CODE}}` in urban areas vs. `{{GRID_MONTHLY_SPEND_RUR}}` `{{CURRENCY_CODE}}` in rural areas; median ~8,000 `{{CURRENCY_CODE}}`). Beyond financial costs, institutional and tenure constraints also impede access: `{{BARRIER_LANDLORD_NAT}}%` of unconnected urban households report that landlords refuse to finance or authorize connection installations, while bureaucratic delays (`{{BARRIER_ADMIN_NAT}}%`) and service unreliability (`{{BARRIER_UNREL_NAT}}%`) affect remaining households.

#### Willingness to Pay Dynamics and Financing Elasticity
Understanding household connection demand requires examining how stated adoption responds to price reductions and financing terms. In liquidity-constrained settings, acute credit constraints prevent households from paying lump-sum connection charges, creating a substantial gap between upfront demand and financed demand.

The MTF contingent valuation bidding experiment in {{COUNTRY_NAME}} rigorously reflects these dynamics:
* **Upfront Payment:** Only `{{WTP_GRID_UPFRONT_NAT}}%` of unconnected households can pay the connection fee upfront in cash (`{{WTP_GRID_UPFRONT_URB}}%` in urban areas and `{{WTP_GRID_UPFRONT_RUR}}%` in rural areas).
* **Installment Financing Expansion:** Stated willingness expands to `{{WTP_GRID_3M_NAT}}%` over 3 months, `{{WTP_GRID_6M_NAT}}%` over 6 months, and surges to `{{WTP_GRID_12M_NAT}}%` under a **12-month installment plan**.
* **Fee Waivers and Internal Wiring Barriers:** When the connection fee is completely waived, `{{WTP_GRID_WAIVED_NAT}}%` indicate willingness to connect. Among households declining connection even under fee waivers (`{{WTP_GRID_NON_CONNECT}}%`), `{{REFUSE_WIRING_COST_NAT}}%` cite internal household wiring costs as the primary reason.

Figure 6 plots the comparative cumulative willingness-to-pay demand curves for national grid connection across installment financing terms and capital fee subsidy tiers.

![Figure 6: Willingness to Pay Cumulative Demand Curves for National Grid Connection]({{CHART_WTP_GRID}})
*Figure 6: Comparative cumulative willingness-to-pay demand curves for grid connection across payment modalities and installment financing horizons.*

#### Off-Grid Solar Market Dynamics
For households residing in remote settlements located beyond the physical reach of the national distribution network, decentralized off-grid solar solutions represent the primary electrification pathway. Empirical device ownership reveals a diverse off-grid market: single solar lanterns are the primary device for `{{SOLAR_PRIMARY_LANTERN_NAT}}%` of solar-using households, multi-light Solar Lighting Systems (SLS) for `{{SOLAR_PRIMARY_SLS_NAT}}%` (`{{SOLAR_PRIMARY_SLS_RUR}}%` in rural areas), and larger Solar Home Systems (SHS) for `{{SOLAR_PRIMARY_SHS_NAT}}%`.

Figure 7 shows cumulative willingness-to-pay demand curves for off-grid solar devices at the upfront and installment terms and price benchmarks tested in the survey. Even under the longest financing term tested (24 months), approximately `{{WTP_SOLAR_NEVER_NAT}}%` of households decline the offer; among households declining, `{{REFUSE_SOLAR_COST_NAT}}%` cite equipment purchase costs and inability to meet monthly installment commitments as the decisive obstacle, while others report having sufficient alternative energy solutions.

![Figure 7: Willingness to Pay Cumulative Demand Curves for Off-Grid Solar Devices]({{CHART_WTP_SOLAR}})
*Figure 7: Comparative cumulative willingness-to-pay demand curves for off-grid solar kits across upfront price subsidies and installment financing terms.*

During power interruptions, grid-connected households rely on substitute lighting coping mechanisms, primarily disposable dry-cell battery torches (`{{GRID_BACKUP_TORCH_NAT}}%`), while `{{GRID_BACKUP_NONE_NAT}}%` have no alternative backup source.

---

## CHAPTER 3: ACCESS TO MODERN ENERGY COOKING SERVICES (MECS)

### 3.1 Cooking Practices, Technologies, and Fuel Profile

Beyond the choice of stove and fuel technologies, different contextual factors contribute to the household cooking experience, including human behavior (who cooks, what is cooked, and how often), housing conditions (kitchen location, ventilation, and living space arrangement), and household economic constraints. In {{COUNTRY_NAME}}, cooking practices exert profound impacts on public health, forest degradation, greenhouse gas emissions, and intra-household female labor allocation.

Cooking energy in {{COUNTRY_NAME}} relies mainly on solid biomass stoves (open fires and traditional stoves; see the stove shares below). Clean cooking stoves (LPG and electric) are the main stove for `{{CLEAN_STOVE_NAT}}%` of households nationally (`{{CLEAN_STOVE_URB}}%` urban vs. `{{CLEAN_STOVE_RUR}}%` rural).

Nationwide, `{{STOVE_3STONE_N}}%` of households cook primarily over a **three-stone open fire** (`{{STOVE_3STONE_U}}%` in urban areas and `{{STOVE_3STONE_R}}%` in rural areas). Traditional metal and artisanal charcoal stoves serve `{{STOVE_TRAD_N}}%` of households nationally (`{{STOVE_TRAD_U}}%` urban vs. `{{STOVE_TRAD_R}}%` rural). **Improved Cookstoves (ICS)** represent only `{{STOVE_ICS_N}}%` nationwide (`{{STOVE_ICS_U}}%` in urban areas and `{{STOVE_ICS_R}}%` in rural areas). Modern clean fuel stoves (LPG and electric) are the main stove of `{{CLEAN_STOVE_NAT}}%` of households (`{{CLEAN_STOVE_URB}}%` urban vs. `{{CLEAN_STOVE_RUR}}%` rural), with electric cooking accounting for `{{STOVE_ELEC_N}}%` nationwide. Together, open fires and traditional stoves account for `{{THREESTONE_NAT}}%`. Shares for clean stoves rest on very few sampled households (see Section 3.3) and are indicative only.

Figure 8 illustrates the distribution of primary cookstove technologies and fuels across national, urban, and rural populations.

![Figure 8: Primary Cookstove Typology and Primary Fuel Distribution Across National, Urban, and Rural Populations]({{CHART_STOVE_FUELS}})
*Figure 8: Primary cookstove technologies (three-stone, traditional, ICS, clean) and primary fuels (wood, charcoal, LPG, electricity) across National, Urban, and Rural populations in {{COUNTRY_NAME}}.*

Table 3.1 details the distribution of primary cookstoves across localities alongside primary fuel types and ISO emission tiers.

---

### Table 3.1: Primary Cookstove Distribution Across National, Urban, and Rural Populations

Stove groups, fuels and ISO emission tiers come from the Cookstove_Typology sheet of the approved Calibration workbook. Shares are survey-weighted; "Households (n)" is the number of sampled households. Stoves not classified in the Calibration are shown in the "other / unclassified" row so that each column sums to 100%.

| Primary Cookstove Typology | Nationwide (%) | Urban (%) | Rural (%) | Households (n) | Primary Fuel | ISO Emission Tier |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: |
{{TBL_STOVE_ROWS}}

---

### 3.2 Evaluation of Cooking Access Using the Multi-Tier Framework

In the MTF assessment of access to clean cooking solutions, households are evaluated across six technical and contextual attributes: (i) exposure, (ii) efficiency, (iii) convenience, (iv) safety, (v) affordability, and (vi) fuel availability. The lowest tier score attained among the attributes determines a household's aggregate cooking tier:
* **Tiers 4 and 5 (Access to MECS):** Households reaching aggregate Tier 4 or 5 have access to Modern Energy Cooking Services (clean fuels including LPG, electricity, piped gas, and biogas).
* **Tiers 2 and 3 (Improved / In Transition):** Households reaching aggregate Tier 2 or 3 have improved cooking services, primarily through high-efficiency Improved Cookstoves (ICS).
* **Tiers 0 and 1 (No Access / High Exposure):** Households in aggregate Tier 0 or 1 have no access to clean cooking and remain exposed to severe indoor air pollution, burning raw biomass in unvented cooking environments.

Figure 9 displays the distribution of households across MECS cooking tiers nationwide, in urban areas, and in rural areas.

![Figure 9: Multi-Tier Framework Modern Energy Cooking Services (MECS) Tier Distribution]({{CHART_COOKING_TIERS}})
*Figure 9: Multi-Tier Framework Modern Energy Cooking Services (MECS) tier distribution across National, Urban, and Rural populations.*

As shown in Figure 9, most households (`{{COOK_T01_NAT}}%` nationwide; `{{COOK_T01_URB}}%` urban and `{{COOK_T01_RUR}}%` rural) remain in **Tier 0 or Tier 1 (No Access)**. Full modern energy cooking services (Tiers 4–5) reach only `{{CLEAN_STOVE_NAT}}%` of households nationwide (`{{CLEAN_STOVE_URB}}%` in urban areas and `{{CLEAN_STOVE_RUR}}%` in rural areas).

#### Cookstove Time-Use Analysis by Technology

Table 3.2 reports weekly cooking time among households that use each type of stove. Time per stove is the sum of reported minutes for boiling water and for morning, afternoon and evening cooking, multiplied by the number of days per week the stove is used; records with a missing-value code are excluded. Households with more than one stove of the same type are counted once, with their times summed. Cells marked † rest on fewer than 30 households or fewer than 5 enumeration areas and are indicative only.

##### Table 3.2: Weekly Cooking Time by Stove Type (households using the stove)

| Stove type | Households (n) | Mean hours per week (95% CI) | Mean minutes per day (weekly hours / 7) |
| :--- | :---: | :---: | :---: |
{{TBL_COOK_TIME_ROWS}}

---

### 3.3 Cookstove Stacking and Biomass Reliance

Cookstove stacking—the concurrent use of multiple cookstoves and fuels—reflects a household's strategy to meet diverse domestic cooking needs, accommodate large cooking vessels, and hedge against fuel price volatility or stock-outs.

Clean cooking stoves are the main stove for `{{CLEAN_OWNER_PCT}}%` of households (`{{CLEAN_OWNER_N}}` sampled households). Among these, `{{STACK_AMONG_OWNERS}}%` also use other stoves (n = {{STACK_AMONG_OWNERS_N}}). With so few households, stacking patterns and the exposure dilution among clean-stove owners cannot be estimated reliably, and Figure 10 should be read as illustrative.

Under standard MTF methodology, the Exposure attribute is evaluated based on the primary cookstove and kitchen ventilation conditions; secondary stove stacking is not accounted for in the primary tier rating. Households whose primary stove is clean are therefore classified in high tiers even if secondary biomass fires are operated, while households whose primary stove is an open fire remain in Exposure Tier 0 or 1 regardless of secondary clean device ownership.

Figure 10 displays cookstove stacking patterns and the exposure dilution effect among clean cookstove owners.

![Figure 10: Stove Stacking Patterns and the Exposure Dilution Effect Among Clean Cookstove Owners]({{CHART_STOVE_STACKING}})
*Figure 10: Stove stacking patterns and the exposure dilution effect among clean cookstove owners in {{COUNTRY_NAME}}.*

---

### 3.4 Clean Cooking Economic Barriers & Willingness to Pay Module

The transition toward modern cooking services is governed by economic barriers at both the appliance acquisition stage and the recurrent fuel refill stage:
* **High Upfront Capital Outlay:** For clean fuels such as LPG, the initial cost of a double-burner stove, pressurized gas cylinder, regulator, and hose represents a prohibitive barrier for low-income households.
* **Lump-Sum Refill Liquidity Constraints:** Even when appliances are acquired, the lump-sum cash outlay required to refill a standard 6 kg or 12 kg LPG cylinder prevents cash-constrained households from refilling continuously, prompting reversion to daily purchases of small bags of charcoal or gathered firewood.

As illustrated in the contingent valuation demand curves in Figure 11, household willingness to acquire an improved or clean cookstove is severely constrained under upfront lump-sum pricing, but expands significantly when paired with installment financing and capital subsidies. Spreading equipment costs across 6- to 24-month payment schedules unlocks substantial latent demand across all pricing tiers. However, even with 24-month financing, `{{WTP_COOK_NEVER_NAT}}%` of households decline adopting improved stoves; among households declining, `{{REFUSE_COOK_COST_NAT}}%` cite equipment acquisition costs as the primary impediment, while others report satisfaction with three-stone fires or unreliability of modern fuel supply chains. Overcoming this inertia requires combining results-based financing (RBF) for clean cooking distributors with consumer awareness programs demonstrating the long-term fuel expenditure savings and health benefits of efficient stoves.

![Figure 11: Willingness to Pay Cumulative Demand Curves for Clean Cookstoves]({{CHART_WTP_COOKSTOVE}})
*Figure 11: Comparative cumulative willingness-to-pay demand curves for improved and clean cookstoves across payment modalities and subsidy benchmarks.*

#### Strategic e-Cooking Transition Pathway
Survey microdata confirm that electric cooking currently represents an aspirational rather than prevalent practice: fewer than 0.2% of households (<7 sample households nationally) cook with electricity (`{{STOVE_ELEC_N}}%`). Even among grid-connected households, electric stove uptake stands at only `{{ELEC_STOVE_GRID_NAT}}%` nationwide (`{{ELEC_STOVE_GRID_URB}}%` in urban areas vs. `{{ELEC_STOVE_GRID_RUR}}%` in rural areas). Consequently, national clean cooking strategy must follow a realistic dual-track trajectory:
1. **Near-Term Scalable Focus:** Aggressively scale commercial distribution of high-efficiency Improved Biomass Cookstoves (ICS) in rural areas and expand LPG cylinder recirculation networks in urban centers.
2. **Aspirational Leapfrogging Pillar (e-Cooking):** Introduce targeted electric cooking pilots in high-reliability urban grid zones (Tier 4–5 customers) utilizing energy-efficient appliances such as Electric Pressure Cookers (EPCs), which consume 70–80% less electricity than conventional electric hotplates.

**Grid Infrastructure Prerequisites for e-Cooking:** Scaling electric cooking introduces critical distribution network requirements. The extremely low electric cooking uptake among connected households is directly explained by power quality bottlenecks: MTF survey findings reveal that `{{PCT_VOLTAGE_DAMAGE}}%` of grid-connected households have experienced permanent appliance damage from severe voltage fluctuations and power surges. Deploying high-wattage e-cooking appliances without network upgrades risks rapid equipment burnout and consumer disillusionment. Prioritizing low-voltage distribution transformer reinforcement, automated voltage regulators, and domestic surge protection devices is an indispensable technical precondition before launching wide-scale EPC programs.

---

## CHAPTER 4: GENDER DIMENSIONS & SOCIO-ECONOMIC EQUITY

### 4.1 Demographic & Socioeconomic Profile by Gender of Household Head

In {{COUNTRY_NAME}}, `{{MHH_SHARE}}%` of households are headed by men (MHH) and `{{FHH_SHARE}}%` are headed by women (FHH). Survey indicators disaggregated by gender of household head provide insight into comparative demographic profiles, educational attainment, credit access, and energy uptake.

Female household heads average `{{HEAD_AGE_FHH}}` years of age, compared to `{{HEAD_AGE_MHH}}` years for male household heads. Regarding marital status, `{{HEAD_MARITAL_WIDOW_FHH}}%` of female heads and `{{HEAD_MARITAL_WIDOW_MHH}}%` of male heads are widowed, while `{{HEAD_MARITAL_MARRIED_FHH}}%` of female heads and `{{HEAD_MARITAL_MARRIED_MHH}}%` of male heads are married or cohabiting. Educational attainment distributions indicate that `{{HEAD_EDUC_NONE_FHH}}%` of female heads and `{{HEAD_EDUC_NONE_MHH}}%` of male heads report no formal schooling; primary education completion is `{{HEAD_EDUC_PRIM_FHH}}%` for female heads and `{{HEAD_EDUC_PRIM_MHH}}%` for male heads; secondary completion is `{{HEAD_EDUC_SEC_FHH}}%` for female heads and `{{HEAD_EDUC_SEC_MHH}}%` for male heads; and higher education completion stands at `{{HEAD_EDUC_HIGH_FHH}}%` for female heads and `{{HEAD_EDUC_HIGH_MHH}}%` for male heads. Access to loans or credit from any source (formal or informal) is reported by `{{CREDIT_ACCESS_FHH}}%` of female heads, compared to `{{CREDIT_ACCESS_MHH}}%` of male heads. Access to credit from formal financial institutions (commercial banks, cooperatives, microfinance, rural banks and state loans, as defined in the country calibration) is `{{CREDIT_FORMAL_FHH}}%` for female heads and `{{CREDIT_FORMAL_MHH}}%` for male heads (`n/a` where the country calibration does not define formal sources).

Figure 12 displays comparative demographic profiles, educational attainment, credit access, and electricity access parity across female- and male-headed households.

![Figure 12: Demographic Characteristics, Educational Attainment, and Energy Access Parity by Gender of Household Head]({{CHART_GENDER_ACCESS}})
*Figure 12: Demographic characteristics, educational attainment, credit access, and electricity access parity by gender of household head in {{COUNTRY_NAME}}.*

Table 4.1 presents the complete demographic and socioeconomic profile across household headship.

---

### Table 4.1: Demographic and Socioeconomic Profile by Gender of Household Head

| Indicator / Characteristic | Male-Headed (MHH) | Female-Headed (FHH) | National Average |
| :--- | :---: | :---: | :---: |
| **Share of Total Households (%)** | `{{MHH_SHARE}}` | `{{FHH_SHARE}}` | `100.0` |
| **Head Has No Formal Schooling (%)** | `{{HEAD_EDUC_NONE_MHH}}` | `{{HEAD_EDUC_NONE_FHH}}` | `{{HEAD_EDUC_NONE_NAT}}` |
| **Head Completed Primary Education (%)** | `{{HEAD_EDUC_PRIM_MHH}}` | `{{HEAD_EDUC_PRIM_FHH}}` | `{{HEAD_EDUC_PRIM_NAT}}` |
| **Head Completed Secondary Education (%)** | `{{HEAD_EDUC_SEC_MHH}}` | `{{HEAD_EDUC_SEC_FHH}}` | `{{HEAD_EDUC_SEC_NAT}}` |
| **Head Completed Higher Education (%)** | `{{HEAD_EDUC_HIGH_MHH}}` | `{{HEAD_EDUC_HIGH_FHH}}` | `{{HEAD_EDUC_HIGH_NAT}}` |
| **Head Has Access to Loans / Credit, Any Source (%)** | `{{CREDIT_ACCESS_MHH}}` | `{{CREDIT_ACCESS_FHH}}` | `{{CREDIT_ACCESS_NAT}}` |
| **Head Has Access to Credit from Formal Institutions (%)** | `{{CREDIT_FORMAL_MHH}}` | `{{CREDIT_FORMAL_FHH}}` | `{{CREDIT_FORMAL_NAT}}` |
| **Electricity Access Rate (Tier 1-5, %)** | `{{MHH_ELEC_ACC}}` | `{{FHH_ELEC_ACC}}` | `{{ELEC_ACC_NAT}}` |
| **WTP Grid Connection Upfront (%)** | `{{WTP_GRID_UPFRONT_MHH}}` | `{{WTP_GRID_UPFRONT_FHH}}` | `{{WTP_GRID_UPFRONT_NAT}}` |
| **WTP Grid Connection (12-Mo. Plan, %)** | `{{WTP_GRID_12M_MHH}}` | `{{WTP_GRID_12M_FHH}}` | `{{WTP_GRID_12M_NAT}}` |

---

### 4.2 Energy Access and Willingness to Pay by Gender of Household Head

Comparisons below test the difference between female- and male-headed households using the survey design; "not statistically different" means the 95% confidence interval of the difference includes zero.

Electricity access (Tier 1+) is `{{GENDER_ELEC_FHH}}%` for female-headed households and `{{GENDER_ELEC_MHH}}%` for male-headed households: the female-headed rate is `{{GENDER_ELEC_VERDICT}}` the male-headed rate (difference `{{GENDER_ELEC_DIFF}}` percentage points, 95% CI `{{GENDER_ELEC_CI}}`). The share of households living in urban areas is `{{GENDER_URBAN_FHH}}%` among female-headed and `{{GENDER_URBAN_MHH}}%` among male-headed households (difference `{{GENDER_URBAN_DIFF}}` points, CI `{{GENDER_URBAN_CI}}`); the report does not decompose the access difference by location.

Access to credit from any source is `{{GENDER_CREDIT_FHH}}%` for female heads and `{{GENDER_CREDIT_MHH}}%` for male heads (difference `{{GENDER_CREDIT_DIFF}}` points, CI `{{GENDER_CREDIT_CI}}`): female-headed households are `{{GENDER_CREDIT_VERDICT}}` male-headed households. For credit from formal institutions the shares are `{{GENDER_CREDIT_FORMAL_FHH}}%` and `{{GENDER_CREDIT_FORMAL_MHH}}%` (female `{{GENDER_CREDIT_FORMAL_VERDICT}}` male; CI `{{GENDER_CREDIT_FORMAL_CI}}`). Willingness to pay the grid connection fee upfront is `{{GENDER_WTP_UPFRONT_FHH}}%` for female heads and `{{GENDER_WTP_UPFRONT_MHH}}%` for male heads (female `{{GENDER_WTP_UPFRONT_VERDICT}}` male; CI `{{GENDER_WTP_UPFRONT_CI}}`). With a 12-month installment plan the shares are `{{GENDER_WTP_12M_FHH}}%` and `{{GENDER_WTP_12M_MHH}}%` (female `{{GENDER_WTP_12M_VERDICT}}` male; CI `{{GENDER_WTP_12M_CI}}`).

The clearest gap is education: `{{GENDER_EDUC_NONE_FHH}}%` of female heads have no formal schooling compared with `{{GENDER_EDUC_NONE_MHH}}%` of male heads (female `{{GENDER_EDUC_NONE_VERDICT}}` male; difference `{{GENDER_EDUC_NONE_DIFF}}` points, CI `{{GENDER_EDUC_NONE_CI}}`).

Cookstove purchase decisions are reported as made primarily by female household members in `{{COOK_DEC_FEMALE_NAT}}%` of households, by male members in `{{COOK_DEC_MALE_NAT}}%`, and jointly in `{{COOK_DEC_JOINT_NAT}}%`.

---

### 4.3 Home Production, Time Poverty, and Labor Supply Release (Dinkelman 2011 Model)

In seminal econometric work on the employment effects of infrastructure expansion, Taryn Dinkelman (2011, American Economic Review) established that rural electrification alters household time allocation through a home production channel: by substituting modern energy for labor-intensive domestic chores, electrification reduces the time women must allocate to home production, thereby releasing female labor supply for market-oriented employment. In subsequent research, Dinkelman et al. (2024) demonstrate that long-run access to modern household infrastructure permanently shifts women's lifetime labor market trajectories out of unpaid domestic labor and into productive non-farm enterprises.

Time-use data from the {{SURVEY_YEAR}} MTF survey in {{COUNTRY_NAME}} provide empirical verification of this home production burden. Adult women spend an average of `{{WOMEN_COOK_TIME}}` minutes per day preparing meals, compared to `{{MEN_COOK_TIME}}` minutes for adult men.

In addition to cooking, adult women bear the primary responsibility for fuelwood collection and preparation. with trip times and frequencies as recorded in the survey. Annualized across 365 calendar days, women spend an average of `{{WOMEN_FUEL_TIME}}` minutes per calendar day collecting firewood (compared to `{{MEN_FUEL_TIME}}` minutes for adult men), equivalent to `{{WOMEN_FUEL_WORKDAYS}}` eight-hour working days per woman per year spent on fuel gathering. Together with cooking (`{{WOMEN_COOK_TIME}}` minutes per day), the time women spend on cooking and fuel gathering is the sum of the two averages.

The survey does not measure how freed-up time would be used; the link between cleaner cooking and women's employment cited above comes from the literature, not from this survey.

Figure 13 illustrates the intra-household time-use burden for meal preparation and firewood collection across adult women and men.

![Figure 13: Intra-Household Time-Use Burden for Fuelwood Collection and Cooking Across Demographic Groups]({{CHART_GENDER_FUEL}})
*Figure 13: Intra-household time-use burden for fuelwood collection and cooking across demographic groups in {{COUNTRY_NAME}}.*

---

### 4.4 Gender-Informed Energy Interventions

Integrating gender considerations into national energy planning requires addressing both access to energy infrastructure and women's economic participation across the energy supply chain. Because women bear the primary responsibility for cooking and fuel gathering while making `{{COOK_DEC_FEMALE_NAT}}%` of cookstove purchasing decisions, clean cooking market interventions must be designed in direct consultation with women's cooperatives, community savings associations, and female entrepreneurs. Priorities include:
1. **Utility-Backed On-Bill Financing:** Introducing 12- to 24-month connection fee installment facilities: the share of households willing to connect rises from `{{WTP_GRID_UPFRONT_NAT}}%` when the fee is paid upfront to `{{WTP_GRID_12M_NAT}}%` with a 12-month plan.
2. **Female Energy Entrepreneurship Networks:** Establishing targeted credit and working capital facilities for women-led distributors of Improved Cookstoves and Solar Home Systems.
3. **Gender-Targeted Subsidies:** Providing connection vouchers and internal wiring assistance for vulnerable female heads of household.

---

## CHAPTER 5: STRATEGIC POLICY RECOMMENDATIONS & INVESTMENT ROADMAP

Based on the empirical findings of the {{SURVEY_YEAR}} Multi-Tier Framework survey, the following pillars are proposed for the Government of {{COUNTRY_NAME}}, development partners, utility operators and private financiers. Each pillar states the survey evidence it rests on. Responsible institutions, costs and sequencing are not derived from survey data; they are to be set with the country team and are not stated here.

### 1. Distribution Network Quality and Evening Supply
Among grid-connected households, `{{BINDING_TOP1}}` is the attribute that most often sets the lowest tier (`{{BINDING_TOP1_PCT}}%`), followed by `{{BINDING_TOP2}}` (`{{BINDING_TOP2_PCT}}%`; Table 2.2b). `{{PCT_EVE_SHORTAGE}}%` of grid-connected households receive less than 4 hours of supply in the evening peak, `{{PCT_VOLTAGE_DAMAGE}}%` report appliance damage from voltage problems, and `{{OUTAGES_LT3_WK}}%` have fewer than 3 outages per week (average `{{AVG_OUTAGES_PER_WEEK}}` per week). Reinforcing supply during the evening peak and protecting against voltage problems would address the attributes the data shows are limiting tiers. Stable supply is also a precondition for any future electric cooking.

### 2. Connecting Households in Electrified Areas
`{{UNDER_THE_GRID_NAT}}%` of households live in electrified enumeration areas, but only `{{GRID_UPTAKE_NAT}}%` of them are connected. Raising that rate to 60% would add about `{{DENS_GAIN_60}}` percentage points to national grid access; Table 2.6 gives other targets. Willingness to pay the connection fee upfront is `{{WTP_GRID_UPFRONT_NAT}}%`, compared with `{{WTP_GRID_12M_NAT}}%` if the fee can be paid over 12 months and `{{WTP_GRID_WAIVED_NAT}}%` if it is waived. Among households that would not connect even with a waived fee, `{{REFUSE_WIRING_COST_NAT}}%` cite the cost of internal wiring. Installment payment of the connection fee and support for internal wiring follow directly from these results.

### 3. Off-Grid Solar Where the Grid Does Not Reach
In rural areas `{{GRID_ACC_RUR}}%` of households are served by the grid and `{{SOLAR_ACC_RUR}}%` by off-grid solar, while `{{ELEC_T0_NAT}}%` of households nationwide remain in Tier 0. Households outside electrified areas depend on off-grid options. The survey describes the devices households own (Annex 3) but does not measure delivery cost, so the choice between mini-grids and solar home systems needs separate analysis.

### 4. Tariff Design and Payment Flexibility
The affordability test uses a tariff of `{{TARIFF_PER_KWH}}` for the standard consumption package (source: {{TARIFF_SOURCE}}); `{{AFFORD_BASE}}%` of households meet the 5% threshold, falling to `{{AFFORD_P20}}%` if the tariff were 20% higher (rising to `{{AFFORD_M20}}%` if 20% lower). The tariff schedule recorded in the Calibration workbook shows that the lifeline block applies only up to `{{TARIFF_LIFELINE_KWH}}` kWh per month; consumption above it is billed on a different tariff. Because the standard package (about 30 kWh per month) lies above that threshold, the regulator may wish to review how the structure affects households near it. Among connected households, median monthly electricity spending is `{{GRID_MONTHLY_SPEND_MEDIAN}}` {{CURRENCY_CODE}} (Table 2.3).

### 5. Clean Cooking
Open fires and traditional stoves account for `{{THREESTONE_NAT}}%` of households' main stoves (open fire `{{STOVE_3STONE_N}}%`, traditional `{{STOVE_TRAD_N}}%`), improved stoves for `{{STOVE_ICS_N}}%`, and clean gas or electric stoves for `{{CLEAN_STOVE_NAT}}%`. Among households that purchase cooking fuel, spending is `{{FUEL_SHARE_Q1}}%` of total expenditure in the poorest quintile and `{{FUEL_SHARE_Q5}}%` in the richest (Table 5.1), so fuel costs weigh most on poorer households. Time spent cooking differs little between stove types (Table 3.2), so time savings should not be assumed as an argument for improved stoves. Estimates for clean gas and electric stoves rest on very few sampled households.

##### Table 5.1: Cooking Fuel Purchase and Spending by Expenditure Quintile

| Expenditure quintile | Households (n) | Households buying fuel | Median annual spending, {{CURRENCY_CODE}} (buyers) | Share of total expenditure, mean (95% CI) |
| :--- | :---: | :---: | :---: | :---: |
{{TBL_FUEL_ROWS}}

### 6. Gender
Female-headed households have `{{GENDER_ELEC_VERDICT}}` male-headed households in electricity access (`{{GENDER_ELEC_FHH}}%` vs. `{{GENDER_ELEC_MHH}}%`) and are `{{GENDER_CREDIT_VERDICT}}` them in credit access from any source (from formal institutions: `{{GENDER_CREDIT_FORMAL_VERDICT}}`). The clearest difference is education: `{{GENDER_EDUC_NONE_FHH}}%` of female heads have no formal schooling, compared with `{{GENDER_EDUC_NONE_MHH}}%` of male heads. Women make `{{COOK_DEC_FEMALE_NAT}}%` of cookstove purchase decisions, and adult women spend an average of `{{WOMEN_FUEL_TIME}}` minutes per day collecting fuel. Programs on clean cooking and fuel time reduction should therefore reach women directly; recommendations based on a credit gap are not supported by the data.

### 7. Data Systems
Short MTF modules could be integrated into the national statistics office's regular household surveys to monitor tiers over time. Survey microdata can be combined with network and geospatial data to compare grid densification, grid extension, mini-grids and off-grid solar for unserved areas.

---

## TECHNICAL ANNEXES

<!-- lint:allow-literals: MTF framework definitions (published reference thresholds) -->
### Annex 1: Multi-Tier Framework Reference Matrices

#### Table A1.1: Multi-Tier Framework for Measuring Access to Electricity

| Attribute | Tier 0 | Tier 1 | Tier 2 | Tier 3 | Tier 4 | Tier 5 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Capacity** (Peak Power) | <3W | >=3W | >=50W | >=200W | >=800W | >=2,000W |
| **Daily Availability** | <4 hours | >=4 hours | >=4 hours | >=8 hours | >=16 hours | >=23 hours |
| **Evening Availability** | <1 hour | >=1 hour | >=2 hours | >=3 hours | >=4 hours | >=4 hours |
| **Reliability** | Disrupted | -- | -- | <=14 outages/wk | <=14 outages/wk | <=3 outages/wk |
| **Quality** | Unstable | -- | -- | -- | No appliance damage | No appliance damage |
| **Affordability** | Unaffordable | -- | -- | <5% budget | <5% budget | <5% budget |
| **Formality** | Informal | -- | -- | -- | Formal payment | Formal payment |
| **Health & Safety** | Past accidents | -- | -- | -- | Safe | Safe |

#### Table A1.2: Multi-Tier Framework for Measuring Access to Modern Energy Cooking Solutions

| Attribute | Tier 0 | Tier 1 | Tier 2 | Tier 3 | Tier 4 | Tier 5 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Cooking Exposure** | Open fire / no vent | Basic biomass | Moderate vent | Chimney / good vent | Clean fuel (LPG/bio) | Electric / Solar |
| **Efficiency** | <10% | >=10% | >=20% | >=30% | >=40% | >=50% |
| **Convenience: Fuel Time** | >=7 hrs/wk | <7 hrs/wk | <3 hrs/wk | <1.5 hrs/wk | <0.5 hrs/wk | <0.5 hrs/wk |
| **Convenience: Prep Time** | >=15 min/meal | <15 min | <10 min | <5 min | <2 min | <2 min |
| **Safety** | Past serious burns | -- | -- | Minor burns | Safe | Safe |
| **Affordability** | >=5% budget | -- | -- | -- | <5% budget | <5% budget |
| **Fuel Availability** | <80% year | -- | -- | >=80% year | Ready availability | Continuous |

---

<!-- lint:end -->
### Annex 2: Survey Sampling Methodology & Primary Sampling Units

{{SAMPLING_ANNEX}}

---

### Annex 2b: Electricity Access by {{ADMIN1_UNIT_LABEL}} (Indicative)

The survey was designed to give estimates for urban and rural strata, not for individual {{ADMIN1_UNIT_LABEL_PLURAL}}. Table A2.1 therefore reports {{ADMIN1_UNIT_LABEL}}-level electricity access (Tier 1 or above) for reference only. A {{ADMIN1_UNIT_LABEL}} is marked "Indicative only" if it has fewer than 30 sampled households, fewer than 5 enumeration areas, or a coefficient of variation above 30%; `{{ADMIN1_RELIABLE_N}}` of `{{ADMIN1_TOTAL_N}}` meet the criteria. Differences between {{ADMIN1_UNIT_LABEL_PLURAL}} should not be inferred from these estimates when the confidence intervals overlap.

##### Table A2.1: Electricity Access (Tier 1+) by {{ADMIN1_UNIT_LABEL}}

| {{ADMIN1_UNIT_LABEL}} | Households (n) | EAs (n) | Access (%) | 95% CI | Reliability |
| :--- | :---: | :---: | :---: | :---: | :--- |
{{TBL_ADMIN1_ROWS}}

---

### Annex 3: Data Visualizations Gallery

The following publication-grade charts summarize the complete empirical diagnostic suite for {{COUNTRY_NAME}}:

* **Figure 1:** Multi-Tier Framework Electricity Access Tier Distribution Across National, Urban, and Rural Populations
  ![Figure 1: Multi-Tier Framework Electricity Access Tier Distribution Across National, Urban, and Rural Populations]({{CHART_ELEC_TIERS}})

* **Figure 2:** Household Electricity Source Mix and Exclusion of Dry-Cell Torches Under SDG 7.1.1
  ![Figure 2: Household Electricity Source Mix and Exclusion of Dry-Cell Torches Under SDG 7.1.1]({{CHART_SOURCE_MIX}})

* **Figure 2B:** Off-Grid Solar Device Typology (Lanterns vs. SLS vs. SHS) Across National, Urban, and Rural Populations
  ![Figure 2B: Off-Grid Solar Device Typology Across National, Urban, and Rural Populations]({{CHART_SOLAR_TYPOLOGY}})

* **Figure 3:** Household Electricity and Modern Energy Cooking Access Across National Consumption Expenditure Quintiles (Q1 to Q5)
  ![Figure 3: Household Electricity and Modern Energy Cooking Access Across National Consumption Expenditure Quintiles (Q1 to Q5)]({{CHART_QUINTILE_CURVE}})

* **Figure 4:** The Under-the-Grid Uptake Funnel and National Densification Deficit
  ![Figure 4: The Under-the-Grid Uptake Funnel and National Densification Deficit]({{CHART_UNDER_GRID}})

* **Figure 5:** Primary Stated Barriers to Gaining Grid Connection
  ![Figure 5: Primary Stated Barriers to Gaining Grid Connection]({{CHART_GRID_BARRIERS}})

* **Figure 6:** Willingness to Pay Cumulative Demand Curves for National Grid Connection
  ![Figure 6: Willingness to Pay Cumulative Demand Curves for National Grid Connection]({{CHART_WTP_GRID}})

* **Figure 7:** Willingness to Pay Cumulative Demand Curves for Off-Grid Solar Devices
  ![Figure 7: Willingness to Pay Cumulative Demand Curves for Off-Grid Solar Devices]({{CHART_WTP_SOLAR}})

* **Figure 8:** Primary Cookstove Typology and Primary Fuel Distribution Across National, Urban, and Rural Populations
  ![Figure 8: Primary Cookstove Typology and Primary Fuel Distribution Across National, Urban, and Rural Populations]({{CHART_STOVE_FUELS}})

* **Figure 9:** Multi-Tier Framework Modern Energy Cooking Services (MECS) Tier Distribution
  ![Figure 9: Multi-Tier Framework Modern Energy Cooking Services (MECS) Tier Distribution]({{CHART_COOKING_TIERS}})

* **Figure 10:** Stove Stacking Patterns and the Exposure Dilution Effect Among Clean Cookstove Owners
  ![Figure 10: Stove Stacking Patterns and the Exposure Dilution Effect Among Clean Cookstove Owners]({{CHART_STOVE_STACKING}})

* **Figure 11:** Willingness to Pay Cumulative Demand Curves for Clean Cookstoves
  ![Figure 11: Willingness to Pay Cumulative Demand Curves for Clean Cookstoves]({{CHART_WTP_COOKSTOVE}})

* **Figure 12:** Demographic Characteristics, Educational Attainment, and Energy Access Parity by Gender of Household Head
  ![Figure 12: Demographic Characteristics, Educational Attainment, and Energy Access Parity by Gender of Household Head]({{CHART_GENDER_ACCESS}})

* **Figure 13:** Intra-Household Time-Use Burden for Fuelwood Collection and Cooking Across Demographic Groups
  ![Figure 13: Intra-Household Time-Use Burden for Fuelwood Collection and Cooking Across Demographic Groups]({{CHART_GENDER_FUEL}})

---

<!-- lint:allow-literals: ISO/IWA cookstove performance standards (published reference values) -->
### Annex 4: Standard Cookstove Typology, Efficiency Standards, and ISO Performance Targets

The International Organization for Standardization (ISO) established technical standard ISO 19867-1 and Voluntary Performance Targets (VPT) for cookstoves, classifying cooking technologies across six tiers (Tier 0 to Tier 5) based on laboratory and field testing:

1. **Carbon Monoxide (CO) Emissions:** Evaluates grams of CO emitted per megajoule of useful cooking energy ($MJ_{d}$). Tiers range from Tier 0 (>16 g/MJd) for traditional open fires to Tier 5 (<3.0 g/MJd) for clean LPG, biogas, and electric induction cookers.
2. **Fine Particulate Matter ($PM_{2.5}$) Emissions:** Evaluates milligrams of $PM_{2.5}$ emitted per megajoule of useful energy. Tiers range from Tier 0 (>1,000 mg/MJd) to Tier 5 (<5 mg/MJd). Only modern clean fuels (electricity, LPG, ethanol, biogas) achieve Tier 4 or Tier 5.
3. **Thermal Efficiency:** Measures the percentage of released fuel energy transferred into the cooking vessel. Tiers range from Tier 0 (<10%) for open three-stone fires, through Tiers 2–3 (20–35%) for improved biomass cookstoves, to Tiers 4–5 (40–85%+) for modern pressurized gas and electric induction cooking appliances.
4. **Safety & Durability:** Evaluates mechanical stability, sharp edges, operational surface temperatures, and flame containment based on standardized protocol checklists.

---

<!-- lint:end -->
### REFERENCES & CORE PUBLICATIONS

* **Bhatia, Mikul, and Nicolina Angelou.** 2015. *Beyond Connections: Energy Access Redefined.* ESMAP Technical Report 008/15. Washington, DC: World Bank Group.
* **Burnett, Richard, et al.** 2014. "An Integrated Risk Function for Estimating the Global Burden of Disease Attributable to Ambient and Household Fine Particulate Matter Exposure." *Environmental Health Perspectives* 122 (4): 397–403.
* **Dinkelman, Taryn.** 2011. "The Effects of Rural Electrification on Employment: New Evidence from South Africa." *American Economic Review* 101 (7): 3078–3108.
* **Dinkelman, Taryn, et al.** 2024. "Infrastructure Investments and the Long-Run Trajectory of Female Labor Supply in Developing Economies." *Journal of Development Economics* (forthcoming).
* **ESMAP.** 2020. *The State of Access to Modern Energy Cooking Services.* Washington, DC: World Bank Group.
* **IEA, IRENA, UNSD, World Bank, and WHO.** 2024. *Tracking SDG 7: The Energy Progress Report 2024.* Washington, DC: World Bank.
* **International Organization for Standardization (ISO).** 2018. *Clean cookstoves and clean cooking solutions — Harmonized laboratory test protocols — Part 1: Standard test sequence for emissions and performance, safety and durability.* ISO 19867-1:2018. Geneva: ISO.
* **Lee, Kenneth, Edward Miguel, and Catherine Wolfram.** 2020. "Experimental Evidence on the Economics of Rural Electrification." *Journal of Political Economy* 128 (4): 1523–1565.
* **Smith, Kirk R., and Jennifer L. Peel.** 2010. "Mind the Gap: Incomplete Transition to Clean Cooking and Health Benefits." *Annual Review of Public Health* 31: 275–294.
* **World Bank.** 2023. *Multi-Tier Framework Survey Methodology and Implementation Guidelines.* Washington, DC: World Bank Group.
* **World Health Organization (WHO).** 2014. *WHO Guidelines for Indoor Air Quality: Household Fuel Combustion.* Geneva: World Health Organization.

---
*Report published by the World Bank Group and the Energy Sector Management Assistance Program (ESMAP), Washington, DC.*
