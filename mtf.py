#!/usr/bin/env python3
"""
mtf.py - ESMAP MTF country-run orchestrator
===========================================
One command line for the whole run, with stop-on-error checks between stages.

    python mtf.py --country-dir <CountryFolder> check          # preflight (stops on errors)
    python mtf.py --country-dir <CountryFolder> approve --reviewer "Name"
    python mtf.py --country-dir <CountryFolder> globals        # config + workbook -> Stata globals
    python mtf.py --country-dir <CountryFolder> build          # Python master dataset
    python mtf.py --country-dir <CountryFolder> indicators     # Python indicators (+ manifest)
    python mtf.py --country-dir <CountryFolder> parity         # Stata JSON vs Python JSON
    python mtf.py --country-dir <CountryFolder> report --source stata|python [--strict]
    python mtf.py --country-dir <CountryFolder> run            # check -> build -> indicators -> parity -> report

Country folder layout (single working copy per country):
    <Country>/Data/                      raw Survey Solutions modules
    <Country>/Data/wip_hh/               Stata master dataset
    <Country>/Data/py_master/            Python master dataset
    <Country>/config/country_config.yaml
    <Country>/config/MTF_<Country>_Calibration.xlsx   (unified 5-sheet workbook; the ONLY workbook)
    <Country>/Do-file/00_country_globals.do           (generated; never edited by hand)
    <Country>/Output/                    results, QA files, manifests

Principles: nothing optional is skipped silently; every output records what produced it
(Output/run_manifest.json); reports refuse to build from stale or mismatched inputs.
"""
import sys as _sys
for _stream in (_sys.stdout, _sys.stderr):  # Windows consoles default to cp1252; never crash on symbols
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
import argparse
import csv
import hashlib
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent
SUITE = REPO / "interactive_suite"
sys.path.insert(0, str(SUITE))
sys.path.insert(0, str(REPO / "config"))

REQUIRED_CFG = ("country", "country_iso3", "survey_year", "master_dta", "currency", "psu_var")
REQUIRED_SHEETS = ("Instructions_&_Metadata", "Cookstove_Typology", "Other_Specify_Recodes", "National_Tariff_Benchmark")
CRITICAL_MODULES = ("admin_info", "hhroster")
TOL = 0.15


# ───────────────────────────── helpers ─────────────────────────────
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_commit() -> str:
    try:
        out = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, timeout=10)
        return out.stdout.strip() or "n/a"
    except Exception:
        return "n/a"


def load_json(path: Path) -> dict:
    import re
    raw = Path(path).read_text(encoding="utf-8-sig").strip()
    raw = re.sub(r",\s*(?=[\}\]])", "", raw)
    return {k.strip("{} "): v for k, v in json.loads(raw).items()}


class Ctx:
    def __init__(self, country_dir: str, calibration: str = None):
        self.dir = Path(country_dir).resolve()
        self.cfg_path = self.dir / "config" / "country_config.yaml"
        self.cfg = {}
        self._calibration_arg = calibration
        self.findings = []   # (severity, check, detail)

    # config
    def load_cfg(self):
        if not self.cfg_path.exists():
            return False
        import yaml
        self.cfg = yaml.safe_load(self.cfg_path.read_text(encoding="utf-8")) or {}
        return True

    @property
    def country(self):
        return self.cfg.get("country", "")

    @property
    def iso3(self):
        return str(self.cfg.get("country_iso3", ""))

    @property
    def workbook(self) -> Path:
        if self._calibration_arg:
            return Path(self._calibration_arg)
        return self.dir / "config" / f"MTF_{self.country}_Calibration.xlsx"

    @property
    def raw_dir(self):
        return self.dir / "Data"

    @property
    def out_dir(self):
        return self.dir / "Output"

    @property
    def py_master(self) -> Path:
        return self.dir / "Data" / "py_master" / self.cfg.get("master_dta", "master.dta")

    @property
    def py_json(self):
        return self.out_dir / "mtf_report_values_py.json"

    @property
    def stata_json(self):
        return self.out_dir / "mtf_report_values.json"

    @property
    def py_xlsx(self):
        return self.out_dir / "MTF_Full_Indicators.xlsx"

    @property
    def stata_xlsx(self):
        return self.out_dir / f"MTF_{self.country}_Summary.xlsx"

    @property
    def approval_path(self):
        return self.dir / "config" / "calibration_approval.json"

    @property
    def manifest_path(self):
        return self.out_dir / "run_manifest.json"

    def add(self, sev, check, detail):
        self.findings.append((sev, check, detail))

    def errors(self):
        return [f for f in self.findings if f[0] == "ERROR"]

    def write_report(self, name="preflight_report.csv"):
        self.out_dir.mkdir(parents=True, exist_ok=True)
        with open(self.out_dir / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["severity", "check", "detail"])
            w.writerows(self.findings)

    def print_findings(self):
        for sev, check, detail in self.findings:
            mark = {"ERROR": "✗", "WARN": "!", "OK": "✓"}.get(sev, "-")
            print(f"  {mark} [{sev}] {check}: {detail}")
        n_e = len(self.errors())
        n_w = len([f for f in self.findings if f[0] == "WARN"])
        print(f"\n  Preflight result: {n_e} error(s), {n_w} warning(s). Report: {self.out_dir / 'preflight_report.csv'}")


