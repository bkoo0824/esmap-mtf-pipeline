#!/usr/bin/env python3
"""
sync_config.py — Synchronizes country_config.yaml to STATA globals (00_country_globals.do).
Ensures zero parameter divergence between Python and STATA pipelines.
"""
import sys
from pathlib import Path
import yaml

REQUIRED_KEYS = ("country", "country_iso3", "survey_year", "master_dta", "currency", "psu_var")


def read_tariff(calibration_path, iso3):
    """Tariff (local currency per kWh) for iso3 from the workbook's National_Tariff_Benchmark sheet."""
    import openpyxl
    wb = openpyxl.load_workbook(calibration_path, data_only=True, read_only=True)
    if "National_Tariff_Benchmark" not in wb.sheetnames:
        return None
    rows = list(wb["National_Tariff_Benchmark"].iter_rows(values_only=True))
    if not rows:
        return None
    hdr = [str(h).strip() if h is not None else "" for h in rows[0]]
    if "iso3" not in hdr or "tariff_per_kwh_local" not in hdr:
        return None
    i_iso, i_tf = hdr.index("iso3"), hdr.index("tariff_per_kwh_local")
    i_cur = hdr.index("currency_code") if "currency_code" in hdr else None
    i_utl = hdr.index("utility_name") if "utility_name" in hdr else None
    for r in rows[1:]:
        if r and r[i_iso] and str(r[i_iso]).strip().upper() == iso3.upper() and r[i_tf] is not None:
            return {
                "tariff": float(r[i_tf]),
                "currency": str(r[i_cur]) if i_cur is not None and r[i_cur] else "",
                "utility": str(r[i_utl]) if i_utl is not None and r[i_utl] else "",
            }
    return None

STOVE_GROUP_NUM = {"open_fire": 1, "traditional": 2, "ics": 3, "clean_gas": 4,
                   "clean_electric": 5, "clean_solar": 6, "other": 555}


def read_stove_typology(calibration_path):
    """Per-code stove tiers from sheet Cookstove_Typology -> three Stata 'code:value' maps.
    Codes with a blank tier are skipped (left missing, never imputed). Returns None if sheet absent."""
    import openpyxl
    wb = openpyxl.load_workbook(calibration_path, data_only=True, read_only=True)
    if "Cookstove_Typology" not in wb.sheetnames:
        return None
    rows = list(wb["Cookstove_Typology"].iter_rows(values_only=True))
    if not rows:
        return None
    hdr = [str(h).strip() if h is not None else "" for h in rows[0]]
    need = ["questionnaire_code", "iso_emission_tier", "efficiency_tier", "stove_group"]
    if any(n not in hdr for n in need):
        return None
    ix = {n: hdr.index(n) for n in need}
    emit, efcy, grp = [], [], []
    for r in rows[1:]:
        if not r or r[ix["questionnaire_code"]] is None:
            continue
        for c in str(r[ix["questionnaire_code"]]).replace(";", ",").split(","):
            c = c.strip()
            if not c:
                continue
            c = str(int(float(c)))
            g = str(r[ix["stove_group"]] or "").strip().lower()
            if g in STOVE_GROUP_NUM:
                grp.append(f"{c}:{STOVE_GROUP_NUM[g]}")
            elif g:
                print(f"WARNING: unknown stove_group '{g}' for code {c} (ignored)")
            if r[ix["iso_emission_tier"]] is not None:
                emit.append(f"{c}:{int(r[ix['iso_emission_tier']])}")
            if r[ix["efficiency_tier"]] is not None:
                efcy.append(f"{c}:{int(r[ix['efficiency_tier']])}")
    return {"emit": " ".join(emit), "efcy": " ".join(efcy), "group": " ".join(grp)}


def write_recode_csv(calibration_path, out_csv):
    """Numeric other-specify recodes (override else suggested code) as variable,text,code for Stata.
    Text is lower-cased and trimmed (Stata side uses ustrlower/strtrim). Returns number of rows."""
    import csv
    import openpyxl
    wb = openpyxl.load_workbook(calibration_path, data_only=True, read_only=True)
    n = 0
    seen = {}
    if "Other_Specify_Recodes" in wb.sheetnames:
        rows = list(wb["Other_Specify_Recodes"].iter_rows(values_only=True))
        hdr = [str(h).strip() if h is not None else "" for h in rows[0]] if rows else []
        if all(c in hdr for c in ("variable_name", "raw_text_response", "suggested_target_code")):
            iv, it, isg = hdr.index("variable_name"), hdr.index("raw_text_response"), hdr.index("suggested_target_code")
            ia = hdr.index("coordinator_approved_code") if "coordinator_approved_code" in hdr else None
            for r in rows[1:]:
                if not r or r[iv] is None or r[it] is None:
                    continue
                code = r[ia] if ia is not None and r[ia] is not None else r[isg]
                try:
                    code = float(str(code).strip())
                except (TypeError, ValueError):
                    continue
                seen[(str(r[iv]).strip(), str(r[it]).strip().lower())] = code
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["variable", "text", "code"])
        for (v, t), c in seen.items():
            w.writerow([v, t, int(c) if c == int(c) else c]); n += 1
    return n


