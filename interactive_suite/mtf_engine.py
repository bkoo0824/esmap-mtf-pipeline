#!/usr/bin/env python3
"""
mtf_engine.py — ESMAP Multi-Tier Framework (MTF) Full Production Analytical Engine
=============================================================================
Author: Bryan Koo / Antigravity AI Executive Operating Agent
World Bank ESMAP | Energy Global Practice

Purpose:
  1. Provides a 100% open-source, Stata-free analytical calculation engine
     for World Bank MTF household energy survey datasets.
  2. Computes the complete 10 official analytical sheets matching Stata's
     MTF_Summary.xlsx (Electricity_Tiers, Cooking_Tiers, Disagg_UrbanRural,
     Disagg_Quintile, Disagg_Gender, Grid_Barriers_WTP, Solar_WTP_Issues,
     Appliances_Use, Regional_Disagg, Gender_Profiles).
  3. Provides an executive Indicator_Catalog sheet replacing raw token dumps
     with human-readable Category, Indicator Name, Unit, and Descriptions.
  4. Exports 360+ calibrated scalar tokens to JSON strictly matching Stata's
     07_export.do for automated Word report injection.
"""

import os
import sys
import re
import json
import argparse
import warnings
from pathlib import Path
from typing import Dict, Any, Optional, List

import pandas as pd
import numpy as np

warnings.simplefilter(action="ignore", category=pd.errors.PerformanceWarning)


def weighted_mean(series: pd.Series, weights: pd.Series, mask: Optional[pd.Series] = None) -> float:
    """Calculates survey-weighted mean matching Stata svy: mean point estimate."""
    if mask is not None:
        s = series[mask]
        w = weights[mask]
    else:
        s = series
        w = weights
    valid = (~s.isna()) & (~w.isna()) & (w > 0)
    s = s[valid]
    w = w[valid]
    if len(s) == 0 or np.sum(w) == 0:
        return 0.0
    return float(np.sum(s * w) / np.sum(w))


def svy_pct(series: pd.Series, weights: pd.Series, mask: Optional[pd.Series] = None, decimals: int = 1) -> float:
    """Calculates survey-weighted percentage (0-100%)."""
    return round(weighted_mean(series.astype(float), weights, mask) * 100, decimals)


def svy_mean_val(series: pd.Series, weights: pd.Series, mask: Optional[pd.Series] = None, decimals: int = 2) -> float:
    """Calculates survey-weighted level mean."""
    return round(weighted_mean(series.astype(float), weights, mask), decimals)