def update_manifest(ctx: Ctx, section: str, data: dict):
    ctx.out_dir.mkdir(parents=True, exist_ok=True)
    m = {}
    if ctx.manifest_path.exists():
        try:
            m = json.loads(ctx.manifest_path.read_text(encoding="utf-8"))
        except Exception:
            m = {}
    m.setdefault("country", ctx.country)
    m["country_iso3"] = ctx.iso3
    m[section] = dict(data, timestamp=datetime.now().isoformat(timespec="seconds"), code_commit=git_commit())
    ctx.manifest_path.write_text(json.dumps(m, indent=2), encoding="utf-8")


# ───────────────────────────── workbook reading ─────────────────────────────
def workbook_info(path: Path, iso3: str) -> dict:
    """Facts about the unified workbook needed by the preflight."""
    import openpyxl
    info = {"sheets": [], "country": "", "iso3": "", "tariff": None, "stove_rows": 0,
            "unresolved": 0, "recode_rows": 0, "code_decisions_total": 0, "code_decisions_pending": 0}
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    info["sheets"] = list(wb.sheetnames)
    if "Instructions_&_Metadata" in wb.sheetnames:
        for row in wb["Instructions_&_Metadata"].iter_rows(values_only=True):
            if row and len(row) >= 2 and row[0] is not None and row[1] is not None:
                k = str(row[0]).strip().lower()
                if k == "country name":
                    info["country"] = str(row[1]).strip()
                elif k == "country iso3 code":
                    info["iso3"] = str(row[1]).strip()
    if "Cookstove_Typology" in wb.sheetnames:
        rows = list(wb["Cookstove_Typology"].iter_rows(values_only=True))
        info["stove_rows"] = max(0, len([r for r in rows[1:] if r and r[0] is not None]))
    from sync_config import read_tariff
    t = read_tariff(path, iso3) if iso3 else None
    info["tariff"] = t["tariff"] if t else None
    if "Other_Specify_Recodes" in wb.sheetnames:
        rows = list(wb["Other_Specify_Recodes"].iter_rows(values_only=True))
        if rows:
            hdr = [str(h).strip() if h is not None else "" for h in rows[0]]
            ia = hdr.index("coordinator_approved_code") if "coordinator_approved_code" in hdr else None
            isg = hdr.index("suggested_target_code") if "suggested_target_code" in hdr else None
            for r in rows[1:]:
                if not r or all(c is None for c in r):
                    continue
                info["recode_rows"] += 1
                appr = r[ia] if ia is not None and ia < len(r) else None
                sugg = r[isg] if isg is not None and isg < len(r) else None
                # the suggested code (column J) is what the pipeline applies; an override column is optional
                if sugg is None:
                    info["unresolved"] += 1
    if "Code_Decisions" in wb.sheetnames:
        rows = list(wb["Code_Decisions"].iter_rows(values_only=True))
        if rows:
            hdr = [str(h).strip().lower() if h is not None else "" for h in rows[0]]
            id_col = hdr.index("decision") if "decision" in hdr else None
            for r in rows[1:]:
                if not r or all(c is None for c in r):
                    continue
                info["code_decisions_total"] += 1
                dec = str(r[id_col]).strip().lower() if (id_col is not None and id_col < len(r) and r[id_col] is not None) else ""
                if dec in ("", "pending", "undecided", "tbd"):
                    info["code_decisions_pending"] += 1
    return info


