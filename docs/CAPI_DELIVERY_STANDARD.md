# MTF Survey Data Delivery Standard (CAPI upstream contract)

Purpose: data that arrives from the survey firm can go straight into `python mtf.py check` and the Stata/Python pipelines with no manual repair. The standard is meant to be attached to the firm's terms of reference as a technical annex. Items marked **MUST** are acceptance criteria; **SHOULD** items are strongly recommended.

## 1. Format

1. Each questionnaire section or roster is delivered as one Stata file (`.dta`, version 14 or later) with variable names unchanged from the Survey Solutions export (e.g. `SEC_A1_Q8`, `SEC_G_Q03`). MUST
2. Value labels and variable labels are embedded (use the "Stata with labels" export, never labels dropped). MUST. Region names (`SEC_A_Q01`) are read from these labels.
3. Text responses stay in the original survey language; no manual translation or editing of raw files. MUST
4. Special codes follow the questionnaire (e.g. 555 "Other, specify", 888, 9, -888) and are documented in the codebook. MUST
5. Files are never hand-edited after export. Any correction goes through the CAPI system or a logged correction file. MUST

## 2. File names (contract)

Required modules (preflight stops without them): `admin_info.dta`, `section_a1_hh_roster.dta`.

Standard names expected by `config/country_config.yaml` (the `raw_modules` block). Alternates are accepted only if listed there as fallbacks:

| Module | File |
|---|---|
| Household identification, region, weights | `admin_info.dta` |
| Household roster | `section_a1_hh_roster.dta` |
| Sections A2, B, C, D, E, G, K, O, Q, R, S | `section_a2.dta`, `section_b.dta`, ... |
| Food and non-food expenditure rosters | `section_o_food_roster.dta`, `section_o_nonfood_1mon_roster.dta`, `section_o_nonfood_12mon_roster.dta` |
| Generators, batteries, solar devices | `section_c_generator_roster.dta`, `section_c_rechargeablebattery_roster.dta`, `section_c_solardevice_roster.dta` |
| Appliances | `section_f_appliance_roster.dta` |
| Cookstoves and stove fuels | `section_g_cookstoves_roster.dta`, `section_g_stovefuel_roster.dta` |
| Fuel consumption, lighting fuel, collection time | `section_i_fuel_consumption_roster.dta`, `section_h_fuel_h11_roster.dta`, `section_i_time_collecting_roster.dta` |
| Time use | `section_i_time_use_roster.dta` |

If the survey instrument legitimately omits a module (e.g. no time-use roster), the firm states this in the delivery note; the country config records it, so the absence is a documented decision, not a silent gap.

## 3. Keys and structure

1. `interview__id` is present in every file and unique in `admin_info`. MUST
2. Roster files carry the parent `interview__id` and their own roster id (e.g. `cookstoves__id`). MUST
3. Exactly one household head per household (`SEC_A1_Q4 == 1`). MUST; exceptions listed in the delivery note.
4. No test, training or incomplete interviews; the delivery note states how many interviews were rejected and why. MUST

## 4. Survey design variables

Delivered with the data (in `admin_info.dta` or a design file), never reconstructed by the analyst: sampling weight, stratum, PSU/enumeration area, urban/rural, region (with labels). MUST. The weight variable name and construction are stated in the delivery note.

## 5. Coding and verbatim responses

1. Open-ended "Other, specify" responses are delivered with the original text. MUST
2. The firm SHOULD pre-code frequent verbatim answers against the project codebook (stove types, fuels) in a separate recode file, never overwriting the raw variable.
3. Outliers and impossible values are flagged in a separate file; raw values are untouched. SHOULD
4. Expenditure units and recall periods match the questionnaire; the delivery note lists the currency. MUST

## 6. Delivery package

| Item | Content |
|---|---|
| Raw `.dta` modules | as above, in one folder `Data/` |
| Delivery note (1 page) | interview counts, rejected cases, weight definition, omitted modules, known data problems, currency, survey wave/year |
| Codebook | variable and value labels export, including special codes |
| Questionnaire | final version actually fielded, with change log |
| Country config inputs | currency, survey year, region list, tariff source (utility, effective date) |

## 7. Acceptance check (run on receipt)

1. Place the files in `<Country>/Data/` and fill `config/country_config.yaml`.
2. Run `python mtf.py --country-dir <Country> check`.
3. Any `ERROR` line is returned to the firm; `WARN` lines are reviewed against the delivery note.
4. Payment milestones should be tied to a clean `check` and a signed delivery note.

## 8. Instrument design recommendations (next wave)

1. Keep the "Other, specify" share low: pilot results should be used to add the most frequent answers as listed options.
2. Use identical question ids and answer codes across countries; country-specific changes go in an adaptation log.
3. Keep education, stove and fuel answer lists aligned to the project codebook, so that no per-country recode of code numbers is needed.
4. Record the electricity tariff source at fieldwork (utility, block, date) for the calibration workbook.