class MTFEngine:
    def __init__(self, data_path: str, tools_dir: Optional[str] = None):
        self.data_path = Path(data_path)
        self.tools_dir = Path(tools_dir) if tools_dir else self.data_path.parent.parent / "Tools"

        if not self.data_path.exists():
            # Check for raw survey files to auto-compile
            raw_candidates = [self.data_path.parent, self.data_path.parent / "raw", Path("Data"), Path.cwd() / "Data"]
            raw_found = None
            for c in raw_candidates:
                if c.exists() and (c / "admin_info.dta").exists():
                    raw_found = c
                    break
            if raw_found:
                print(f"[!] Target Master dataset '{self.data_path}' not found.")
                print(f"    Auto-compiling from raw Survey Solutions files in '{raw_found}'...")
                try:
                    from mtf_builder import MTFMasterBuilder
                except ImportError:
                    cur_dir = Path(__file__).resolve().parent
                    if str(cur_dir) not in sys.path:
                        sys.path.insert(0, str(cur_dir))
                    from mtf_builder import MTFMasterBuilder
                builder = MTFMasterBuilder(raw_dir=raw_found)
                builder.build_all()
                self.data_path = builder.export_master(self.data_path)
            else:
                raise FileNotFoundError(f"Master dataset not found at '{self.data_path}', and no raw survey data available to auto-compile.")

        print(f"[*] Ingesting MTF Master dataset: {self.data_path}")
        self.df = pd.read_stata(self.data_path, convert_categoricals=False)
        print(f"    - Loaded {len(self.df):,} household observations across {len(self.df.columns):,} survey variables.")
        self.w = self.df["hh_wt"]
        self.u = self.df["loc_urban_rural"] == 1
        self.r = self.df["loc_urban_rural"] == 2
        self.results: Dict[str, Any] = {}
        self.sheets: Dict[str, pd.DataFrame] = {}

    def _read_calibration_metadata(self, country: Optional[str]) -> Dict[str, Any]:
        """SURVEY_YEAR / CURRENCY_CODE from the country calibration workbook.

        Used only if the workbook's 'Country Name' matches the detected country, so a
        template workbook pre-filled for another country is never applied by mistake.
        """
        out: Dict[str, Any] = {}
        if not country:
            return out
        try:
            import openpyxl
        except ImportError:
            return out
        dirs = [self.tools_dir, self.data_path.parent, self.data_path.parent.parent, Path("config"), Path("Tools"), Path("Data"), Path(".")]
        for d in dirs:
            if not d or not Path(d).exists():
                continue
            for f in list(Path(d).glob("MTF_*_Calibration.xlsx")) + list(Path(d).glob("mtf_calibration*.xlsx")):
                try:
                    wb = openpyxl.load_workbook(f, data_only=True, read_only=True)
                    if "Instructions_&_Metadata" not in wb.sheetnames:
                        continue
                    meta = {}
                    for row in wb["Instructions_&_Metadata"].iter_rows(values_only=True):
                        if row and len(row) >= 2 and row[0] is not None and row[1] is not None:
                            meta[str(row[0]).strip().lower()] = str(row[1]).strip()
                    if meta.get("country name", "").lower() != country.lower():
                        continue
                    yr = re.search(r"(19|20)\d\d", meta.get("survey wave / year", ""))
                    if yr:
                        out["SURVEY_YEAR"] = int(yr.group(0))
                    cur = re.search(r"\(([A-Z]{3})\)", meta.get("national currency name & code", ""))
                    if cur:
                        out["CURRENCY_CODE"] = cur.group(1)
                    if out:
                        return out
                except Exception:
                    continue
        return out

    def set_tok(self, key: str, val: Any):
        """Sets calibrated token key formatted as {{KEY}}."""
        self.results["{{" + key + "}}"] = val

    def compute_all(self) -> Dict[str, Any]:
        """Runs the entire econometric calculation and sheet generation suite."""
        df = self.df
        w = self.w
        u = self.u
        r = self.r

        # Helper masks & dummy vectors
        if "grid_hh" not in df.columns:
            df["grid_hh"] = (df["elec_tech_type"] == 1).astype(int) if "elec_tech_type" in df.columns else 0
        if "solar_hh" not in df.columns:
            df["solar_hh"] = (df["elec_tech_type"].isin([4, 5, 6])).astype(int) if "elec_tech_type" in df.columns else 0
        grid_hh = df["grid_hh"] == 1
        solar_hh = df["solar_hh"] == 1
        grid_col_name = "grid_hh"
        mhh = df["hh_head_gender"] == 1 if "hh_head_gender" in df.columns else pd.Series(True, index=df.index)
        fhh = df["hh_head_gender"] == 2 if "hh_head_gender" in df.columns else pd.Series(False, index=df.index)
        q_col = "hh_exp_quintile" if "hh_exp_quintile" in df.columns else ("quintile" if "quintile" in df.columns else None)

        elec_acc = (df["elc_aggr_tier"] >= 1).astype(float) if "elc_aggr_tier" in df.columns else pd.Series(0.0, index=df.index)
        elc_t45 = (df["elc_aggr_tier"] >= 4).astype(float) if "elc_aggr_tier" in df.columns else pd.Series(0.0, index=df.index)

        mecs_acc = (df["cs_aggr_tier"] >= 1).astype(float) if "cs_aggr_tier" in df.columns else pd.Series(0.0, index=df.index)
        mecs_mod = (df["cs_aggr_tier"] >= 4).astype(float) if "cs_aggr_tier" in df.columns else pd.Series(0.0, index=df.index)
        mecs_trans = df["cs_aggr_tier"].isin([2, 3]).astype(float) if "cs_aggr_tier" in df.columns else pd.Series(0.0, index=df.index)

        mainstove = df["mainstove"] if "mainstove" in df.columns else pd.Series(np.nan, index=df.index)
        if "stove_group_num" in df.columns:   # workbook-driven frame: 1 open fire, 2 trad, 3 ics, 4 gas, 5 electric
            threestone = df["stove_group_num"].isin([1, 2]).astype(float)   # as Stata 07: open fire + traditional
            cleanstove = df["stove_group_num"].isin([4, 5, 6, 7, 8]).astype(float)
        else:
            threestone = mainstove.isin([1, 2]).astype(float)
            cleanstove = mainstove.isin([4, 5, 6, 7, 8]).astype(float)

        # =====================================================================
        # SHEET 1: Electricity_Tiers
        # =====================================================================
        s1_rows = []
        if "elc_aggr_tier" in df.columns:
            for t in range(6):
                cond = (df["elc_aggr_tier"] == t).astype(float)
                nat = svy_pct(cond, w)
                urb = svy_pct(cond, w, u)
                rur = svy_pct(cond, w, r)
                s1_rows.append({"Electricity Tier": f"Tier {t}", "National (%)": nat, "Urban (%)": urb, "Rural (%)": rur})
                self.set_tok(f"ELEC_T{t}_NAT", nat)
                self.set_tok(f"ELEC_T{t}_URB", urb)
                self.set_tok(f"ELEC_T{t}_RUR", rur)
                self.set_tok(f"ELEC_T{t}_N", nat)
                self.set_tok(f"ELEC_T{t}_U", urb)
                self.set_tok(f"ELEC_T{t}_R", rur)

        for name, var, tok in [
            ("Access (Tier 1+)", elec_acc, "ELEC_ACC"),
            ("High Access (Tier 4+)", elc_t45, "ELEC_T45"),
            ("Grid Connected", grid_hh.astype(float), "GRID_ACC"),
            ("Off-grid Solar", solar_hh.astype(float), "SOLAR_ACC")
        ]:
            nat = svy_pct(var, w)
            urb = svy_pct(var, w, u)
            rur = svy_pct(var, w, r)
            s1_rows.append({"Electricity Tier": name, "National (%)": nat, "Urban (%)": urb, "Rural (%)": rur})
            self.set_tok(f"{tok}_NAT", nat)
            self.set_tok(f"{tok}_URB", urb)
            self.set_tok(f"{tok}_RUR", rur)
        self.sheets["Electricity_Tiers"] = pd.DataFrame(s1_rows)

        # =====================================================================
        # SHEET 2: Cooking_Tiers
        # =====================================================================
        s2_rows = []
        if "cs_aggr_tier" in df.columns:
            for t in range(6):
                cond = (df["cs_aggr_tier"] == t).astype(float)
                nat = svy_pct(cond, w)
                urb = svy_pct(cond, w, u)
                rur = svy_pct(cond, w, r)
                s2_rows.append({"Cooking MECS Tier": f"Tier {t}", "National (%)": nat, "Urban (%)": urb, "Rural (%)": rur})
                self.set_tok(f"COOK_T{t}_NAT", nat)
                self.set_tok(f"COOK_T{t}_URB", urb)
                self.set_tok(f"COOK_T{t}_RUR", rur)

        # Preserve background token for backward compatibility
        self.set_tok("MECS_TIER1_ACC_NAT", svy_pct(mecs_acc, w))
        self.set_tok("MECS_TIER1_ACC_URB", svy_pct(mecs_acc, w, u))
        self.set_tok("MECS_TIER1_ACC_RUR", svy_pct(mecs_acc, w, r))

        for name, var, tok in [
            ("MECS Modern (Tier 4–5)", mecs_mod, "MECS_MOD"),
            ("MECS Transitional (Tier 2–3)", mecs_trans, "TRANS_COOK"),
            ("Three-stone / Open Fire", threestone, "THREESTONE"),
            ("Clean Fuel Stove (LPG/Elec)", cleanstove, "CLEAN_STOVE")
        ]:
            nat = svy_pct(var, w)
            urb = svy_pct(var, w, u)
            rur = svy_pct(var, w, r)
            s2_rows.append({"Cooking MECS Tier": name, "National (%)": nat, "Urban (%)": urb, "Rural (%)": rur})
            self.set_tok(f"{tok}_NAT", nat)
            self.set_tok(f"{tok}_URB", urb)
            self.set_tok(f"{tok}_RUR", rur)
            if tok == "MECS_MOD":
                # Stata convention: MECS_ACC and COOK_MECS refer to Modern Clean Cooking (Tier 4+)
                self.set_tok("MECS_ACC_NAT", nat)
                self.set_tok("MECS_ACC_URB", urb)
                self.set_tok("MECS_ACC_RUR", rur)
                self.set_tok("COOK_MECS_NAT", nat)
                self.set_tok("COOK_MECS_URB", urb)
                self.set_tok("COOK_MECS_RUR", rur)
        self.sheets["Cooking_Tiers"] = pd.DataFrame(s2_rows)

        # =====================================================================
        # SHEET 3: Disagg_UrbanRural (24 Indicators x 7 Partitions)
        # =====================================================================
        s3_vars = [
            "elec_access", "mecs_access", "mecs_modern", "mecs_trans",
            "grid_hh", "solar_hh", "elc_t45", "threestone_hh", "cleanstove_hh",
            "elc_cap_tier", "elc_avbl_tier", "elc_rel_tier_adj", "elc_qual_tier_adj",
            "elc_affrd_tier", "elc_leg_tier_adj", "elc_sft_tier", "elc_aggr_tier",
            "cs_exp_tier", "cs_efcy_tier", "cs_conv_tier", "cs_sfty_tier", "cs_affd_tier", "cs_avbl_tier", "cs_aggr_tier"
        ]
        s3_rows = []
        for v in s3_vars:
            if v in df.columns: series = df[v].astype(float)
            elif v == "elec_access": series = elec_acc
            elif v == "mecs_access": series = mecs_acc
            elif v == "mecs_modern": series = mecs_mod
            elif v == "mecs_trans": series = mecs_trans
            elif v == "grid_hh": series = grid_hh.astype(float)
            elif v == "solar_hh": series = solar_hh.astype(float)
            elif v == "elc_t45": series = elc_t45
            elif v == "threestone_hh": series = threestone
            elif v == "cleanstove_hh": series = cleanstove
            else: continue

            s3_rows.append({
                "Indicator": v,
                "National": svy_mean_val(series, w, decimals=6),
                "Urban": svy_mean_val(series, w, u, decimals=6),
                "Rural": svy_mean_val(series, w, r, decimals=6),
                "Grid Urban": svy_mean_val(series, w, grid_hh & u, decimals=6),
                "Grid Rural": svy_mean_val(series, w, grid_hh & r, decimals=6),
                "Off-Grid Urban": svy_mean_val(series, w, solar_hh & u, decimals=6),
                "Off-Grid Rural": svy_mean_val(series, w, solar_hh & r, decimals=6)
            })
        self.sheets["Disagg_UrbanRural"] = pd.DataFrame(s3_rows)

        # =====================================================================
        # SHEET 4: Disagg_Quintile (16 Indicators x Q1-Q5)
        # =====================================================================
        s4_vars = [
            "elec_access", "mecs_access", "mecs_modern", "elc_aggr_tier", "cs_aggr_tier",
            "grid_hh", "solar_hh", "threestone_hh", "cleanstove_hh", "elc_t45",
            "elc_cap_tier", "elc_avbl_tier", "elc_affrd_tier", "cs_exp_tier", "cs_conv_tier", "cs_affd_tier"
        ]
        s4_rows = []
        if q_col:
            for v in s4_vars:
                if v in df.columns: series = df[v].astype(float)
                elif v == "elec_access": series = elec_acc
                elif v == "mecs_access": series = mecs_acc
                elif v == "mecs_modern": series = mecs_mod
                elif v == "grid_hh": series = grid_hh.astype(float)
                elif v == "solar_hh": series = solar_hh.astype(float)
                elif v == "elc_t45": series = elc_t45
                elif v == "threestone_hh": series = threestone
                elif v == "cleanstove_hh": series = cleanstove
                else: continue

                row = {"Indicator": v}
                for q in range(1, 6):
                    val = svy_mean_val(series, w, df[q_col] == q, decimals=6)
                    col_name = "Q1 Poorest" if q == 1 else ("Q5 Richest" if q == 5 else f"Q{q}")
                    row[col_name] = val
                    if v == "elec_access":
                        self.set_tok(f"Q{q}_ELEC_ACC", round(val * 100, 1))
                    elif v == "mecs_modern":
                        self.set_tok(f"Q{q}_MECS_ACC", round(val * 100, 1))
                s4_rows.append(row)
        self.sheets["Disagg_Quintile"] = pd.DataFrame(s4_rows)

        # =====================================================================
        # SHEET 5: Disagg_Gender (16 Indicators x MHH/FHH)
        # =====================================================================
        s5_rows = []
        for v in s4_vars:
            if v in df.columns: series = df[v].astype(float)
            elif v == "elec_access": series = elec_acc
            elif v == "mecs_access": series = mecs_acc
            elif v == "mecs_modern": series = mecs_mod
            elif v == "grid_hh": series = grid_hh.astype(float)
            elif v == "solar_hh": series = solar_hh.astype(float)
            elif v == "elc_t45": series = elc_t45
            elif v == "threestone_hh": series = threestone
            elif v == "cleanstove_hh": series = cleanstove
            else: continue

            m_val = svy_mean_val(series, w, mhh, decimals=6)
            f_val = svy_mean_val(series, w, fhh, decimals=6)
            s5_rows.append({
                "Indicator": v,
                "Male HH Head (MHH)": m_val,
                "Female HH Head (FHH)": f_val
            })
            if v == "elec_access":
                self.set_tok("MHH_ELEC_ACC", round(m_val * 100, 1))
                self.set_tok("FHH_ELEC_ACC", round(f_val * 100, 1))
            elif v == "mecs_modern":
                self.set_tok("MHH_MECS_ACC", round(m_val * 100, 1))
                self.set_tok("FHH_MECS_ACC", round(f_val * 100, 1))
            elif v == "elc_t45":
                self.set_tok("MHH_ELEC_T45", round(m_val * 100, 1))
                self.set_tok("FHH_ELEC_T45", round(f_val * 100, 1))
        self.sheets["Disagg_Gender"] = pd.DataFrame(s5_rows)

        # =====================================================================
        # SHEET 6: Grid_Barriers_WTP
        # =====================================================================
        s6_vars = [
            "barrier_cost", "barrier_dist", "barrier_tariff", "barrier_landlord", "barrier_unrel", "barrier_admin",
            "under_the_grid", "under_grid_unconnected", "grid_uptake",
            "wtp_grid_upfront", "wtp_grid_3m", "wtp_grid_6m", "wtp_grid_12m", "wtp_grid_waived", "wtp_grid_never", "refuse_wiring_cost"
        ]
        s6_rows = []
        for v in s6_vars:
            if v == "grid_uptake":
                utg = (df["ea_grid_present"] == 1) if "ea_grid_present" in df.columns else (df.groupby("psu_id")["grid_hh"].transform("max") == 1 if "psu_id" in df.columns else None)
                if utg is None and "under_the_grid" in df.columns:
                    utg = df["under_the_grid"] == 1
                if utg is None:
                    # No PSU / grid-presence information in the data: grid uptake
                    # cannot be computed. Skip it (no token written) rather than crash.
                    print("    [!] grid_uptake skipped: no ea_grid_present, psu_id or under_the_grid column.")
                    continue
                series = grid_hh.astype(float)
                nat = svy_pct(series, w, utg)
                urb = svy_pct(series, w, utg & u)
                rur = svy_pct(series, w, utg & r)
                s6_rows.append({"Metric": v, "National (%)": nat, "Urban (%)": urb, "Rural (%)": rur})
                self.set_tok("GRID_UPTAKE_NAT", nat)
                self.set_tok("GRID_UPTAKE_URB", urb)
                self.set_tok("GRID_UPTAKE_RUR", rur)
                self.set_tok("DEFICIT_RATE_NAT", round(100.0 - nat, 1))
                self.set_tok("DEFICIT_RATE_URB", round(100.0 - urb, 1))
                self.set_tok("DEFICIT_RATE_RUR", round(100.0 - rur, 1))
                continue
            elif v == "under_the_grid":
                if "ea_grid_present" in df.columns: series = (df["ea_grid_present"] == 1).astype(float)
                elif "under_the_grid" in df.columns: series = df["under_the_grid"].astype(float)
                elif "psu_id" in df.columns: series = (df.groupby("psu_id")[grid_col_name].transform("max") == 1).astype(float)
                else: continue
            elif v == "under_grid_unconnected":
                if "under_grid_unconnected" in df.columns:
                    series = df["under_grid_unconnected"].astype(float)
                else:
                    utg = (df["ea_grid_present"] == 1) if "ea_grid_present" in df.columns else (df.groupby("psu_id")[grid_col_name].transform("max") == 1 if "psu_id" in df.columns else None)
                    series = (utg & (~grid_hh)).astype(float) if utg is not None else pd.Series(0.0, index=df.index)
            elif v in df.columns:
                series = df[v].astype(float)
            else:
                continue

            nat = svy_pct(series, w)
            urb = svy_pct(series, w, u)
            rur = svy_pct(series, w, r)
            s6_rows.append({"Metric": v, "National (%)": nat, "Urban (%)": urb, "Rural (%)": rur})
            self.set_tok(f"{v.upper()}_NAT", nat)
            self.set_tok(f"{v.upper()}_URB", urb)
            self.set_tok(f"{v.upper()}_RUR", rur)

        for v in ["grid_years", "grid_wait_days", "grid_monthly_spend"]:
            if v in df.columns:
                series = df[v].astype(float)
                nat = svy_mean_val(series, w, grid_hh, decimals=2)
                urb = svy_mean_val(series, w, grid_hh & u, decimals=2)
                rur = svy_mean_val(series, w, grid_hh & r, decimals=2)
                s6_rows.append({"Metric": v, "National (%)": nat, "Urban (%)": urb, "Rural (%)": rur})
                self.set_tok(f"{v.upper()}_NAT", nat)
                self.set_tok(f"{v.upper()}_URB", urb)
                self.set_tok(f"{v.upper()}_RUR", rur)

        # Grid WTP by Randomized Price Point
        for p in ["14", "29", "43", "57", "71", "100"]:
            for t in ["upfront", "3m", "6m", "12m", "waived", "never"]:
                v = f"wtp_grid_p{p}_{t}"
                if v in df.columns:
                    series = df[v].astype(float)
                    nat = svy_pct(series, w)
                    urb = svy_pct(series, w, u)
                    rur = svy_pct(series, w, r)
                    s6_rows.append({"Metric": v, "National (%)": nat, "Urban (%)": urb, "Rural (%)": rur})
                    self.set_tok(f"{v.upper()}_NAT", nat)
                    self.set_tok(f"{v.upper()}_URB", urb)
                    self.set_tok(f"{v.upper()}_RUR", rur)

        self.sheets["Grid_Barriers_WTP"] = pd.DataFrame(s6_rows)

        # =====================================================================
        # SHEET 7: Solar_WTP_Issues
        # =====================================================================
        s7_vars = [
            "wtp_solar_upfront", "wtp_solar_6m", "wtp_solar_12m", "wtp_solar_24m", "wtp_solar_never", "refuse_solar_cost", "srf_aware",
            "wtp_cook_upfront", "wtp_cook_3m", "wtp_cook_6m", "wtp_cook_12m", "wtp_cook_never", "refuse_cook_cost",
            "grid_backup_candle", "grid_backup_torch", "grid_backup_solar", "grid_backup_none"
        ]
        s7_rows = []
        for v in s7_vars:
            if v in df.columns:
                series = df[v].astype(float)
                nat = svy_pct(series, w)
                urb = svy_pct(series, w, u)
                rur = svy_pct(series, w, r)
                s7_rows.append({"Metric": v, "National (%)": nat, "Urban (%)": urb, "Rural (%)": rur})
                self.set_tok(f"{v.upper()}_NAT", nat)
                self.set_tok(f"{v.upper()}_URB", urb)
                self.set_tok(f"{v.upper()}_RUR", rur)

        # Solar WTP by System Tier and Subsidy Level
        for s in ["t1", "t2", "pooled"]:
            for p in ["33", "66", "100"]:
                for t in ["upfront", "6m", "12m", "24m", "never"]:
                    v = f"wtp_solar_{s}_p{p}_{t}"
                    if v in df.columns:
                        series = df[v].astype(float)
                        nat = svy_pct(series, w)
                        urb = svy_pct(series, w, u)
                        rur = svy_pct(series, w, r)
                        s7_rows.append({"Metric": v, "National (%)": nat, "Urban (%)": urb, "Rural (%)": rur})
                        self.set_tok(f"{v.upper()}_NAT", nat)
                        self.set_tok(f"{v.upper()}_URB", urb)
                        self.set_tok(f"{v.upper()}_RUR", rur)

        self.sheets["Solar_WTP_Issues"] = pd.DataFrame(s7_rows)

        # =====================================================================
        # SHEET 8: Appliances_Use
        # =====================================================================
        # Section 1: Broad Load Level Tiers
        s8_vars = [
            ("is_verylow", "is_verylow (Very Low Load Tier 1)"),
            ("is_low", "is_low (Low Load Tier 2)"),
            ("is_med", "is_med (Medium Load Tier 3)"),
            ("is_high", "is_high (High Load Tier 4)"),
            ("is_veryhigh", "is_veryhigh (Very High Load Tier 5)"),
            ("has_lights", "has_lights (All Lighting)"),
            ("has_charger", "has_charger (Phone Chargers)"),
            ("has_radio", "has_radio (Radio / Sound Systems)"),
            ("has_tv", "has_tv (Television)"),
            ("has_fridge", "has_fridge (Refrigerators & Freezers)"),
            ("has_iron", "has_iron (Electric Iron)"),
            ("has_fan", "has_fan (Electric Fan)"),
            ("has_micro", "has_micro (Microwave Oven)"),
            ("has_wash", "has_wash (Washing Machine)"),
            ("has_ac", "has_ac (Air Conditioner)"),
            ("has_geyser", "has_geyser (Water Heaters)")
        ]
        s8_rows = []
        for v, label in s8_vars:
            if v in df.columns:
                series = df[v].astype(float)
                nat = svy_pct(series, w)
                urb = svy_pct(series, w, u)
                rur = svy_pct(series, w, r)
                grid_pct = svy_pct(series, w, grid_hh)
                solar_pct = svy_pct(series, w, solar_hh)
                s8_rows.append({
                    "Appliance / Load Tier": label,
                    "National (%)": nat, "Urban (%)": urb, "Rural (%)": rur,
                    "Grid HH (%)": grid_pct, "Off-grid Solar (%)": solar_pct
                })
                self.set_tok(f"{v.upper()}_NAT", nat)
                self.set_tok(f"{v.upper()}_URB", urb)
                self.set_tok(f"{v.upper()}_RUR", rur)
                self.set_tok(f"{v.upper()}_GRID", grid_pct)
                self.set_tok(f"{v.upper()}_SOLAR", solar_pct)

        # Section 2: Individual Appliance Ownership (All 42 individual appliances)
        appliance_names = {
            1: "Incandescent Light Bulb",
            2: "Fluorescent Tube",
            3: "Compact Fluorescent Light (CFL) Bulb",
            4: "LED Light Bulb",
            5: "Torch / Flashlight / Lantern (dry-cell)",
            6: "Radio / CD / Sound System (dry-cell)",
            7: "Radio / CD / Sound System (non dry-cell)",
            8: "VCD / DVD Player",
            9: "Fan",
            10: "Refrigerator",
            11: "Microwave Oven",
            12: "Non-Electric Iron (charcoal)",
            13: "Electric Iron",
            14: "Hair Dryer",
            15: "Electric Food Processor / Blender",
            16: "Rice Cooker",
            17: "Freezer",
            18: "Washing Machine",
            19: "Non-Electric Sewing Machine",
            20: "Electric Sewing Machine",
            21: "Indoor Air Cooler",
            22: "Air Conditioner (AC)",
            23: "Electric Space Heater",
            24: "Electric Water Heater (non solar)",
            25: "Solar-based Water Heater",
            26: "Computer / Laptop",
            27: "Electric Hot Water Pot / Kettle",
            28: "Smartphone Charger",
            29: "Typical Mobile Phone Charger",
            30: "Black & White TV",
            31: "Typical Color TV",
            32: "Flat Screen Color TV",
            33: "Internet Modem / Router",
            34: "Electric Mill",
            35: "Electric Water Pump (non solar)",
            36: "Solar-based Water Pump",
            37: "Solar Fan",
            38: "Solar Refrigerator",
            39: "Solar Speaker / Sound System",
            40: "Solar Light Bulb",
            41: "Solar Inverter",
            42: "Solar TV"
        }
        for aid, aname in appliance_names.items():
            v = f"app_own_{aid}"
            if v in df.columns:
                series = df[v].astype(float)
                nat = svy_pct(series, w)
                urb = svy_pct(series, w, u)
                rur = svy_pct(series, w, r)
                grid_pct = svy_pct(series, w, grid_hh)
                solar_pct = svy_pct(series, w, solar_hh)
                s8_rows.append({
                    "Appliance / Load Tier": f"{v}: {aname}",
                    "National (%)": nat, "Urban (%)": urb, "Rural (%)": rur,
                    "Grid HH (%)": grid_pct, "Off-grid Solar (%)": solar_pct
                })
                self.set_tok(f"APP_OWN_{aid}_NAT", nat)
                self.set_tok(f"APP_OWN_{aid}_URB", urb)
                self.set_tok(f"APP_OWN_{aid}_RUR", rur)
                self.set_tok(f"APP_OWN_{aid}_GRID", grid_pct)
                self.set_tok(f"APP_OWN_{aid}_SOLAR", solar_pct)

        self.sheets["Appliances_Use"] = pd.DataFrame(s8_rows)

        # =====================================================================
        # SHEET 9: Regional_Disagg
        # =====================================================================
        reg_col = "SEC_A_Q01" if "SEC_A_Q01" in df.columns else ("region" if "region" in df.columns else None)
        s9_rows = []
        # Region names come from the dataset's own Stata value labels (no country-specific
        # list is hard-coded). Without labels, a neutral "Region <code>" name is used.
        reg_names = {}
        if reg_col and self.data_path.suffix.lower() == ".dta":
            try:
                lab_df = pd.read_stata(self.data_path, columns=[reg_col], convert_categoricals=True)
                if isinstance(lab_df[reg_col].dtype, pd.CategoricalDtype):
                    pairs = pd.DataFrame({"c": df[reg_col], "l": lab_df[reg_col].astype(str)}).drop_duplicates()
                    reg_names = {c: l for c, l in zip(pairs["c"], pairs["l"]) if pd.notna(c) and l not in ("nan", "None")}
            except Exception as lab_err:
                print(f"    [!] Could not read region value labels ({lab_err}); using 'Region <code>'.")
        if reg_col:
            n_regions = 0
            for r_code in sorted(df[reg_col].dropna().unique()):
                r_name = reg_names.get(r_code) or f"Region {int(r_code) if float(r_code).is_integer() else r_code}"
                r_mask = df[reg_col] == r_code
                if r_mask.sum() == 0: continue
                n_regions += 1
                e_rate = svy_pct(elec_acc, w, r_mask)
                g_rate = svy_pct(grid_hh.astype(float), w, r_mask)
                s_rate = svy_pct(solar_hh.astype(float), w, r_mask)
                t_rate = svy_pct(elc_t45, w, r_mask)
                m_rate = svy_pct(mecs_mod, w, r_mask)

                s9_rows.append({
                    "Region": r_name,
                    "Electricity Access (%)": e_rate,
                    "Electricity Access [95% CI]": f"{e_rate:.1f}%",
                    "Grid Access (%)": g_rate,
                    "Grid Access [95% CI]": f"{g_rate:.1f}%",
                    "Off-grid Solar (%)": s_rate,
                    "Off-grid Solar [95% CI]": f"{s_rate:.1f}%",
                    "High Access Tier 4-5 (%)": t_rate,
                    "High Access Tier 4-5 [95% CI]": f"{t_rate:.1f}%",
                    "MECS Access (%)": m_rate,
                    "MECS Access [95% CI]": f"{m_rate:.1f}%"
                })
                import unicodedata
                _ascii = unicodedata.normalize("NFKD", r_name).encode("ascii", "ignore").decode()
                r_tag = re.sub(r"[^A-Z0-9]+", "_", _ascii.upper()).strip("_")
                self.set_tok(f"REG_{r_tag}_ELEC", e_rate)
                self.set_tok(f"REG_{r_tag}_GRID", g_rate)
                self.set_tok(f"REG_{r_tag}_SOLAR", s_rate)
                self.set_tok(f"REG_{r_tag}_T45", t_rate)
                self.set_tok(f"REG_{r_tag}_MECS", m_rate)
        self.sheets["Regional_Disagg"] = pd.DataFrame(s9_rows)
        if reg_col and s9_rows:
            self.set_tok("ADMIN1_COUNT", n_regions)

        # =====================================================================
        # SHEET 10: Gender_Profiles
        # =====================================================================
        s10_rows = []
        if "hh_head_age" in df.columns:
            m_age = svy_mean_val(df["hh_head_age"], w, mhh, decimals=1)
            f_age = svy_mean_val(df["hh_head_age"], w, fhh, decimals=1)
            s10_rows.append({"Indicator": "Mean Age of Head", "Male HH Head (MHH)": m_age, "Female HH Head (FHH)": f_age})
            self.set_tok("HEAD_AGE_MHH", m_age)
            self.set_tok("HEAD_AGE_FHH", f_age)

        g_vars = [
            "head_educ_none", "head_educ_prim", "head_educ_sec", "head_educ_high",
            "head_marital_single", "head_marital_married", "head_marital_widow", "head_marital_divsep",
            "credit_access", "wtp_grid_upfront", "wtp_grid_12m", "wtp_solar_upfront", "wtp_solar_12m"
        ]
        for v in g_vars:
            if v in df.columns:
                series = df[v].astype(float)
                m_val = svy_pct(series, w, mhh)
                f_val = svy_pct(series, w, fhh)
                s10_rows.append({"Indicator": v, "Male HH Head (MHH)": m_val, "Female HH Head (FHH)": f_val})
                self.set_tok(f"{v.upper()}_MHH", m_val)
                self.set_tok(f"{v.upper()}_FHH", f_val)

        for col, label in [("cook_dec_female", "Cookstove Decision: Female"), ("cook_dec_male", "Cookstove Decision: Male"), ("cook_dec_joint", "Cookstove Decision: Joint")]:
            if col in df.columns:
                val = svy_pct(df[col], w)
                s10_rows.append({"Indicator": label, "Male HH Head (MHH)": val, "Female HH Head (FHH)": val})
                self.set_tok(f"{col.upper()}_NAT", val)
        self.sheets["Gender_Profiles"] = pd.DataFrame(s10_rows)

        # Country Metadata Tokens
        detected_cname = None
        calib_search = [self.data_path.parent, self.data_path.parent.parent, Path("config"), Path("Tools"), Path(".")]
        for s_dir in calib_search:
            if not (s_dir and s_dir.exists()):
                continue
            for cal_f in list(s_dir.glob("MTF_*_Calibration.xlsx")) + list(s_dir.glob("mtf_calibration*.xlsx")):
                if any(t in cal_f.name.lower() for t in ("standard", "template")):
                    continue  # generic workbooks are pre-filled for another country
                m = re.match(r"MTF_(.+)_Calibration\.xlsx", cal_f.name)
                if m and m.group(1).lower() not in ["standard", "template"]:
                    detected_cname = m.group(1).replace("_", " ").title()
                    break
                try:
                    import openpyxl
                    wb = openpyxl.load_workbook(cal_f, data_only=True, read_only=True)
                    if "Instructions_&_Metadata" in wb.sheetnames:
                        ws = wb["Instructions_&_Metadata"]
                        for row in ws.iter_rows(values_only=True):
                            if row and len(row) >= 2:
                                k = str(row[0]).strip().lower()
                                v = str(row[1]).strip() if row[1] is not None else ""
                                if k == "country name" and v and not v.startswith("{{"):
                                    detected_cname = v
                                    break
                except Exception:
                    pass
            if detected_cname:
                break
        if not detected_cname:
            if "country_name" in df.columns:
                detected_cname = str(df["country_name"].iloc[0]).strip().title()
            elif "country" in df.columns:
                detected_cname = str(df["country"].iloc[0]).strip().title()
            else:
                detected_cname = None  # never assume a country: caller must pass --country

        if detected_cname:
            self.set_tok("COUNTRY_NAME", detected_cname)
            self.set_tok("COUNTRY", detected_cname)
        else:
            print("    [!] Country could not be detected from the calibration workbook or the data; "
                  "COUNTRY_NAME is NOT set (pass --country to inject_report.py).")

        # ─── SURVEY DESIGN & METADATA TOKENS (all computed from the data / calibration) ──
        self.set_tok("SAMPLE_SIZE", int(len(df)))
        if "hh_head_gender" in df.columns:
            self.set_tok("MHH_SHARE", svy_pct(mhh.astype(float), w))
            self.set_tok("FHH_SHARE", svy_pct(fhh.astype(float), w))
        if "strata_id" in df.columns:
            self.set_tok("STRATA_COUNT", int(df["strata_id"].nunique()))
        for meta_k, meta_v in self._read_calibration_metadata(detected_cname).items():
            self.set_tok(meta_k, meta_v)

        # ─── COMPREHENSIVE STOVE TYPOLOGY TOKENS ─────────────────────────────────
        stype_col = None
        for c_cand in ["mainstove", "SEC_G_Q05", "clean_stove"]:
            if c_cand in df.columns:
                stype_col = c_cand
                break

        if "stove_group_num" in df.columns:
            mstove = df["stove_group_num"]   # workbook stove_group frame (same numbering the numeric branch expects)
        elif "mainstove" in df.columns:
            mstove = df["mainstove"]
            # Handle categorical or numeric
            if isinstance(mstove.dtype, pd.CategoricalDtype) or mstove.dtype == object:
                s3_cond = mstove.astype(str).str.contains("3-Stone|Open Fire", case=False, na=False).astype(float)
                trad_cond = mstove.astype(str).str.contains("Traditional|Local", case=False, na=False).astype(float)
                ics_cond = mstove.astype(str).str.contains("Biomass|ICS", case=False, na=False).astype(float)
                lpg_cond = mstove.astype(str).str.contains("LPG|Gas", case=False, na=False).astype(float)
                elec_cond = mstove.astype(str).str.contains("Electric", case=False, na=False).astype(float)
            else:
                s3_cond = (mstove == 1).astype(float)
                trad_cond = (mstove == 2).astype(float)
                ics_cond = (mstove == 3).astype(float)
                lpg_cond = (mstove == 4).astype(float)
                elec_cond = (mstove == 5).astype(float)

            if isinstance(mstove.dtype, pd.CategoricalDtype) or mstove.dtype == object:
                clean_cond = lpg_cond + elec_cond
            else:   # as Stata 07: clean = LPG, solar cooker, biogas, biofuel (electric reported separately)
                clean_cond = mstove.isin([4, 6, 7, 8]).astype(float)
            for s_name, cond_s in [
                ("STOVE_3STONE", s3_cond), ("STOVE_TRAD", trad_cond),
                ("STOVE_ICS", ics_cond), ("STOVE_CLEAN", clean_cond), ("STOVE_ELEC", elec_cond)
            ]:
                self.set_tok(f"{s_name}_N", svy_pct(cond_s, w))
                self.set_tok(f"{s_name}_U", svy_pct(cond_s, w, u))
                self.set_tok(f"{s_name}_R", svy_pct(cond_s, w, r))
                self.set_tok(f"{s_name}_NAT", svy_pct(cond_s, w))
                self.set_tok(f"{s_name}_URB", svy_pct(cond_s, w, u))
                self.set_tok(f"{s_name}_RUR", svy_pct(cond_s, w, r))
            if not (isinstance(mstove.dtype, pd.CategoricalDtype) or mstove.dtype == object):
                _all = mstove.isin([4, 5, 6, 7, 8]).astype(float)   # clean fuel incl. electric (Stata STOVE_CLEAN_ALL)
                for _sfx, _m in [("N", None), ("U", u), ("R", r)]:
                    self.set_tok(f"STOVE_CLEAN_ALL_{_sfx}", svy_pct(_all, w, _m) if _m is not None else svy_pct(_all, w))
        elif "clean_stove" in df.columns and "trad_stove" in df.columns:
            cl = df["clean_stove"].astype(float)
            tr = df["trad_stove"].astype(float)
            self.set_tok("STOVE_CLEAN_N", svy_pct(cl, w))
            self.set_tok("STOVE_CLEAN_U", svy_pct(cl, w, u))
            self.set_tok("STOVE_CLEAN_R", svy_pct(cl, w, r))
            self.set_tok("STOVE_TRAD_N", svy_pct(tr, w))
            self.set_tok("STOVE_TRAD_U", svy_pct(tr, w, u))
            self.set_tok("STOVE_TRAD_R", svy_pct(tr, w, r))
            self.set_tok("STOVE_3STONE_N", svy_pct(tr, w))
            self.set_tok("STOVE_3STONE_U", svy_pct(tr, w, u))
            self.set_tok("STOVE_3STONE_R", svy_pct(tr, w, r))
            self.set_tok("STOVE_ICS_N", 0.0)
            self.set_tok("STOVE_ICS_U", 0.0)
            self.set_tok("STOVE_ICS_R", 0.0)
            self.set_tok("STOVE_ELEC_N", 0.0)
            self.set_tok("STOVE_ELEC_U", 0.0)
            self.set_tok("STOVE_ELEC_R", 0.0)

        # ─── GRID MONTHLY EXPENDITURES ──────────────────────────────────────────
        spend_col = "grid_exp_m" if "grid_exp_m" in df.columns else ("elec_exp_m" if "elec_exp_m" in df.columns else None)
        if spend_col:
            g_mask = grid_hh & (df[spend_col] > 0)
            if g_mask.sum() > 0:
                self.set_tok("GRID_MONTHLY_SPEND_NAT", svy_mean_val(df[spend_col], w, g_mask, decimals=1))
                self.set_tok("GRID_MONTHLY_SPEND_URB", svy_mean_val(df[spend_col], w, g_mask & u, decimals=1))
                self.set_tok("GRID_MONTHLY_SPEND_RUR", svy_mean_val(df[spend_col], w, g_mask & r, decimals=1))
                self.set_tok("GRID_MONTHLY_SPEND_MEDIAN", round(float(df.loc[g_mask, spend_col].median()), 1))
            else:
                self.set_tok("GRID_MONTHLY_SPEND_NAT", "—")
                self.set_tok("GRID_MONTHLY_SPEND_URB", "—")
                self.set_tok("GRID_MONTHLY_SPEND_RUR", "—")
                self.set_tok("GRID_MONTHLY_SPEND_MEDIAN", "—")

        # ─── POWER OUTAGES BREAKDOWN ───────────────────────────────────────────
        outage_col = "SEC_C_Q29" if "SEC_C_Q29" in df.columns else ("dis_frq" if "dis_frq" in df.columns else None)   # grid-household outage count, as Stata 06
        if outage_col:
            q_out = df[outage_col].replace({888: np.nan, 111: 0.0})
            g_conn = grid_hh & q_out.notna()
            if g_conn.sum() > 0:
                self.set_tok("OUTAGES_LT3_WK", svy_pct((q_out < 3).astype(float), w, g_conn))
                self.set_tok("OUTAGES_3TO14_WK", svy_pct((q_out.between(3, 14)).astype(float), w, g_conn))
                self.set_tok("OUTAGES_GT14_WK", svy_pct((q_out > 14).astype(float), w, g_conn))

        # ─── CREDIT ACCESS & MARITAL STATUS BY GENDER ─────────────────────────
        if "credit_access" in df.columns:
            c_ser = df["credit_access"].astype(float)
        elif any(str(c).startswith("SEC_B_Q16__") for c in df.columns):
            # Legacy fallback (no credit_access column in the master): sources 1-5 only; the exclusion code is set in config, never assumed here.
            _src = [c for c in df.columns if str(c).split("__")[-1] in {"1", "2", "3", "4", "5"} and str(c).startswith("SEC_B_Q16__")]
            c_ser = (df[_src] == 1).any(axis=1).astype(float)
        else:
            c_ser = None

        if c_ser is not None:
            self.set_tok("CREDIT_ACCESS_NAT", svy_pct(c_ser, w))
            self.set_tok("CREDIT_ACCESS_MHH", svy_pct(c_ser, w, mhh))
            self.set_tok("CREDIT_ACCESS_FHH", svy_pct(c_ser, w, fhh))

        # Additional analytical indicators (Matching 07_export.do)
        if "women_fuel_min_day" in df.columns:
            self.set_tok("WOMEN_FUEL_TIME", svy_mean_val(df["women_fuel_min_day"], w, decimals=1))
        elif "women_fuel_hr_yr_hh" in df.columns:
            self.set_tok("WOMEN_FUEL_TIME", svy_mean_val(df["women_fuel_hr_yr_hh"] / 52 / 7 * 60, w, decimals=1))

        if "men_fuel_min_day" in df.columns:
            self.set_tok("MEN_FUEL_TIME", svy_mean_val(df["men_fuel_min_day"], w, decimals=1))
        elif "men_fuel_hr_yr_hh" in df.columns:
            self.set_tok("MEN_FUEL_TIME", svy_mean_val(df["men_fuel_hr_yr_hh"] / 52 / 7 * 60, w, decimals=1))

        if "women_fuel_days_yr" in df.columns:
            self.set_tok("WOMEN_FUEL_WORKDAYS", svy_mean_val(df["women_fuel_days_yr"], w, decimals=1))
        elif "women_fuel_hr_yr_hh" in df.columns:
            self.set_tok("WOMEN_FUEL_WORKDAYS", svy_mean_val(df["women_fuel_hr_yr_hh"] / 8, w, decimals=1))

        if "cooktime_female" in df.columns:
            self.set_tok("WOMEN_COOK_TIME", svy_mean_val(df["cooktime_female"], w, decimals=1))
        if "cooktime_male" in df.columns:
            self.set_tok("MEN_COOK_TIME", svy_mean_val(df["cooktime_male"], w, decimals=1))

        # Grid-household attribute deficits (Stata 06: deficit_<attr> = elc_<attr>_tier < 4 for grid HHs)
        if "elec_tech_type" in df.columns:
            for _a in ["avbl", "rel", "qual", "affrd", "leg", "sft"]:   # capacity is assumed Tier 5 for grid HHs (not measured): no deficit_cap
                _c = f"elc_{_a}_tier"
                if f"deficit_{_a}" not in df.columns and _c in df.columns:
                    df[f"deficit_{_a}"] = np.where(df["elec_tech_type"] == 1, (df[_c] < 4).astype(float), np.nan)

        if "stacking_dilution" in df.columns:
            dil = df["stacking_dilution"].astype(float)
            if "cs_exp_tier" in df.columns:   # as Stata 06: dilution only if exposure tier <= 2
                dil = ((dil == 1) & (df["cs_exp_tier"] <= 2) & df["cs_exp_tier"].notna()).astype(float)
            # Denominator: clean-stove owners (per TTL decision in work-laptop_90)
            if "clean_stove" in df.columns:
                cs_mask = df["clean_stove"] == 1
                self.set_tok("PCT_STACKING_DILUTION", svy_pct(dil, w, cs_mask) if cs_mask.any() else float("nan"))
            else:
                self.set_tok("PCT_STACKING_DILUTION", svy_pct(dil, w))
        if "own_both_stoves" in df.columns:
            self.set_tok("PCT_STOVE_STACKING", svy_pct(df["own_both_stoves"], w))
        elif "stove_stacking" in df.columns:
            self.set_tok("PCT_STOVE_STACKING", svy_pct(df["stove_stacking"], w))
        if "clean_stove" in df.columns and "own_both_stoves" in df.columns:
            _m = df["clean_stove"].notna() & df["own_both_stoves"].notna()
            _trad_only = ((df["clean_stove"] == 0) & (df["own_both_stoves"] == 0)).astype(float)
            self.set_tok("PCT_TRAD_ONLY_STOVE", svy_pct(_trad_only, w, _m) if _m.any() else float("nan"))
        # Main-stove 3-group breakdown for Chart 14 pie (work-laptop_101/105/107/109)
        def _res(k):
            v = self.results.get(f"{{{{{k}}}}}")
            try:
                f = float(v)
                return f if not np.isnan(f) else float("nan")
            except (TypeError, ValueError):
                return float("nan")
        _sc = _res("STOVE_CLEAN_ALL_N")
        if np.isnan(_sc):
            _sc_l = _res("STOVE_CLEAN_N")
            _sc_e = _res("STOVE_ELEC_N")
            if not np.isnan(_sc_l) or not np.isnan(_sc_e):
                _sc = (0.0 if np.isnan(_sc_l) else _sc_l) + (0.0 if np.isnan(_sc_e) else _sc_e)
        _s3 = _res("STOVE_3STONE_N")
        _st = _res("STOVE_TRAD_N")
        _si = _res("STOVE_ICS_N")
        _so = _res("STOVE_OTHER_N")
        if not np.isnan(_sc):
            self.set_tok("PCT_STOVE_CLEAN_MAIN", round(_sc, 1))
        if not (np.isnan(_s3) and np.isnan(_st) and np.isnan(_si)):
            _sb = (0.0 if np.isnan(_s3) else _s3) + (0.0 if np.isnan(_st) else _st) + (0.0 if np.isnan(_si) else _si)
            self.set_tok("PCT_STOVE_BIOMASS_MAIN", round(_sb, 1))
        if not np.isnan(_so):
            self.set_tok("PCT_STOVE_OTHER_MAIN", round(_so, 1))

        if "deficit_qual" in df.columns:
            self.set_tok("PCT_VOLTAGE_DAMAGE", svy_pct(df["deficit_qual"], w, df["elec_tech_type"] == 1 if "elec_tech_type" in df.columns else grid_hh))
        elif "SEC_C_Q34" in df.columns:
            self.set_tok("PCT_VOLTAGE_DAMAGE", svy_pct((df["SEC_C_Q34"] == 1).astype(float), w, grid_hh & df["SEC_C_Q34"].notna()))

        if "deficit_avbl" in df.columns:
            self.set_tok("PCT_EVE_SHORTAGE", svy_pct(df["deficit_avbl"], w, df["elec_tech_type"] == 1 if "elec_tech_type" in df.columns else grid_hh))
        elif "SEC_C_Q36" in df.columns:
            self.set_tok("PCT_EVE_SHORTAGE", svy_pct((df["SEC_C_Q36"] == 1).astype(float), w, grid_hh & df["SEC_C_Q36"].notna()))

        if "deficit_cap" in df.columns:
            self.set_tok("PCT_CAP_LIMITED", svy_pct(df["deficit_cap"], w, df["elec_tech_type"] == 1 if "elec_tech_type" in df.columns else grid_hh))

        if "sl_tier1_stuck" in df.columns and "elec_tech_type" in df.columns:
            self.set_tok("PCT_SL_STUCK_T1", svy_pct(df["sl_tier1_stuck"], w, df["elec_tech_type"] == 6))

        # Off-grid solar service groups: SHS (lights + appliances) vs lighting-focused (SLS + SL)
        if "elec_tech_type" in df.columns and "elc_aggr_tier" in df.columns:
            tech = df["elec_tech_type"]
            adopter = tech.isin([4, 5, 6])
            for tag, m in (("NAT", adopter), ("URB", adopter & u), ("RUR", adopter & r)):
                if m.sum() == 0:
                    continue
                self.set_tok(f"SOLAR_PRIMARY_LANTERN_{tag}", svy_pct((tech == 6).astype(float), w, m))
                self.set_tok(f"SOLAR_PRIMARY_SLS_{tag}", svy_pct((tech == 5).astype(float), w, m))
                self.set_tok(f"SOLAR_PRIMARY_SHS_{tag}", svy_pct((tech == 4).astype(float), w, m))
                self.set_tok(f"SOLAR_GRP_SHS_{tag}", svy_pct((tech == 4).astype(float), w, m))
                self.set_tok(f"SOLAR_GRP_LIGHT_{tag}", svy_pct(tech.isin([5, 6]).astype(float), w, m))
            tier = df["elc_aggr_tier"]
            for grp, gm in (("SHS", tech == 4), ("LIGHT", tech.isin([5, 6]))):
                self.set_tok(f"SOLAR_{grp}_N", int(gm.sum()))
                if gm.sum() == 0:
                    continue
                for k in range(6):
                    self.set_tok(f"SOLAR_{grp}_T{k}", svy_pct((tier == k).astype(float), w, gm & tier.notna()))
                self.set_tok(f"SOLAR_{grp}_T2PLUS", svy_pct((tier >= 2).astype(float), w, gm & tier.notna()))
                self.set_tok(f"SOLAR_{grp}_TIER_MEAN", svy_mean_val(tier, w, gm & tier.notna(), decimals=1))
                for tag, col in (("LIGHTS", "has_lights"), ("CHARGER", "has_charger"), ("RADIO", "has_radio"),
                                 ("TV", "has_tv"), ("FRIDGE", "has_fridge")):
                    if col in df.columns:
                        self.set_tok(f"SOLAR_{grp}_HAS_{tag}", svy_pct(df[col], w, gm))

        if "has_any_lights" in df.columns:
            self.set_tok("HAS_ANY_LIGHTS_NAT", svy_pct(df["has_any_lights"], w))
        if "has_electric_lights" in df.columns:
            self.set_tok("HAS_ELECTRIC_LIGHTS_NAT", svy_pct(df["has_electric_lights"], w))
        if "has_solar_lights" in df.columns:
            self.set_tok("HAS_SOLAR_LIGHTS_NAT", svy_pct(df["has_solar_lights"], w))

        # Weekly cooking hours by stove type
        for hr_var, hr_tok in [
            ("hr_3stone_hh", "HR_3STONE_NAT"), ("hr_trad_hh", "HR_TRAD_NAT"),
            ("hr_ics_hh", "HR_ICS_NAT"), ("hr_lpg_hh", "HR_LPG_NAT"), ("hr_elec_hh", "HR_ELEC_NAT")
        ]:
            if hr_var in df.columns:
                self.set_tok(hr_tok, svy_mean_val(df[hr_var], w, decimals=1))

        # Electric cooking on grid
        if "elec_stove_grid" in df.columns:
            self.set_tok("ELEC_STOVE_GRID_NAT", svy_pct(df["elec_stove_grid"], w))
            self.set_tok("ELEC_STOVE_GRID_URB", svy_pct(df["elec_stove_grid"], w, u))
            self.set_tok("ELEC_STOVE_GRID_RUR", svy_pct(df["elec_stove_grid"], w, r))

        # Lighting backups on grid
        if "grid_backup_none" in df.columns:
            self.set_tok("GRID_BACKUP_NONE_NAT", svy_pct(df["grid_backup_none"], w, grid_hh))
        if "grid_backup_torch" in df.columns:
            self.set_tok("GRID_BACKUP_TORCH_NAT", svy_pct(df["grid_backup_torch"], w, grid_hh))
        if "grid_backup_solar" in df.columns:
            self.set_tok("GRID_BACKUP_SOLAR_NAT", svy_pct(df["grid_backup_solar"], w, grid_hh))

        if "clean_stove" in df.columns: self.set_tok("PCT_CLEAN_STOVE_OWNERSHIP", svy_pct(df["clean_stove"], w))
        if "dis_frq" in df.columns: self.set_tok("AVG_OUTAGES_PER_WEEK", svy_mean_val(df["dis_frq"], w, grid_hh, decimals=1))
        elif "SEC_C_Q29" in df.columns:
            q29_c = df["SEC_C_Q29"].replace({888: np.nan, 111: 0.0})
            self.set_tok("AVG_OUTAGES_PER_WEEK", svy_mean_val(q29_c, w, grid_hh, decimals=1))

        # =====================================================================
        # SHEET 11: Indicator_Catalog (Executive Human-Readable Dictionary)
        # =====================================================================
        cat_rows = []
        def add_cat(category, name, unit, nat_val, urb_val, rur_val, desc, token):
            cat_rows.append({
                "Category": category,
                "Indicator Name": name,
                "Unit": unit,
                "National": nat_val,
                "Urban": urb_val,
                "Rural": rur_val,
                "Description": desc,
                "Report Token": token
            })

        for t in range(6):
            add_cat("Electricity Access", f"Tier {t} Electricity Access", "%",
                    self.results.get(f"{{{{ELEC_T{t}_NAT}}}}", "N/A"),
                    self.results.get(f"{{{{ELEC_T{t}_URB}}}}", "N/A"),
                    self.results.get(f"{{{{ELEC_T{t}_RUR}}}}", "N/A"),
                    f"Households classified into MTF Tier {t} based on capacity, availability, and reliability.",
                    f"{{{{ELEC_T{t}_NAT}}}}")

        add_cat("Electricity Access", "Electricity Access (Tier 1+)", "%",
                self.results.get("{{ELEC_ACC_NAT}}", "N/A"),
                self.results.get("{{ELEC_ACC_URB}}", "N/A"),
                self.results.get("{{ELEC_ACC_RUR}}", "N/A"),
                "SDG 7.1.1 formal multi-tier electricity access rate (qualifying modern technologies).",
                "{{ELEC_ACC_NAT}}")

        add_cat("Electricity Access", "High-Tier Access (Tier 4-5)", "%",
                self.results.get("{{ELEC_T45_NAT}}", "N/A"),
                self.results.get("{{ELEC_T45_URB}}", "N/A"),
                self.results.get("{{ELEC_T45_RUR}}", "N/A"),
                "High-capacity, high-reliability electricity access supporting productive use appliances.",
                "{{ELEC_T45_NAT}}")

        add_cat("Technology Mix", "National Grid Access", "%",
                self.results.get("{{GRID_ACC_NAT}}", "N/A"),
                self.results.get("{{GRID_ACC_URB}}", "N/A"),
                self.results.get("{{GRID_ACC_RUR}}", "N/A"),
                "Households connected to the national electricity grid.",
                "{{GRID_ACC_NAT}}")

        add_cat("Technology Mix", "Off-Grid Solar Access", "%",
                self.results.get("{{SOLAR_ACC_NAT}}", "N/A"),
                self.results.get("{{SOLAR_ACC_URB}}", "N/A"),
                self.results.get("{{SOLAR_ACC_RUR}}", "N/A"),
                "Households using Solar Home Systems (SHS), Solar Lighting Systems (SLS), or lanterns.",
                "{{SOLAR_ACC_NAT}}")

        for t in range(6):
            add_cat("Clean Cooking", f"Tier {t} Clean Cooking (MECS)", "%",
                    self.results.get(f"{{{{COOK_T{t}_NAT}}}}", "N/A"),
                    self.results.get(f"{{{{COOK_T{t}_URB}}}}", "N/A"),
                    self.results.get(f"{{{{COOK_T{t}_RUR}}}}", "N/A"),
                    f"Households classified into MECS Tier {t} cooking services.",
                    f"{{{{COOK_T{t}_NAT}}}}")

        add_cat("Clean Cooking", "Modern Clean Cooking (Tier 4+)", "%",
                self.results.get("{{COOK_MECS_NAT}}", "N/A"),
                self.results.get("{{COOK_MECS_URB}}", "N/A"),
                self.results.get("{{COOK_MECS_RUR}}", "N/A"),
                "SDG 7.1.2 Modern Energy Cooking Services access (electric, LPG, biogas).",
                "{{COOK_MECS_NAT}}")

        add_cat("Under-the-Grid", "Under-the-Grid Coverage", "%",
                self.results.get("{{UNDER_THE_GRID_NAT}}", "N/A"),
                self.results.get("{{UNDER_THE_GRID_URB}}", "N/A"),
                self.results.get("{{UNDER_THE_GRID_RUR}}", "N/A"),
                "Households living in an Enumeration Area where low-voltage grid lines are present.",
                "{{UNDER_THE_GRID_NAT}}")

        add_cat("Under-the-Grid", "Grid Uptake Rate", "%",
                self.results.get("{{GRID_UPTAKE_NAT}}", "N/A"),
                self.results.get("{{GRID_UPTAKE_URB}}", "N/A"),
                self.results.get("{{GRID_UPTAKE_RUR}}", "N/A"),
                "Connection rate among households physically living under the grid.",
                "{{GRID_UPTAKE_NAT}}")

        add_cat("Under-the-Grid", "Under-Grid Access Deficit", "%",
                self.results.get("{{DEFICIT_RATE_NAT}}", "N/A"),
                self.results.get("{{DEFICIT_RATE_URB}}", "N/A"),
                self.results.get("{{DEFICIT_RATE_RUR}}", "N/A"),
                "Unconnected households residing directly under existing national grid lines.",
                "{{DEFICIT_RATE_NAT}}")

        for b_code, b_name, b_desc in [
            ("BARRIER_COST", "Connection Cost Barrier", "Grid connection blocked by high upfront connection fees."),
            ("BARRIER_DIST", "Distance to Transformer Barrier", "Households too far from nearest low-voltage pole/transformer."),
            ("BARRIER_TARIFF", "Monthly Tariff Barrier", "Households deterred by high monthly recurring electricity tariffs."),
            ("BARRIER_LANDLORD", "Landlord Refusal Barrier", "Tenants unable to connect due to landlord non-authorization."),
            ("BARRIER_UNREL", "Grid Unreliability Barrier", "Households opting out due to frequent blackouts and poor power quality."),
            ("BARRIER_ADMIN", "Administrative Barrier", "Households hindered by cumbersome utility paperwork and delays.")
        ]:
            tok_nat = "{{" + f"{b_code}_NAT" + "}}"
            tok_urb = "{{" + f"{b_code}_URB" + "}}"
            tok_rur = "{{" + f"{b_code}_RUR" + "}}"
            add_cat("Grid Barriers", b_name, "%",
                    self.results.get(tok_nat, "N/A"),
                    self.results.get(tok_urb, "N/A"),
                    self.results.get(tok_rur, "N/A"),
                    b_desc, tok_nat)

        for w_code, w_name, w_desc in [
            ("WTP_GRID_UPFRONT", "Grid WTP: Upfront Payment", "Households willing and able to pay full grid connection fee upfront."),
            ("WTP_GRID_3M", "Grid WTP: 3-Month Installments", "Adoption rate when connection fee is financed over 3 months."),
            ("WTP_GRID_6M", "Grid WTP: 6-Month Installments", "Adoption rate when connection fee is financed over 6 months."),
            ("WTP_GRID_12M", "Grid WTP: 12-Month Installments", "Adoption rate when connection fee is financed over 12 months."),
            ("WTP_GRID_WAIVED", "Grid WTP: 100% Subsidy (Waived)", "Connection adoption if connection fee is completely waived (subsidized)."),
            ("WTP_SOLAR_UPFRONT", "Solar WTP: Upfront Payment", "Adoption of Tier 2 Solar Home System with cash upfront."),
            ("WTP_SOLAR_12M", "Solar WTP: 12-Month PAYG", "Solar adoption under 12-month Pay-As-You-Go installment terms.")
        ]:
            tok_nat = "{{" + f"{w_code}_NAT" + "}}"
            tok_urb = "{{" + f"{w_code}_URB" + "}}"
            tok_rur = "{{" + f"{w_code}_RUR" + "}}"
            add_cat("Willingness to Pay", w_name, "%",
                    self.results.get(tok_nat, "N/A"),
                    self.results.get(tok_urb, "N/A"),
                    self.results.get(tok_rur, "N/A"),
                    w_desc, tok_nat)

        self.sheets["Indicator_Catalog"] = pd.DataFrame(cat_rows)
        return self.results

    def export_excel(self, output_excel_path: str):
        """Exports the full 11-sheet workbook matching Stata MTF_Summary.xlsx + Catalog."""
        out_xl = Path(output_excel_path)
        out_xl.parent.mkdir(parents=True, exist_ok=True)
        with pd.ExcelWriter(out_xl, engine="openpyxl") as writer:
            for sname, s_df in self.sheets.items():
                s_df.to_excel(writer, sheet_name=sname, index=False)
        print(f"✓ Saved 11 comprehensive MTF sheets to: {out_xl}")

    def export_json(self, output_json_path: str):
        """Exports calibrated results to JSON strictly matching Stata 07_export.do schema."""
        out_p = Path(output_json_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        with open(out_p, "w", encoding="utf-8") as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        notes = []
        _df = getattr(self, "df", None)
        if _df is not None and "cs_sfty_tier" in _df.columns and _df["cs_sfty_tier"].isna().all():
            notes.append(("cs_sfty_tier", "Cooking safety question (SEC_G_Q23) not answered/absent: attribute left missing, excluded from the MECS minimum"))
        if _df is not None and "elc_cap_tier" in _df.columns:
            notes.append(("elc_cap_tier(grid, mini-grid)", "Capacity is Tier 5 for grid and mini-grid by design (technically no capacity limit; no survey question): PCT_CAP_LIMITED not reported"))
        if notes:
            pd.DataFrame(notes, columns=["item", "note"]).to_csv(out_p.parent / "QA_assumptions.csv", index=False, encoding="utf-8")
        print(f"✓ Saved {len(self.results)} Python-computed MTF indicators to JSON: {out_p}")

    def print_dashboard(self):
        """Prints a clean, formatted ASCII headline dashboard."""
        print("\n" + "=" * 74)
        print("    WORLD BANK ESMAP MULTI-TIER FRAMEWORK (MTF) HEADLINE RESULTS")
        print("=" * 74)
        print(f" Dataset: {self.data_path.name}")
        print(f" Sample:  {len(self.df):,} households across {len(self.df.columns):,} survey variables")
        print("-" * 74)
        print(" 📊 HEADLINE ELECTRIFICATION ACCESS:")
        print(f"   • Tier 1+ Access:    National: {self.results.get('{{ELEC_ACC_NAT}}', 'N/A')}%  |  Urban: {self.results.get('{{ELEC_ACC_URB}}', 'N/A')}%  |  Rural: {self.results.get('{{ELEC_ACC_RUR}}', 'N/A')}%")
        print(f"   • High-Tier (4-5):   National: {self.results.get('{{ELEC_T45_NAT}}', 'N/A')}%  |  Urban: {self.results.get('{{ELEC_T45_URB}}', 'N/A')}%  |  Rural: {self.results.get('{{ELEC_T45_RUR}}', 'N/A')}%")
        print(f"   • National Grid:     National: {self.results.get('{{GRID_ACC_NAT}}', 'N/A')}%  |  Urban: {self.results.get('{{GRID_ACC_URB}}', 'N/A')}%  |  Rural: {self.results.get('{{GRID_ACC_RUR}}', 'N/A')}%")
        print(f"   • Off-Grid Solar:    National: {self.results.get('{{SOLAR_ACC_NAT}}', 'N/A')}%  |  Urban: {self.results.get('{{SOLAR_ACC_URB}}', 'N/A')}%  |  Rural: {self.results.get('{{SOLAR_ACC_RUR}}', 'N/A')}%")
        print("-" * 74)
        print(" 🍳 HEADLINE CLEAN COOKING ACCESS (MECS):")
        print(f"   • Tier 4+ Access:    National: {self.results.get('{{COOK_MECS_NAT}}', 'N/A')}%  |  Urban: {self.results.get('{{COOK_MECS_URB}}', 'N/A')}%  |  Rural: {self.results.get('{{COOK_MECS_RUR}}', 'N/A')}%")
        if "{{UNDER_THE_GRID_NAT}}" in self.results:
            print("-" * 74)
            print(" 🌐 UNDER-THE-GRID ACCESS & DEFICIT DYNAMICS:")
            print(f"   • Under-Grid Pass:   National: {self.results.get('{{UNDER_THE_GRID_NAT}}', 'N/A')}%")
            print(f"   • Grid Uptake Rate:  National: {self.results.get('{{GRID_UPTAKE_NAT}}', 'N/A')}%  (Unconnected Deficit: {self.results.get('{{DEFICIT_RATE_NAT}}', 'N/A')}%)")
        print("=" * 74 + "\n")


def find_latest_calibration_file() -> Optional[Path]:
    """Finds the most recently modified calibration workbook if present across standard directories."""
    search_dirs = [Path("config"), Path("Tools"), Path("Data"), Path(".."), Path(".")]
    candidates = []
    for s_dir in search_dirs:
        if s_dir.exists():
            candidates.extend(list(s_dir.glob("MTF_*_Calibration.xlsx")))
            candidates.extend(list(s_dir.glob("mtf_calibration*.xlsx")))
            candidates.extend(list(s_dir.glob("other_specify_calibration*.xlsx")))
    if not candidates:
        return None
    return max(candidates, key=lambda f: f.stat().st_mtime)


def find_default_dataset(force_rebuild: bool = False) -> Optional[Path]:
    """Auto-detects the compiled MTF Master dataset across standard project folders,
    with smart auto-rebuild if calibration workbook has been updated or force_rebuild is set."""
    raw_dirs = [Path("Data"), Path("Data/raw"), Path("Data/wip_hh"), Path(".."), Path("../Data"), Path(".")]
    raw_dir = None
    for r in raw_dirs:
        if r.exists():
            if (r / "admin_info.dta").exists() or (r / "sec_a1_hh_roster.dta").exists() or (r / "section_a1_hh_roster.dta").exists():
                raw_dir = r
                break
            for f in r.glob("*.dta"):
                fname = f.name.lower()
                if ("roster" in fname or "household" in fname) and "master" not in fname:
                    raw_dir = r
                    break
            if raw_dir:
                break
    latest_calib = find_latest_calibration_file()

    existing_master = None

    # 1. First priority: Check local project directories (Data/, Data/wip_hh/, .) for ANY master dataset
    for search_dir in [Path("Data"), Path("Data/wip_hh"), Path(".")]:
        if search_dir.exists():
            for dta_f in sorted(search_dir.glob("*.dta")):
                if "master" in dta_f.name.lower():
                    existing_master = dta_f
                    break
            if existing_master:
                break

    # 2. Second priority: If no master file found, check for single dta file in Data/
    if not existing_master:
        for search_dir in [Path("Data"), Path(".")]:
            if search_dir.exists():
                dtas = list(search_dir.glob("*.dta"))
                if len(dtas) == 1 and not (search_dir / "admin_info.dta").exists():
                    existing_master = dtas[0]
                    break

    # Smart-rebuild condition:
    # If raw modules exist:
    #   1. No master dataset exists yet
    #   2. Latest calibration workbook is newer than existing master dataset
    #   3. force_rebuild flag is explicitly passed
    if raw_dir:
        should_rebuild = force_rebuild
        if not existing_master:
            should_rebuild = True
            print(f"[*] No pre-compiled master dataset found, but raw Survey Solutions files detected in '{raw_dir}'.")
            print("    Initiating automated MTFMasterBuilder compilation...")
        elif latest_calib and latest_calib.stat().st_mtime > existing_master.stat().st_mtime:
            should_rebuild = True
            print(f"[*] Updated calibration detected: '{latest_calib.name}' was modified after '{existing_master.name}'.")
            print("    Initiating Automatic Smart-Rebuild to integrate new calibrations into Master Dataset...")
        elif force_rebuild:
            print(f"[*] Force-rebuild requested: Re-compiling Master Dataset from '{raw_dir}'...")

        if should_rebuild:
            try:
                from mtf_builder import MTFMasterBuilder
            except ImportError:
                cur_dir = Path(__file__).resolve().parent
                if str(cur_dir) not in sys.path:
                    sys.path.insert(0, str(cur_dir))
                from mtf_builder import MTFMasterBuilder
            builder = MTFMasterBuilder(raw_dir=raw_dir)
            builder.build_all()
            target_out = Path("Data") / builder.config.get("master_dta", "MTF_Master.dta")
            return builder.export_master(target_out)

    return existing_master


def main():
    parser = argparse.ArgumentParser(description="MTF Python Full Production Calculation Engine.")
    parser.add_argument("--data-path", help="Path to master .dta or .csv dataset. (Auto-detected if omitted)")
    parser.add_argument("--tools-dir", help="Path to Tools/ directory containing calibration assets.")
    parser.add_argument("--output", default="Output/mtf_report_values.json", help="Path to output JSON file.")
    parser.add_argument("--output-excel", default="Output/MTF_Full_Indicators.xlsx", help="Path to output Excel file.")
    parser.add_argument("--rebuild", action="store_true", help="Force rebuild of master dataset from raw modules and calibration workbook.")
    args = parser.parse_args()

    data_file = args.data_path
    if not data_file:
        found = find_default_dataset(force_rebuild=args.rebuild)
        if found:
            data_file = str(found)
        else:
            print("❌ [ERROR] Could not automatically locate MTF Master dataset.")
            print("   Please place MTF_2024_HH_*_Master.dta inside the 'Data/' folder or specify --data-path.")
            sys.exit(1)

    engine = MTFEngine(data_file, args.tools_dir)
    engine.compute_all()
    engine.print_dashboard()
    engine.export_json(args.output)
    engine.export_excel(args.output_excel)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        tb = traceback.format_exc()
        print("\n" + "!" * 74)
        print(f"❌ [CRITICAL ERROR] Execution failed: {e}")
        print("!" * 74)
        print("[*] Automatically capturing diagnostic environment and error trace...")
        try:
            from report_error import collect_diagnostics, launch_email_client, REPORT_FILENAME, SUPPORT_EMAIL
            report_text = collect_diagnostics(error_traceback=tb)
            report_file = Path.cwd() / REPORT_FILENAME
            report_file.write_text(report_text, encoding="utf-8")
            print(f"✓ Saved error report bundle: {report_file.name}")
            print(f"[*] Opening email draft to Bryan Koo ({SUPPORT_EMAIL})...")
            launch_email_client(report_file, error_snippet=str(e))
            print(f"\n📧 An email draft addressed to Bryan Koo ({SUPPORT_EMAIL}) has opened.")
            print(f"   Please attach '{report_file.name}' to the email and click Send!")
        except Exception as err_report:
            print(f"⚠️ Could not auto-dispatch error report: {err_report}")
        sys.exit(1)