# ───────────────────────────── commands ─────────────────────────────
def cmd_check(ctx: Ctx, require_approval=False, quiet=False) -> int:
    ctx.findings = []
    A = ctx.add
    # 1. config
    if not ctx.load_cfg():
        A("ERROR", "config", f"{ctx.cfg_path} not found. Create it (see config/country_config.yaml in the repo).")
        ctx.write_report(); ctx.print_findings(); return 1
    miss = [k for k in REQUIRED_CFG if ctx.cfg.get(k) in (None, "")]
    if miss:
        A("ERROR", "config", "missing required key(s): " + ", ".join(miss) + " (no defaults are assumed)")
    else:
        A("OK", "config", f"{ctx.country} ({ctx.iso3}), survey year {ctx.cfg['survey_year']}, currency {ctx.cfg['currency']}")
    if miss:
        ctx.write_report(); ctx.print_findings(); return 1

    # 2. raw modules
    mods = ctx.cfg.get("raw_modules", {})
    for key, val in mods.items():
        if key == "core_sections":
            for sec in val:
                if not (ctx.raw_dir / f"{sec}.dta").exists():
                    A("WARN", f"module {sec}", f"{sec}.dta not found in Data/")
            continue
        names = [val.get("primary")] + list(val.get("fallbacks", [])) if isinstance(val, dict) else [str(val)]
        found = [n for n in names if n and (ctx.raw_dir / n).exists()]
        if not found:
            sev = "ERROR" if key in CRITICAL_MODULES else "WARN"
            A(sev, f"module {key}", f"none of {[n for n in names if n]} found in Data/")
    # 3. admin_info integrity
    adm = None
    for n in ([mods.get("admin_info", {}).get("primary")] + list(mods.get("admin_info", {}).get("fallbacks", []))):
        if n and (ctx.raw_dir / n).exists():
            adm = ctx.raw_dir / n
            break
    if adm is not None:
        try:
            import pandas as pd
            d = pd.read_stata(adm, convert_categoricals=False)
            idc = "interview__id" if "interview__id" in d.columns else ("interview__key" if "interview__key" in d.columns else None)
            if idc is None:
                A("ERROR", "admin_info", "no interview__id / interview__key column")
            else:
                dup = int(d[idc].duplicated().sum())
                A("ERROR" if dup else "OK", "admin_info", f"{len(d):,} households, {dup} duplicate interview IDs")
            pv = ctx.cfg.get("psu_var")
            if pv not in d.columns:
                A("ERROR", "psu_var", f"'{pv}' is not a column of {adm.name}")
            else:
                try:
                    lab = pd.io.stata.StataReader(str(adm)).variable_labels().get(pv, "")
                except Exception:
                    lab = ""
                _raw_n = d[pv].nunique(); _s = d[pv].astype("string").str.strip(); _n = _raw_n
                if _s.dropna().str.fullmatch(r"\d+").all():
                    _n = int(_s.str.zfill(int(_s.str.len().max())).nunique())
                _note = f" (raw {_raw_n}; codes differing only by leading zeros are merged)" if _n != _raw_n else ""
                A("OK", "psu_var", f"{pv} ('{lab}'): {_n} PSUs{_note}. Confirm this is the enumeration-area code.")
            if "SEC_A_Q01" not in d.columns:
                A("WARN", "admin_info", "region variable SEC_A_Q01 not found: regional tables will be unavailable")
        except Exception as exc:
            A("ERROR", "admin_info", f"cannot read {adm.name}: {exc}")

    # 4. workbook
    wb = ctx.workbook
    if not wb.exists():
        A("ERROR", "workbook", f"{wb} not found")
    else:
        try:
            info = workbook_info(wb, ctx.iso3)
            miss_s = [s for s in REQUIRED_SHEETS if s not in info["sheets"]]
            if miss_s:
                A("ERROR", "workbook", "missing sheet(s) " + ", ".join(miss_s) + " (not the unified 5-sheet format)")
            if info["country"] and info["country"].lower().replace("-", " ") != ctx.country.lower().replace("-", " "):
                A("ERROR", "workbook", f"workbook is for '{info['country']}', config says '{ctx.country}'")
            if info["iso3"] and info["iso3"].upper() != ctx.iso3.upper():
                A("ERROR", "workbook", f"workbook ISO3 '{info['iso3']}' differs from config '{ctx.iso3}'")
            if info["tariff"] is None:
                A("ERROR", "tariff", f"no row for ISO3 '{ctx.iso3}' in National_Tariff_Benchmark")
            else:
                A("OK", "tariff", f"{info['tariff']} local currency/kWh")
            if info["stove_rows"] == 0:
                A("ERROR", "stove typology", "Cookstove_Typology is empty")
            else:
                A("OK", "stove typology", f"{info['stove_rows']} stove codes")
            if info["unresolved"]:
                A("WARN", "other-specify recodes", f"{info['unresolved']} of {info['recode_rows']} rows have no suggested code (column suggested_target_code); they stay as 'other'")
            if "Code_Decisions" not in info["sheets"]:
                A("WARN", "code decisions", "Code_Decisions sheet not found (record 111/555/888 questionnaire classifications)")
            elif info["code_decisions_pending"]:
                A("WARN", "code decisions", f"{info['code_decisions_pending']} of {info['code_decisions_total']} rows in Code_Decisions are pending/undecided")
            else:
                A("OK", "code decisions", f"{info['code_decisions_total']} decided, 0 pending")
            ctx._wb_info = info
        except Exception as exc:
            A("ERROR", "workbook", f"cannot read {wb.name}: {exc}")
        # other workbook formats in the folder (ambiguity)
        others = [p for p in list(ctx.dir.glob("*.xlsx")) + list((ctx.dir / "Tools").glob("*calibration*.xlsx"))
                  + list((ctx.dir / "config").glob("*.xlsx")) if p.resolve() != wb.resolve() and "calibration" in p.name.lower()]
        if others:
            A("WARN", "other workbooks", "ignored (single workbook policy): " + ", ".join(str(p.relative_to(ctx.dir)) for p in others))

        # 5. approval
        if ctx.approval_path.exists():
            ap = json.loads(ctx.approval_path.read_text(encoding="utf-8"))
            if ap.get("sha256") == sha256(wb):
                A("OK", "approval", f"workbook approved by {ap.get('reviewer')} on {ap.get('date')}")
            else:
                A("ERROR" if require_approval else "WARN", "approval", "workbook changed since it was approved: re-review and run `approve`")
        else:
            A("ERROR" if require_approval else "WARN", "approval", "workbook has not been approved (`approve --reviewer NAME`)")

    # 6. Stata globals agree with the workbook
    g = ctx.dir / "Do-file" / "00_country_globals.do"
    if g.exists() and getattr(ctx, "_wb_info", None) and ctx._wb_info.get("tariff") is not None:
        import re
        m = re.search(r"global\s+tariff_per_kwh\s+([0-9.]+)", g.read_text(encoding="utf-8"))
        gtxt = g.read_text(encoding="utf-8")
        if "global psu_var" not in gtxt:
            A("ERROR", "stata globals", "00_country_globals.do has no psu_var (generated by an older version): run `globals`")
        if not m:
            A("ERROR", "stata globals", "00_country_globals.do has no tariff_per_kwh: run `globals`")
        elif abs(float(m.group(1)) - ctx._wb_info["tariff"]) > 1e-9:
            A("ERROR", "stata globals", f"tariff in 00_country_globals.do ({m.group(1)}) differs from workbook ({ctx._wb_info['tariff']}): run `globals`")
        else:
            A("OK", "stata globals", "consistent with workbook")
    elif not g.exists():
        A("WARN", "stata globals", "Do-file/00_country_globals.do not found: run `globals` before the Stata route")

    # WP4: warn if Stata _base_ master is older than build/harmonization do-files
    base_dta = ctx.raw_dir / f"_base_{ctx.cfg.get('master_dta', 'master.dta')}"
    if base_dta.exists():
        base_mt = base_dta.stat().st_mtime
        for _do in ("00_build_master_dataset.do", "00_country_harmonization.do"):
            _p = ctx.dir / "Do-file" / _do
            if _p.exists() and _p.stat().st_mtime > base_mt:
                A("WARN", "stata base", f"{base_dta.name} is older than Do-file/{_do}: delete/rename base to rebuild")

    ctx.write_report()
    if not quiet:
        ctx.print_findings()
    return 1 if ctx.errors() else 0