def sync_config(config_yaml_path=None, output_do_path=None, calibration_path=None, data_dir=None):
    base_dir = Path(__file__).resolve().parent.parent
    if config_yaml_path is None:
        config_yaml_path = base_dir / "config" / "country_config.yaml"
    else:
        config_yaml_path = Path(config_yaml_path)

    if output_do_path is None:
        output_do_path = base_dir / "stata_pipeline" / "Do-file" / "00_country_globals.do"
    else:
        output_do_path = Path(output_do_path)

    if not config_yaml_path.exists():
        print(f"❌ Error: Config file not found: {config_yaml_path}")
        sys.exit(1)

    with open(config_yaml_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    missing = [k for k in REQUIRED_KEYS if cfg.get(k) in (None, "")]
    if missing:
        print(f"❌ Error: country_config.yaml is missing required key(s): {', '.join(missing)}. "
              "No defaults are assumed.")
        sys.exit(1)

    # Electricity tariff for the affordability tier: from the calibration workbook
    # (National_Tariff_Benchmark, matched on iso3). No default tariff exists.
    if calibration_path is None:
        calibration_path = base_dir / "config" / "mtf_calibration_standard.xlsx"
    calibration_path = Path(calibration_path)
    tariff = None
    if calibration_path.exists():
        tariff = read_tariff(calibration_path, str(cfg["country_iso3"]))
    if tariff is None:
        print(f"❌ Error: no tariff for ISO3 '{cfg['country_iso3']}' in sheet National_Tariff_Benchmark of "
              f"{calibration_path}. Add a row (iso3, currency_code, tariff_per_kwh_local) and re-run.")
        sys.exit(1)

    lines = [
        "* ==============================================================================",
        "* Auto-generated from config/country_config.yaml by sync_config.py",
        "* DO NOT EDIT DIRECTLY. Edit config/country_config.yaml and re-run sync_config.py",
        "* ==============================================================================",
        "",
        f'global country          "{cfg["country"]}"',
        f'global country_iso3     "{cfg["country_iso3"]}"',
        f'global survey_year      {cfg["survey_year"]}',
        f'global master_dta       "{cfg["master_dta"]}"',
        f'global currency         "{cfg["currency"]}"',
        f'global psu_var          "{cfg["psu_var"]}"',
        f'global credit_no_access_codes "{" ".join(str(int(float(x))) for x in (cfg.get("credit_no_access_codes") or []))}"',
        f'global credit_formal_codes "{" ".join(str(int(float(x))) for x in (cfg.get("credit_formal_codes") or []))}"',
        "",
        "* Electricity tariff (local currency / kWh) from the calibration workbook, National_Tariff_Benchmark",
        f'global tariff_per_kwh   {tariff["tariff"]}',
        f'global tariff_currency  "{tariff["currency"]}"',
        f'global tariff_utility   "{tariff["utility"]}"',
        ""
    ]

    # Cookstove tiers from the workbook (Cookstove_Typology) - no hard-coded stove mapping in the do-files
    st = read_stove_typology(calibration_path) if calibration_path.exists() else None
    if st:
        lines += ["* Cookstove typology from the calibration workbook (code:value pairs on SEC_G_Q05)",
                  f'global stove_emit_map  "{st["emit"]}"',
                  f'global stove_efcy_map  "{st["efcy"]}"',
                  f'global stove_group_map "{st["group"]}"', ""]
    else:
        print("WARNING: no Cookstove_Typology sheet; stove maps not written (Stata build will stop).")

    # Other-specify recodes from the workbook -> CSV that the Stata build reads
    recode_csv = output_do_path.parent / "00_other_specify_recodes.csv"
    output_do_path.parent.mkdir(parents=True, exist_ok=True)
    n_rec = write_recode_csv(calibration_path, recode_csv) if calibration_path.exists() else 0
    lines += ["* Other-specify recodes from the calibration workbook (variable,text,code)",
              f'global recode_csv "{recode_csv.as_posix()}"', ""]

    # Raw modules
    raw_mods = cfg.get("raw_modules", {})
    lines.append("* Raw Module Filenames")
    for key, val in raw_mods.items():
        if key == "core_sections":
            continue
        primary_fn = val.get("primary", "") if isinstance(val, dict) else str(val)
        # Use the file that actually exists in the country Data folder (primary first, then fallbacks)
        if data_dir and isinstance(val, dict):
            for cand in [primary_fn] + list(val.get("fallbacks", [])):
                if cand and (Path(data_dir) / cand).exists():
                    primary_fn = cand
                    break
        lines.append(f'global fn_{key:<13} "{primary_fn}"')
        # The Stata build script reads these two names (no underscore / singular)
        alias = {"stove_fuel": "stovefuel", "appliances": "appliance"}.get(key)
        if alias:
            lines.append(f'global fn_{alias:<13} "{primary_fn}"')

    output_do_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_do_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"✓ Successfully generated STATA globals: {output_do_path}")
    print(f"  Country: {cfg['country']} ({cfg['country_iso3']}) | Currency: {cfg['currency']} | Tariff: {tariff['tariff']}/kWh")

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Sync country_config.yaml + calibration tariff to Stata globals.")
    ap.add_argument("--config", default=None)
    ap.add_argument("--output", default=None)
    ap.add_argument("--calibration", default=None, help="Country calibration workbook (default: config/mtf_calibration_standard.xlsx)")
    a = ap.parse_args()
    sync_config(a.config, a.output, a.calibration)
