**************************************************************************
*  MTF_Master.do - ESMAP MTF country pipeline (Stata track)              *
*                                                                        *
*  Run from the COUNTRY folder (WBG_DEV/DATA/<Country>), or set           *
*      global mtf_country_dir "<path to country folder>"                  *
*      global mtf_repo        "<path to esmap-mtf-pipeline clone>"        *
*  before running. No user names or machine paths are used here.         *
*                                                                        *
*  Layout expected:                                                      *
*      <Country>/Data   raw modules   (master dataset is built in         *
*                                      Data/wip_hh)                       *
*      <Country>/config/country_config.yaml                              *
*      <Country>/config/MTF_<Country>_Calibration.xlsx                   *
*      <Country>/Do-file/00_country_globals.do  (python mtf.py globals)  *
*                                                                        *
*  Every required stage stops the run (exit 601) if its file is missing. *
*  Nothing is skipped silently.                                          *
**************************************************************************

clear all
set more off
set maxvar 10000

*==============================================================================*
*  1. PATHS (no usernames, no hard-coded machines)                             *
*==============================================================================*
if "$mtf_country_dir" != "" {
    global user "$mtf_country_dir"
}
else {
    global user "`c(pwd)'"
}
* If Stata was started inside <Country>/Do-file (e.g. via doedit), step up to the country folder.
capture confirm file "$user/config/country_config.yaml"
if _rc {
    capture confirm file "$user/../config/country_config.yaml"
    if !_rc {
        quietly cd "$user/.."
        global user "`c(pwd)'"
    }
}
local data_ok = 0
capture confirm file "$user/config/country_config.yaml"
if !_rc local data_ok = 1
if `data_ok' == 0 {
    di as error "Country folder not recognised: $user (no config/country_config.yaml)."
    di as error "cd into the country folder, or set: global mtf_country_dir ""<folder>"""
    exit 601
}

global raw_hh    "$user/Data"
global wip_hh    "$user/Data/wip_hh"
global clean     "$user/Data/clean"
global output    "$user/Output"
global out_sl    "$output"
global scripts   "$user/Do-file"
global tools     "$user/config"

* Pipeline do-files: country Do-file folder first, then the repo clone
capture confirm file "$scripts/01_setup.do"
if _rc {
    if "$mtf_repo" != "" {
        capture confirm file "$mtf_repo/stata_pipeline/Do-file/01_setup.do"
        if !_rc global scripts "$mtf_repo/stata_pipeline/Do-file"
    }
}
capture confirm file "$scripts/01_setup.do"
if _rc {
    di as error "Pipeline do-files not found. Copy stata_pipeline/Do-file into $user/Do-file or set global mtf_repo."
    exit 601
}

capture mkdir "$wip_hh"
capture mkdir "$clean"
capture mkdir "$output"
capture mkdir "$output/log"
capture mkdir "$output/charts"

*==============================================================================*
*  2. COUNTRY GLOBALS (generated from config + workbook; never edited by hand) *
*==============================================================================*
capture confirm file "$user/Do-file/00_country_globals.do"
if _rc {
    di as error "$user/Do-file/00_country_globals.do not found."
    di as error "Run:  python mtf.py --country-dir ""$user"" globals"
    exit 601
}
do "$user/Do-file/00_country_globals.do"
foreach g in country country_iso3 master_dta tariff_per_kwh psu_var {
    if "${`g'}" == "" {
        di as error "Global `g' is empty after 00_country_globals.do. Re-run: python mtf.py globals"
        exit 601
    }
}

* Optional toggles (default: policy modules on; harmonization required)
if "$run_enhancements" == "" global run_enhancements 1
if "$harmonization_required" == "" global harmonization_required 1

*==============================================================================*
*  3. LOG                                                                      *
*==============================================================================*
capture log close master_log
local log_date : display %tdCCYYNNDD date("`c(current_date)'", "DMY")
capture log close _all
capture log using "$output/log/MTF_${country}_Master_`log_date'.log", name(master_log) text replace
if _rc {
    * The day's log is locked (open in an editor/viewer or another Stata session): use a time-stamped name.
    local log_time = subinstr("`c(current_time)'", ":", "", .)
    di as error "Log file busy (rc=`=_rc'); writing to a time-stamped log instead."
    log using "$output/log/MTF_${country}_Master_`log_date'_`log_time'.log", name(master_log) text replace
}

di "========================================================================"
di "  ESMAP MTF Master Pipeline (Stata track)"
di "  Country:          $country ($country_iso3), wave $survey_year"
di "  Master dataset:   $master_dta"
di "  Tariff:           $tariff_per_kwh $tariff_currency per kWh"
di "  Country folder:   $user"
di "  Do-files:         $scripts"
di "  Started:          `c(current_date)' `c(current_time)'"
di "========================================================================"

* Remove stale results so a failed run can never be mistaken for a new one
global qa_cs_sfty ""
capture erase "$output/QA_assumptions.csv"
capture erase "$output/stata_run_manifest.json"
capture erase "$output/mtf_report_values.json"