def cmd_approve(ctx: Ctx, reviewer: str) -> int:
    if not ctx.load_cfg() or not ctx.workbook.exists():
        print("✗ config or workbook missing"); return 1
    info = workbook_info(ctx.workbook, ctx.iso3)
    ap = {"workbook": ctx.workbook.name, "sha256": sha256(ctx.workbook), "reviewer": reviewer,
          "date": datetime.now().strftime("%Y-%m-%d"), "tariff_per_kwh": info["tariff"],
          "unresolved_recodes": info["unresolved"]}
    ctx.approval_path.write_text(json.dumps(ap, indent=2), encoding="utf-8")
    print(f"✓ Workbook approved by {reviewer}: {ctx.approval_path}")
    return 0


def cmd_globals(ctx: Ctx) -> int:
    if not ctx.load_cfg():
        print(f"✗ {ctx.cfg_path} not found"); return 1
    from sync_config import sync_config
    out = ctx.dir / "Do-file" / "00_country_globals.do"
    sync_config(ctx.cfg_path, out, ctx.workbook, data_dir=ctx.raw_dir)
    return 0


def cmd_build(ctx: Ctx, require_approval=False) -> int:
    if cmd_check(ctx, require_approval=require_approval, quiet=True):
        ctx.print_findings(); print("\n✗ Preflight failed: build not started."); return 1
    from mtf_builder import MTFMasterBuilder
    ctx.py_master.parent.mkdir(parents=True, exist_ok=True)
    b = MTFMasterBuilder(raw_dir=ctx.raw_dir, config_path=ctx.cfg_path, calibration_path=ctx.workbook)
    b.build_all()
    b.export_master(ctx.py_master)
    update_manifest(ctx, "python_build", {
        "master": str(ctx.py_master.relative_to(ctx.dir)), "master_sha256": sha256(ctx.py_master),
        "workbook": ctx.workbook.name, "workbook_sha256": sha256(ctx.workbook),
        "tariff_per_kwh": getattr(b, "tariff_per_kwh", None),
        "raw_files": {p.name: p.stat().st_size for p in sorted(ctx.raw_dir.glob("*.dta"))},
    })
    return 0


