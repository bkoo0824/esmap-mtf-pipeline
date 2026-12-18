# MTF country workflow (v2)

One working copy per country: `WBG_DEV/DATA/<Country>/`. Run code from the repo clone, pointing at the country folder, so no stale code copies are used.

```
<Country>/Data/              raw Survey Solutions modules (never committed to git)
<Country>/Data/wip_hh/       Stata master dataset
<Country>/Data/py_master/    Python master dataset
<Country>/config/country_config.yaml
<Country>/config/MTF_<Country>_Calibration.xlsx   unified 5-sheet workbook (the only workbook)
<Country>/Do-file/00_country_globals.do           generated, never edited by hand
<Country>/Output/            results, QA files, manifests
```

## Sequence

1. Put the raw modules in `Data/`, write `config/country_config.yaml` (check questionnaire `SEC_B_Q16` for any "cannot get credit" code and formal credit institution codes, setting `credit_no_access_codes` and `credit_formal_codes` accordingly), and complete the workbook (metadata, `Cookstove_Typology`, `Other_Specify_Recodes`, `Code_Decisions` for `111`/`555`/`888`, tariff row).
2. `python mtf.py --country-dir <Country> check` - preflight. Errors stop the run; `Output/preflight_report.csv` lists every finding.
3. `python mtf.py --country-dir <Country> approve --reviewer "<Name>"` - records the workbook hash. If the workbook changes later, `--require-approval` runs fail until it is re-approved.
4. `python mtf.py --country-dir <Country> globals` - writes `Do-file/00_country_globals.do` from config + workbook (tariff comes from the workbook).
5. Python track: `build` -> `indicators`. Stata track: in Stata, `global mtf_repo "<clone>"`, `cd` to the country folder, `do Do-file/MTF_Master.do`.
6. `python mtf.py --country-dir <Country> parity` - compares the Stata and Python JSON (tolerance 0.15). Fewer than 40 comparable indicators counts as not established.
7. `python mtf.py --country-dir <Country> report --source stata|python [--strict]` - refuses stale or mismatched inputs (workbook newer than results, tariff differs, wrong country, missing manifest).
8. Shortcut for the Python route: `python mtf.py --country-dir <Country> run`.

## Guarantees

- No default country, tariff or fallback numbers. A missing input is an error at preflight, or "n/a" plus a row in `QA_missing_indicators.csv` / `QA_chart_status.csv` (`--strict` turns these into a non-zero exit).
- Every run writes a manifest (`Output/run_manifest.json`, `Output/stata_run_manifest.json`) with hashes, tariff, country and code commit.
- The Stata master stops (exit 601) on any missing required stage, including country harmonization (`global harmonization_required 0` to waive, logged).

## Known gaps (later rounds)

- Python track cannot yet produce about 25 report values (SHARE_*, WTP price splits, stacking, HR_*, SOLAR_PRIMARY_*) or 10 of 19 charts; they appear as n/a, not as invented numbers.
- The unified workbook has no education / stove-fuel sheets, so country harmonization still lives in `00_country_harmonization.do`.
- Stata changes in this round have not been executed (no Stata licence in the build environment).

## Repo & Template Rules

- **CI mirror pairs**: Whenever `interactive_suite/visualize.py`, `interactive_suite/inject_report.py`, or `interactive_suite/MTF_Report_Template.md` changes, copy the updated file to `stata_pipeline/scripts/visualize.py`, `stata_pipeline/scripts/inject_report.py`, and `stata_pipeline/MTF_Report_Template.md` before committing (CI enforces exact parity).
- **Report structure consistency**: Country reports target policymakers (no separate policy brief) and preserve the Guinea-Bissau chapter/table structure. Put country-specific narrative blocks in `config/report_text/*.md` (e.g. `sampling_summary.md`, `sampling_annex.md`); when data for a table/section is absent, render an explicit `n/a` or notice rather than dropping the section silently.