*==============================================================================*
*  4. PIPELINE                                                                 *
*==============================================================================*
* [0] Clean base master. Stages 1-6 add variables to the master and save it, so a second run on the
*     same file would fail ("variable already defined"). We therefore keep a base copy
*     (raw build + harmonization) and restore it at the start of every run.
*     To force a rebuild from the raw modules: global mtf_rebuild 1  (or remove the _base file).
global base_master "$wip_hh/_base_$master_dta"
if "$mtf_rebuild" == "" global mtf_rebuild 0
capture confirm file "$base_master"
local do_build = 1
if _rc == 0 & $mtf_rebuild == 0 {
    di "--> [Stage 0] Restoring clean base master (no rebuild): $base_master"
    copy "$base_master" "$wip_hh/$master_dta", replace
    * A base master built with a different sampling-unit setting is stale: rebuild it.
    quietly use "$wip_hh/$master_dta", clear
    local base_psu : char _dta[psu_var]
    if "`base_psu'" == "$psu_var" local do_build = 0
    else di as error "Base master was built with psu_var '`base_psu'' (config now '$psu_var'): rebuilding from raw modules."
}

if `do_build' == 0 {
    di "--> [Stage 0] Base master is current."
}
else {
    di "--> [Stage 0] Building master dataset from raw modules (overwrites $wip_hh/$master_dta)..."
    do "$scripts/00_build_master_dataset.do"
    capture confirm file "$wip_hh/$master_dta"
    if _rc {
        di as error "Master dataset was not created: $wip_hh/$master_dta"
        exit 601
    }

    * [0b] Country harmonization (education, stove/fuel recodes). REQUIRED unless disabled.
    capture confirm file "$scripts/00_country_harmonization.do"
    if _rc {
        if $harmonization_required == 1 {
            di as error "00_country_harmonization.do not found in $scripts."
            di as error "Without it, education and other-specify recodes are not applied (silent zeros)."
            di as error "Provide the file, or set 'global harmonization_required 0' to run without it (logged)."
            exit 601
        }
        di as error "WARNING: running WITHOUT country harmonization (harmonization_required = 0)."
    }
    else {
        di "--> [Stage 0b] Country harmonization..."
        * Harmonization works on the dataset in memory and saves it back: load the master first.
        use "$wip_hh/$master_dta", clear
        foreach v in SEC_A1_Q7 SEC_A1_Q8 {
            capture confirm variable `v'
            if _rc {
                di as error "Master dataset lacks `v' (needed for education harmonization)."
                exit 111
            }
        }
        do "$scripts/00_country_harmonization.do"
    }
    * Snapshot the clean base for later runs
    copy "$wip_hh/$master_dta" "$base_master", replace
    di "--> Base master saved: $base_master"
}

local stages 01_setup 02_elec_attributes 03_elec_aggregate 04_cooking_attributes 05_cooking_aggregate
foreach st of local stages {
    capture confirm file "$scripts/`st'.do"
    if _rc {
        di as error "Required stage missing: $scripts/`st'.do"
        exit 601
    }
}
if $run_enhancements == 1 {
    capture confirm file "$scripts/06_analytical_enhancements.do"
    if _rc {
        di as error "Required stage missing: $scripts/06_analytical_enhancements.do"
        exit 601
    }
}
capture confirm file "$scripts/07_export.do"
if _rc {
    di as error "Required stage missing: $scripts/07_export.do"
    exit 601
}

di _newline "--> [Stage 1] Survey setup..."
do "$scripts/01_setup.do"
di _newline "--> [Stage 2] Electricity attributes..."
do "$scripts/02_elec_attributes.do"
di _newline "--> [Stage 3] Electricity aggregate..."
do "$scripts/03_elec_aggregate.do"
di _newline "--> [Stage 4] Cooking attributes..."
do "$scripts/04_cooking_attributes.do"
di _newline "--> [Stage 5] Cooking aggregate..."
do "$scripts/05_cooking_aggregate.do"
if $run_enhancements == 1 {
    di _newline "--> [Stage 6] Policy modules..."
    do "$scripts/06_analytical_enhancements.do"
}
di _newline "--> [Stage 7] Export tables, JSON and run manifest..."
do "$scripts/07_export.do"

capture confirm file "$output/stata_run_manifest.json"
if _rc {
    di as error "Export stage did not write stata_run_manifest.json: results are NOT valid."
    exit 601
}

*==============================================================================*
*  5. REPORT (Python side-car, gated by mtf.py: stale/tariff/country checks)   *
*==============================================================================*
capture erase "$output/QA_chart_status.csv"
* The report is NOT launched from inside Stata: a Python child process started by
* Stata's shell can be killed by Windows (exit 3221225786 = Ctrl-C signal). Run it in PowerShell:
di _newline "--> NEXT (PowerShell, from the mtf_repo folder):"
di `"      python mtf.py --country-dir "$user" report --source stata"'
di `"      python mtf.py --country-dir "$user" parity"'

di _newline "========================================================================"
di "  STATA TRACK COMPLETE"
di "  Excel:    $output/MTF_${country}_Summary.xlsx"
di "  JSON:     $output/mtf_report_values.json"
di "  Manifest: $output/stata_run_manifest.json"
di "  Finished: `c(current_date)' `c(current_time)'"
di "========================================================================"

log close master_log
