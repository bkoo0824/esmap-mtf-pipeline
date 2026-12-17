"""Orchestrator (mtf.py) gate tests. Fictional 'Testland'; no real survey data."""
import json
import shutil
import sys
from pathlib import Path

import openpyxl
import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
import mtf  # noqa: E402

STD = REPO / "config" / "mtf_calibration_standard.xlsx"


def _make_country(tmp_path, iso3="TST", country="Testland", tariff=10.0, with_admin=True):
    d = tmp_path / country
    (d / "config").mkdir(parents=True)
    (d / "Data").mkdir()
    (d / "config" / "country_config.yaml").write_text(
        f'country: "{country}"\ncountry_iso3: "{iso3}"\nsurvey_year: 2024\n'
        f'master_dta: "m.dta"\ncurrency: "TTT"\npsu_var: "SEC_A_Q06"\nraw_modules:\n  admin_info:\n    primary: "admin_info.dta"\n'
        f'    fallbacks: []\n  hhroster:\n    primary: "roster.dta"\n    fallbacks: []\n', encoding="utf-8")
    wb = openpyxl.load_workbook(STD)
    ws = wb["Instructions_&_Metadata"]
    for row in ws.iter_rows():
        if row[0].value == "Country Name":
            row[1].value = country
        if row[0].value == "Country ISO3 Code":
            row[1].value = iso3
    t = wb["National_Tariff_Benchmark"]
    t.append([country, iso3, "TTT", "TestUtil", 30, tariff])
    wb.save(d / "config" / f"MTF_{country}_Calibration.xlsx")
    if with_admin:
        import pandas as pd
        pd.DataFrame({"interview__id": ["a", "b"], "SEC_A_Q01": [1, 2], "SEC_A_Q06": [1, 2]}).to_stata(d / "Data" / "admin_info.dta")
        pd.DataFrame({"interview__id": ["a", "b"]}).to_stata(d / "Data" / "roster.dta")
    return d


def test_check_fails_without_config(tmp_path):
    ctx = mtf.Ctx(str(tmp_path))
    assert mtf.cmd_check(ctx) == 1


def test_check_fails_when_critical_module_missing(tmp_path):
    d = _make_country(tmp_path, with_admin=False)
    ctx = mtf.Ctx(str(d)); ctx.load_cfg()
    assert mtf.cmd_check(ctx, quiet=True) == 1
    assert any(f[1] == "module admin_info" for f in ctx.errors())


def test_check_passes_on_good_country(tmp_path):
    d = _make_country(tmp_path)
    ctx = mtf.Ctx(str(d)); ctx.load_cfg()
    assert mtf.cmd_check(ctx, quiet=True) == 0
    assert (d / "Output" / "preflight_report.csv").exists()


def test_missing_tariff_row_is_error(tmp_path):
    d = _make_country(tmp_path, iso3="ZZZ")
    # tariff row for ZZZ exists; change the config ISO so no row matches
    cfg = d / "config" / "country_config.yaml"
    cfg.write_text(cfg.read_text().replace('"ZZZ"', '"QQQ"'))
    ctx = mtf.Ctx(str(d)); ctx.load_cfg()
    assert mtf.cmd_check(ctx, quiet=True) == 1
    assert any(f[1] == "tariff" for f in ctx.errors())


def test_template_for_other_country_is_error(tmp_path):
    d = _make_country(tmp_path)
    wb = d / "config" / "MTF_Testland_Calibration.xlsx"
    w = openpyxl.load_workbook(wb)
    for row in w["Instructions_&_Metadata"].iter_rows():
        if row[0].value == "Country Name":
            row[1].value = "Guinea-Bissau"
    w.save(wb)
    ctx = mtf.Ctx(str(d)); ctx.load_cfg()
    assert mtf.cmd_check(ctx, quiet=True) == 1


def test_approval_hash_detects_change(tmp_path):
    d = _make_country(tmp_path)
    ctx = mtf.Ctx(str(d)); ctx.load_cfg()
    assert mtf.cmd_approve(ctx, "Reviewer") == 0
    assert mtf.cmd_check(ctx, require_approval=True, quiet=True) == 0
    w = openpyxl.load_workbook(ctx.workbook)
    w["Cookstove_Typology"].append(["x"])
    w.save(ctx.workbook)
    assert mtf.cmd_check(ctx, require_approval=True, quiet=True) == 1
    assert mtf.cmd_check(ctx, require_approval=False, quiet=True) == 0  # warning only


def test_parity_detects_mismatch_and_too_few(tmp_path):
    d = _make_country(tmp_path)
    ctx = mtf.Ctx(str(d)); ctx.load_cfg()
    (d / "Output").mkdir(exist_ok=True)
    a = {f"K{i}": float(i) for i in range(60)}
    b = dict(a)
    ctx.stata_json.write_text(json.dumps(a)); ctx.py_json.write_text(json.dumps(b))
    assert mtf.cmd_parity(ctx) == 0
    b["K5"] = 99.0
    ctx.py_json.write_text(json.dumps(b))
    assert mtf.cmd_parity(ctx) == 1
    ctx.stata_json.write_text(json.dumps({"K1": 1.0})); ctx.py_json.write_text(json.dumps({"K1": 1.0}))
    assert mtf.cmd_parity(ctx) == 1  # too few comparable indicators: not "passed"


def test_report_refuses_stale_python_results(tmp_path):
    d = _make_country(tmp_path)
    ctx = mtf.Ctx(str(d)); ctx.load_cfg()
    (d / "Output").mkdir(exist_ok=True)
    ctx.py_json.write_text("{}"); ctx.py_xlsx.write_bytes(b"x")
    # no manifest recorded -> refuse
    assert mtf.cmd_report(ctx, "python") == 1


def test_report_refuses_stata_without_manifest(tmp_path):
    d = _make_country(tmp_path)
    ctx = mtf.Ctx(str(d)); ctx.load_cfg()
    (d / "Output").mkdir(exist_ok=True)
    ctx.stata_json.write_text("{}"); ctx.stata_xlsx.write_bytes(b"x")
    assert mtf.cmd_report(ctx, "stata") == 1


def test_report_refuses_stata_tariff_mismatch(tmp_path):
    d = _make_country(tmp_path, tariff=10.0)
    ctx = mtf.Ctx(str(d)); ctx.load_cfg()
    (d / "Output").mkdir(exist_ok=True)
    ctx.stata_json.write_text("{}"); ctx.stata_xlsx.write_bytes(b"x")
    (d / "Output" / "stata_run_manifest.json").write_text(
        json.dumps({"country": "Testland", "tariff_per_kwh": 2.7072}))
    import os, time
    t = time.time() + 5
    os.utime(ctx.stata_json, (t, t))
    assert mtf.cmd_report(ctx, "stata") == 1