def cmd_indicators(ctx: Ctx) -> int:
    ctx.load_cfg()
    if not ctx.py_master.exists():
        print("✗ Python master dataset missing: run `build` first."); return 1
    m = json.loads(ctx.manifest_path.read_text(encoding="utf-8")) if ctx.manifest_path.exists() else {}
    pb = m.get("python_build", {})
    if pb.get("master_sha256") != sha256(ctx.py_master) or pb.get("workbook_sha256") != sha256(ctx.workbook):
        print("✗ Master dataset or workbook changed since `build`: run `build` again."); return 1
    from mtf_engine import MTFEngine
    eng = MTFEngine(str(ctx.py_master), str(ctx.dir / "config"))
    eng.compute_all()
    ctx.out_dir.mkdir(parents=True, exist_ok=True)
    eng.export_json(str(ctx.py_json))
    eng.export_excel(str(ctx.py_xlsx))
    update_manifest(ctx, "python_indicators", {
        "json": ctx.py_json.name, "json_sha256": sha256(ctx.py_json),
        "master_sha256": pb["master_sha256"], "workbook_sha256": pb["workbook_sha256"],
        "n_indicators": len(load_json(ctx.py_json)),
    })
    return 0


def cmd_parity(ctx: Ctx, tol=TOL, min_common=40) -> int:
    ctx.load_cfg()
    for p, n in ((ctx.stata_json, "Stata"), (ctx.py_json, "Python")):
        if not p.exists():
            print(f"✗ {n} JSON missing: {p}"); return 1
    a, b = load_json(ctx.stata_json), load_json(ctx.py_json)
    rows, common = [], 0
    for k in sorted(set(a) & set(b)):
        try:
            x, y = float(a[k]), float(b[k])
        except (TypeError, ValueError):
            continue
        common += 1
        if abs(x - y) > tol:
            rows.append((k, x, y, round(x - y, 3)))
    only_s, only_p = sorted(set(a) - set(b)), sorted(set(b) - set(a))
    ctx.out_dir.mkdir(parents=True, exist_ok=True)
    with open(ctx.out_dir / "parity_report.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["indicator", "stata", "python", "difference"])
        w.writerows(rows)
    print(f"  Common numeric indicators: {common}; mismatches > {tol}: {len(rows)}; "
          f"only in Stata: {len(only_s)}; only in Python: {len(only_p)}")
    for k, x, y, d in rows[:15]:
        print(f"    {k}: stata={x} python={y}")
    update_manifest(ctx, "parity", {"common": common, "mismatches": len(rows), "tolerance": tol,
                                    "only_in_stata": len(only_s), "only_in_python": len(only_p)})
    if any(k == "SAMPLE_SIZE" for k, _, _, _ in rows):
        print("✗ Parity failed: SAMPLE_SIZE differs between Stata and Python."); return 1
    if common < min_common:
        print(f"✗ Parity not established: only {common} comparable indicators (< {min_common})."); return 1
    return 1 if rows else 0


def _stata_manifest(ctx: Ctx):
    p = ctx.out_dir / "stata_run_manifest.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _env():
    import os
    e = dict(os.environ); e["PYTHONUTF8"] = "1"; e["PYTHONIOENCODING"] = "utf-8"
    return e


def cmd_report(ctx: Ctx, source: str, strict=False, require_approval=False) -> int:
    ctx.load_cfg()
    wb_hash = sha256(ctx.workbook) if ctx.workbook.exists() else None
    if source == "python":
        m = json.loads(ctx.manifest_path.read_text(encoding="utf-8")) if ctx.manifest_path.exists() else {}
        pi = m.get("python_indicators", {})
        if not ctx.py_json.exists() or pi.get("json_sha256") != sha256(ctx.py_json):
            print("✗ Python JSON missing or not the one recorded in the manifest: run `indicators`."); return 1
        if pi.get("workbook_sha256") != wb_hash:
            print("✗ Workbook changed after the indicators were computed: run `build` and `indicators` again."); return 1
        json_p, xlsx_p = ctx.py_json, ctx.py_xlsx
    else:
        sm = _stata_manifest(ctx)
        json_p, xlsx_p = ctx.stata_json, ctx.stata_xlsx
        if sm is None:
            print("✗ Output/stata_run_manifest.json not found: the Stata run did not complete the export stage."); return 1
        if not json_p.exists():
            print(f"✗ {json_p} missing"); return 1
        if ctx.workbook.exists() and ctx.workbook.stat().st_mtime > json_p.stat().st_mtime:
            print("✗ Workbook is newer than the Stata results: re-run the Stata pipeline."); return 1
        info = workbook_info(ctx.workbook, ctx.iso3)
        if sm.get("tariff_per_kwh") is not None and info["tariff"] is not None and abs(float(sm["tariff_per_kwh"]) - info["tariff"]) > 1e-9:
            print(f"✗ Stata used tariff {sm['tariff_per_kwh']} but the workbook says {info['tariff']}: re-run Stata."); return 1
        if str(sm.get("country", "")).lower() != ctx.country.lower():
            print(f"✗ Stata results are for '{sm.get('country')}', not '{ctx.country}'."); return 1
    if not xlsx_p.exists():
        print(f"✗ {xlsx_p} missing"); return 1
    if cmd_check(ctx, require_approval=require_approval, quiet=True):
        ctx.print_findings(); print("✗ Preflight failed: report not built."); return 1

    # Gather the template: repo copy (single source)
    template = SUITE / "MTF_Report_Template.md"
    py = sys.executable
    rc = subprocess.run([py, str(SUITE / "visualize.py"), "--base-dir", str(ctx.dir),
                         "--json", str(json_p), "--xlsx", str(xlsx_p)] + (["--strict"] if strict else []),
                        cwd=ctx.dir, env=_env()).returncode
    if rc != 0:
        print(f"✗ visualize.py failed (exit {rc})"); return rc
    extra = ctx.out_dir / "report_config_tokens.json"
    extra_tokens = {"{{SURVEY_YEAR}}": ctx.cfg.get("survey_year"), "{{CURRENCY_CODE}}": ctx.cfg.get("currency")}
    for _k, _t in (("admin1_unit_label", "{{ADMIN1_UNIT_LABEL}}"), ("admin1_unit_label_plural", "{{ADMIN1_UNIT_LABEL_PLURAL}}")):
        if ctx.cfg.get(_k):
            extra_tokens[_t] = ctx.cfg[_k]
    # Tokens for analyses beyond the base engine (computed from the Python master only; no external values)
    try:
        import pandas as _pd
        import mtf_extras
        _master = ctx.py_master_dta if hasattr(ctx, "py_master_dta") else (ctx.dir / "Data" / "py_master" / ctx.cfg["master_dta"])
        if Path(_master).exists():
            _df = _pd.read_stata(_master, convert_categoricals=False).copy()
            extra_tokens.update(mtf_extras.build_tokens(_df, float(ctx.cfg.get("usd_rate", 0)) or float("nan"), ctx.cfg.get("currency", "")))
            extra_tokens.update(mtf_extras.binding_tokens(_df))
            extra_tokens.update(mtf_extras.cooking_tokens(_df))
            extra_tokens.update(mtf_extras.gender_tokens(_df))
            extra_tokens.update(mtf_extras.credit_tokens(_df))
            extra_tokens.update(mtf_extras.county_annex_tokens(_df, ctx.cfg.get("admin1_labels")))
            try:
                extra_tokens.update(mtf_extras.stove_table_tokens(_df, ctx.workbook))
            except Exception as _se:
                print(f"  [!] stove table skipped: {_se}")
            try:
                extra_tokens.update(mtf_extras.tariff_tokens(_df, ctx.workbook, ctx.iso3, float(ctx.cfg.get("usd_rate", 0)) or float("nan")))
            except Exception as _te:
                print(f"  [!] tariff tokens skipped: {_te}")
            extra_tokens.update(mtf_extras.sampling_tokens(_df, ctx.dir / "config" / "report_text"))
            print(f"  extras: {len(extra_tokens)} tokens computed from {Path(_master).name}")
        else:
            print(f"  [!] extras skipped: {_master} not found (run `build`)")
    except Exception as _e:  # never silent
        print(f"  [!] extras failed: {_e}")
    extra.write_text(json.dumps(extra_tokens, indent=2), encoding="utf-8")
    rc = subprocess.run([py, str(SUITE / "inject_report.py"), "--base-dir", str(ctx.dir), "--country", ctx.country,
                         "--json", str(json_p), "--template", str(template), "--no-companion", "--extra-json", str(extra)] + (["--strict"] if strict else []),
                        cwd=ctx.dir, env=_env()).returncode
    if rc != 0:
        print(f"✗ inject_report.py failed (exit {rc})"); return rc
    update_manifest(ctx, "report", {"source": source, "json": json_p.name, "json_sha256": sha256(json_p), "strict": strict,
                                    "workbook_sha256": wb_hash})
    print(f"✓ Report built from the {source} results. QA files: Output/QA_chart_status.csv, Output/QA_missing_indicators.csv")
    return 0


# ───────────────────────── report lint (template + rendered report) ─────────────────────────
OTHER_COUNTRY_TERMS = ["Guinea-Bissau", "Bijag", "Namibia", "Nigeria", "Mozambique", "Mali ", "Gambia", "Bissau",
                       "Instituto Nacional de Estat", "NamPower", "Eletricidade"]
LEFTOVER_MARKERS = ["COORDINATOR ACTION", "ACTION REQUIRED", "AUTO-GENERATED", "TODO", "TBD", "[PLACEHOLDER"]
_NUM_PAT = None


def _lint_literal_numbers(text: str):
    """Numbers typed directly in the prose (not produced by a {{TOKEN}}). Returns [(line_no, snippet)]."""
    import re
    global _NUM_PAT
    if _NUM_PAT is None:
        _NUM_PAT = re.compile(r"(?<![\w.])(?:[<>~≈≥≤]?\s?[US$]*\d[\d,]*\.?\d*\s?(?:%|pp|percentage points|kWh|LRD|USD|US\$|hours?|minutes?|households|million|billion)|\d+\.\d+)(?![\w])")
    out, in_comment, in_code, allow = [], False, False, False
    for i, line in enumerate(text.splitlines(), 1):
        if "lint:end" in line: allow = False; continue
        if "lint:allow-literals" in line: allow = True; continue
        if allow: continue
        if "<!--" in line: in_comment = True
        if in_comment:
            if "-->" in line: in_comment = False
            continue
        if line.strip().startswith("```"): in_code = not in_code; continue
        if in_code or line.lstrip().startswith("#") or line.lstrip().startswith("!["): continue
        t = re.sub(r"\{\{[^}]*\}\}", " ", line)                              # tokens
        t = re.sub(r"(?i)\b(table|figure|fig\.|box|chapter|section|annex|appendix)\s+[A-Z]?\d+(\.\d+)*[A-Z]?", " ", t)
        t = re.sub(r"\b(19|20)\d\d\b", " ", t)                                 # years
        t = re.sub(r"\bTier\s*\d(\s*[-–]\s*\d)?", " ", t)                      # tier labels
        t = re.sub(r"\b\d+(\.\d+)*\.\s", " ", t)                              # list/section numbers
        t = re.sub(r"\bSDG\s*\d+(\.\d+)*", " ", t)
        for m in _NUM_PAT.finditer(t):
            out.append((i, m.group(0).strip() + "  |  " + line.strip()[:110]))
    return out


def cmd_lint_report(ctx: Ctx, target: str = "template", extra_terms=None) -> int:
    """Refuse templates/reports that carry typed-in numbers, other-country text, or unfilled placeholders."""
    import re
    ctx.load_cfg()
    paths = {"template": SUITE / "MTF_Report_Template.md", "report": ctx.out_dir / f"MTF_{ctx.country}_Report.md"}
    p = paths[target]
    if not p.exists():
        print(f"✗ {p} not found"); return 1
    text = p.read_text(encoding="utf-8")
    own = ctx.country.lower()
    terms = [t for t in OTHER_COUNTRY_TERMS if own not in t.lower() and t.lower().strip() not in own] + list(extra_terms or []) + list(ctx.cfg.get("lint_forbidden_terms", []) or [])
    errs, warns = [], []
    body = re.sub(r"<!--.*?-->", "", text, flags=re.S) if target == "template" else text
    for i, line in enumerate(text.splitlines(), 1):
        for t in terms:
            if t.lower() in line.lower(): errs.append((i, f"other-country/forbidden text '{t}'"))
        for m in LEFTOVER_MARKERS:
            if m in line and not (target == "template" and line.strip().startswith(("<!--", "-->", "{{")) and False):
                errs.append((i, f"leftover marker '{m}'"))
    if target == "report":
        _nc = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
        for i, line in enumerate(_nc.splitlines(), 1):
            for tok in re.findall(r"\{\{[^}]*\}\}", line): errs.append((i, f"unfilled placeholder {tok}"))
            if re.search(r"\bnan\b|\binf\b|None%|\bN/A%", line): errs.append((i, "nan/inf/None value in text"))
    else:
        for i, snip in _lint_literal_numbers(text): errs.append((i, f"typed-in number: {snip}"))
    seen = set(); 
    print(f"lint-report ({target}): {p.name}")
    for ln, msg in errs:
        if (ln, msg) in seen: continue
        seen.add((ln, msg)); print(f"  line {ln}: {msg}")
    print(f"{'✗' if errs else '✓'} {len(seen)} issue(s)")
    (ctx.out_dir / f"lint_{target}.csv").parent.mkdir(parents=True, exist_ok=True)
    with open(ctx.out_dir / f"lint_{target}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["line", "issue"]); [w.writerow(r) for r in sorted(seen)]
    return 1 if errs else 0


def cmd_run(ctx: Ctx, source: str, strict: bool, require_approval: bool) -> int:
    steps = [("check", lambda: cmd_check(ctx, require_approval)), ("build", lambda: cmd_build(ctx, require_approval)),
             ("indicators", lambda: cmd_indicators(ctx))]
    for name, fn in steps:
        print(f"\n=== {name} ===")
        if fn():
            print(f"\n✗ Stopped at '{name}'."); return 1
    if ctx.stata_json.exists() and _stata_manifest(ctx):
        print("\n=== parity ===")
        if cmd_parity(ctx):
            print("\n✗ Stopped at 'parity' (Stata and Python disagree). Fix before reporting."); return 1
    print("\n=== report ===")
    return cmd_report(ctx, source, strict, require_approval)


def main():
    ap = argparse.ArgumentParser(description="ESMAP MTF country-run orchestrator")
    ap.add_argument("--country-dir", default=".", help="Country folder (default: current directory)")
    ap.add_argument("--calibration", default=None, help="Override workbook path (default: config/MTF_<Country>_Calibration.xlsx)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("--require-approval", action="store_true")
    a = sub.add_parser("approve"); a.add_argument("--reviewer", required=True)
    sub.add_parser("globals")
    b = sub.add_parser("build"); b.add_argument("--require-approval", action="store_true")
    sub.add_parser("indicators")
    p = sub.add_parser("parity"); p.add_argument("--tolerance", type=float, default=TOL)
    r = sub.add_parser("report"); r.add_argument("--source", choices=["python", "stata"], required=True)
    r.add_argument("--strict", action="store_true"); r.add_argument("--require-approval", action="store_true")
    lr = sub.add_parser("lint-report"); lr.add_argument("--target", choices=["template", "report"], default="template")
    u = sub.add_parser("run"); u.add_argument("--source", choices=["python", "stata"], default="python")
    u.add_argument("--strict", action="store_true"); u.add_argument("--require-approval", action="store_true")
    args = ap.parse_args()
    ctx = Ctx(args.country_dir, args.calibration)
    ctx.load_cfg()
    if args.cmd == "check":
        rc = cmd_check(ctx, args.require_approval)
    elif args.cmd == "approve":
        rc = cmd_approve(ctx, args.reviewer)
    elif args.cmd == "globals":
        rc = cmd_globals(ctx)
    elif args.cmd == "build":
        rc = cmd_build(ctx, args.require_approval)
    elif args.cmd == "indicators":
        rc = cmd_indicators(ctx)
    elif args.cmd == "parity":
        rc = cmd_parity(ctx, args.tolerance)
    elif args.cmd == "report":
        rc = cmd_report(ctx, args.source, args.strict, args.require_approval)
    elif args.cmd == "lint-report":
        rc = cmd_lint_report(ctx, args.target)
    else:
        rc = cmd_run(ctx, args.source, args.strict, args.require_approval)
    sys.exit(rc)


if __name__ == "__main__":
    main()
