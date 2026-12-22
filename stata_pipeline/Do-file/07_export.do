
	**************************************************************************
	*  07_export.do                                                          *
	*  Namibia MTF Pipeline — Weighted Tables → Excel + JSON                *
	*                                                                        *
	*  Survey design: svyset already declared in 01_setup.do                *
	*  Output Excel: $out_sl/MTF_Namibia_Summary.xlsx (5 sheets)            *
	*    Sheet 1: Electricity_Tiers    — National + Urban/Rural             *
	*    Sheet 2: Cooking_Tiers        — National + Urban/Rural             *
	*    Sheet 3: Disagg_UrbanRural    — All indicators × Urban/Rural       *
	*    Sheet 4: Disagg_Quintile      — All indicators × Q1–Q5             *
	*    Sheet 5: Disagg_Gender        — All indicators × MHH/FHH           *
	*  Output JSON: $out_sl/mtf_report_values.json (placeholder key-values) *
	**************************************************************************

	* This file must be run from MTF_Master.do (paths and country globals come from there).
	* No country-specific fallback paths are assumed.
	if "$wip_hh" == "" | "$out_sl" == "" | "$country" == "" {
		di as error "07_export.do must be run through MTF_Master.do: path or country globals are not set."
		exit 601
	}

	use "$wip_hh/$master_dta", clear
	set more off

	* Declare survey design (strata = Region × Locality, PSU = EA)
	capture confirm variable psu_id
	if _rc {
		capture confirm variable SEC_A_Q07
		if !_rc egen psu_id = group(SEC_A_Q07)
		else {
			capture confirm variable SEC_A_Q06
			if !_rc egen psu_id = group(SEC_A_Q06)
			else {
				capture confirm variable SEC_A_Q05
				if !_rc egen psu_id = group(SEC_A_Q05)
				else gen psu_id = _n
			}
		}
		lab var psu_id "Primary Sampling Unit (Numeric EA ID)"
	}

	capture confirm variable strata_id
	if _rc gen strata_id = 1

	svyset psu_id [pw=hh_wt], strata(strata_id) singleunit(centered)

	* Output path
	local fn_excel = cond("$country" != "", "MTF_${country}_Summary.xlsx", "MTF_Summary.xlsx")
	local xls "$out_sl/`fn_excel'"
	local json_out "$out_sl/mtf_report_values.json"

	*===========================================================================
	*  HELPER MACRO: Run svy:tabulate and store percent matrix
	*  Usage: svy_pct varname [subgroup_condition] matrix_name
	*===========================================================================

	* We store all computed scalars in a local list and write JSON at the end.
	* Each scalar is named: json_PLACEHOLDER

	*===========================================================================
	*  SHEET 1: ELECTRICITY TIERS
	*===========================================================================

	putexcel set "`xls'", sheet("Electricity_Tiers") replace

	* Row headers
	putexcel A1 = "Electricity Tier"    B1 = "National (%)"  C1 = "Urban (%)"  D1 = "Rural (%)"
	forval t = 0/5 {
		putexcel A`=`t'+2' = "Tier `t'"
	}
	putexcel A8   = "Access (Tier 1+)"
	putexcel A9   = "High Access (Tier 4+)"
	putexcel A10  = "Grid Connected"
	putexcel A11  = "Off-grid Solar"

	forval t = 0/5 {
		capture drop elc_t`t'
		gen byte elc_t`t' = (elc_aggr_tier == `t') if elc_aggr_tier != .
	}
	capture drop elc_t45
	capture drop grid_hh
	capture drop solar_hh
	gen byte elc_t45 = (elc_aggr_tier >= 4) if elc_aggr_tier != .
	gen byte grid_hh  = (elec_tech_type == 1)
	gen byte solar_hh = inlist(elec_tech_type, 4, 5, 6)

	* National
	svy: mean elc_t0 elc_t1 elc_t2 elc_t3 elc_t4 elc_t5 elec_access elc_t45 grid_hh solar_hh
	forval t = 0/5 {
		local val = e(b)[1, `t'+1] * 100
		putexcel B`=`t'+2' = `val'
		scalar json_ELEC_T`t'_NAT = `val'
	}
	putexcel B8  = (e(b)[1,7] * 100)
	putexcel B9  = (e(b)[1,8] * 100)
	putexcel B10 = (e(b)[1,9] * 100)
	putexcel B11 = (e(b)[1,10] * 100)
	scalar json_ELEC_ACC_NAT  = e(b)[1,7] * 100
	scalar json_ELEC_T45_NAT  = e(b)[1,8] * 100
	scalar json_GRID_ACC_NAT  = e(b)[1,9] * 100
	scalar json_SOLAR_ACC_NAT = e(b)[1,10] * 100

	* Urban
	svy, subpop(if loc_urban_rural == 1): mean elc_t0 elc_t1 elc_t2 elc_t3 elc_t4 elc_t5 elec_access elc_t45 grid_hh solar_hh
	forval t = 0/5 {
		local val = e(b)[1, `t'+1] * 100
		putexcel C`=`t'+2' = `val'
		scalar json_ELEC_T`t'_URB = `val'
	}
	putexcel C8  = (e(b)[1,7] * 100)
	putexcel C9  = (e(b)[1,8] * 100)
	putexcel C10 = (e(b)[1,9] * 100)
	putexcel C11 = (e(b)[1,10] * 100)
	scalar json_ELEC_ACC_URB  = e(b)[1,7] * 100
	scalar json_ELEC_T45_URB  = e(b)[1,8] * 100
	scalar json_GRID_ACC_URB  = e(b)[1,9] * 100
	scalar json_SOLAR_ACC_URB = e(b)[1,10] * 100

	* Rural
	svy, subpop(if loc_urban_rural == 2): mean elc_t0 elc_t1 elc_t2 elc_t3 elc_t4 elc_t5 elec_access elc_t45 grid_hh solar_hh
	forval t = 0/5 {
		local val = e(b)[1, `t'+1] * 100
		putexcel D`=`t'+2' = `val'
		scalar json_ELEC_T`t'_RUR = `val'
	}
	putexcel D8  = (e(b)[1,7] * 100)
	putexcel D9  = (e(b)[1,8] * 100)
	putexcel D10 = (e(b)[1,9] * 100)
	putexcel D11 = (e(b)[1,10] * 100)
	scalar json_ELEC_ACC_RUR  = e(b)[1,7] * 100
	scalar json_ELEC_T45_RUR  = e(b)[1,8] * 100
	scalar json_GRID_ACC_RUR  = e(b)[1,9] * 100
	scalar json_SOLAR_ACC_RUR = e(b)[1,10] * 100

	putexcel save


	*===========================================================================
	*  SHEET 2: COOKING TIERS
	*===========================================================================

	putexcel set "`xls'", sheet("Cooking_Tiers") modify

	putexcel A1 = "Cooking MECS Tier"  B1 = "National (%)"  C1 = "Urban (%)"  D1 = "Rural (%)"
	forval t = 0/5 {
		putexcel A`=`t'+2' = "Tier `t'"
	}
	putexcel A8  = "MECS Modern (Tier 4–5)"
	putexcel A9  = "MECS Transitional (Tier 2–3)"
	putexcel A10 = "Three-stone / Open Fire"
	putexcel A11 = "Clean Fuel Stove (LPG/Elec)"

	forval t = 0/5 {
		capture drop cs_t`t'
		gen byte cs_t`t' = (cs_aggr_tier == `t') if cs_aggr_tier != .
	}
	capture drop threestone_hh cleanstove_hh
	gen byte threestone_hh = inlist(mainstove, 1, 2)
	gen byte cleanstove_hh = inlist(mainstove, 4, 5, 6, 7, 8)

	foreach loc in NAT URB RUR {
		if "`loc'" == "NAT" local cond ""
		if "`loc'" == "URB" local cond "subpop(if loc_urban_rural == 1)"
		if "`loc'" == "RUR" local cond "subpop(if loc_urban_rural == 2)"
		local col = cond("`loc'" == "NAT", "B", cond("`loc'" == "URB", "C", "D"))

		if "`cond'" == "" svy: mean cs_t0 cs_t1 cs_t2 cs_t3 cs_t4 cs_t5 mecs_access mecs_modern mecs_trans threestone_hh cleanstove_hh
		else svy, `cond': mean cs_t0 cs_t1 cs_t2 cs_t3 cs_t4 cs_t5 mecs_access mecs_modern mecs_trans threestone_hh cleanstove_hh

		forval t = 0/5 {
			local val = e(b)[1, `t'+1] * 100
			putexcel `col'`=`t'+2' = `val'
			scalar json_COOK_T`t'_`loc' = `val'
		}
		putexcel `col'8  = (e(b)[1,8] * 100)
		putexcel `col'9  = (e(b)[1,9] * 100)
		putexcel `col'10 = (e(b)[1,10] * 100)
		putexcel `col'11 = (e(b)[1,11] * 100)

		scalar json_MECS_TIER1_ACC_`loc' = e(b)[1,7] * 100
		scalar json_MECS_ACC_`loc'    = e(b)[1,8] * 100
		scalar json_MECS_MOD_`loc'    = e(b)[1,8] * 100
		scalar json_TRANS_COOK_`loc'  = e(b)[1,9] * 100
		scalar json_THREESTONE_`loc'  = e(b)[1,10] * 100
		scalar json_CLEAN_STOVE_`loc' = e(b)[1,11] * 100
	}

	putexcel save


	*===========================================================================
	*  SHEET 3: DISAGG_URBANRURAL — All indicators × Urban/Rural & Tech
	*===========================================================================

	putexcel set "`xls'", sheet("Disagg_UrbanRural") modify

	local row = 1
	putexcel A`row' = "Indicator" B`row' = "National" C`row' = "Urban" D`row' = "Rural" ///
		E`row' = "Grid Urban" F`row' = "Grid Rural" G`row' = "Off-Grid Urban" H`row' = "Off-Grid Rural"
	local row = 2

	foreach var in elec_access mecs_access mecs_modern mecs_trans ///
		grid_hh solar_hh elc_t45 threestone_hh cleanstove_hh ///
		elc_cap_tier elc_avbl_tier elc_rel_tier_adj elc_qual_tier_adj ///
		elc_affrd_tier elc_leg_tier_adj elc_sft_tier elc_aggr_tier ///
		cs_exp_tier cs_efcy_tier cs_conv_tier cs_sfty_tier cs_affd_tier cs_avbl_tier cs_aggr_tier {

		putexcel A`row' = "`var'"

		* Standard locations: National, Urban, Rural
		foreach loc in NAT URB RUR {
			if "`loc'" == "NAT" local cond ""
			if "`loc'" == "URB" local cond "subpop(if loc_urban_rural == 1)"
			if "`loc'" == "RUR" local cond "subpop(if loc_urban_rural == 2)"
			local col = cond("`loc'" == "NAT", "B", cond("`loc'" == "URB", "C", "D"))

			capture {
				if "`cond'" == "" svy: mean `var'
				else svy, `cond': mean `var'
				local val = e(b)[1,1]
				putexcel `col'`row' = `val'
			}
		}

		* Grid & Off-grid disaggregated by Urban/Rural
		* Col E: Grid Urban
		capture {
			svy, subpop(if grid_hh == 1 & loc_urban_rural == 1): mean `var'
			putexcel E`row' = (e(b)[1,1])
		}
		* Col F: Grid Rural
		capture {
			svy, subpop(if grid_hh == 1 & loc_urban_rural == 2): mean `var'
			putexcel F`row' = (e(b)[1,1])
		}
		* Col G: Off-Grid Urban
		capture {
			svy, subpop(if solar_hh == 1 & loc_urban_rural == 1): mean `var'
			putexcel G`row' = (e(b)[1,1])
		}
		* Col H: Off-Grid Rural
		capture {
			svy, subpop(if solar_hh == 1 & loc_urban_rural == 2): mean `var'
			putexcel H`row' = (e(b)[1,1])
		}

		local row = `row' + 1
	}
	putexcel save


	*===========================================================================
	*  SHEET 4: DISAGG_QUINTILE — All indicators × Q1–Q5
	*===========================================================================

	putexcel set "`xls'", sheet("Disagg_Quintile") modify

	local row = 1
	putexcel A`row' = "Indicator" B`row' = "Q1 Poorest" C`row' = "Q2" D`row' = "Q3" ///
		E`row' = "Q4" F`row' = "Q5 Richest"
	local row = 2

	foreach var in elec_access mecs_access mecs_modern elc_aggr_tier cs_aggr_tier ///
		grid_hh solar_hh threestone_hh cleanstove_hh elc_t45 ///
		elc_cap_tier elc_avbl_tier elc_affrd_tier cs_exp_tier cs_conv_tier cs_affd_tier {

		putexcel A`row' = "`var'"
		local cols "B C D E F"
		local q = 1
		foreach col of local cols {
			capture {
				svy, subpop(if hh_exp_quintile == `q'): mean `var'
				local val = e(b)[1,1]
				putexcel `col'`row' = `val'
				* Store key JSON values for electricity and MECS access by quintile
				if "`var'" == "elec_access" scalar json_Q`q'_ELEC_ACC = `val' * 100
				if "`var'" == "mecs_modern"  scalar json_Q`q'_MECS_ACC  = `val' * 100
			}
			local q = `q' + 1
		}
		local row = `row' + 1
	}
	putexcel save


	*===========================================================================
	*  SHEET 5: DISAGG_GENDER — All indicators × MHH/FHH
	*===========================================================================

	putexcel set "`xls'", sheet("Disagg_Gender") modify

	local row = 1
	putexcel A`row' = "Indicator" B`row' = "Male HH Head (MHH)" C`row' = "Female HH Head (FHH)"
	local row = 2

	foreach var in elec_access mecs_access mecs_modern elc_aggr_tier cs_aggr_tier ///
		grid_hh solar_hh threestone_hh cleanstove_hh elc_t45 ///
		elc_cap_tier elc_avbl_tier elc_affrd_tier cs_exp_tier cs_conv_tier cs_affd_tier {

		putexcel A`row' = "`var'"
		local col = "B"
		forval g = 1/2 {
			capture {
				svy, subpop(if hh_head_gender == `g'): mean `var'
				local val = e(b)[1,1]
				putexcel `col'`row' = `val'
				if "`var'" == "elec_access" & `g'==1 scalar json_MHH_ELEC_ACC = `val' * 100
				if "`var'" == "elec_access" & `g'==2 scalar json_FHH_ELEC_ACC = `val' * 100
				if "`var'" == "mecs_modern"  & `g'==1 scalar json_MHH_MECS_ACC  = `val' * 100
				if "`var'" == "mecs_modern"  & `g'==2 scalar json_FHH_MECS_ACC  = `val' * 100
				if "`var'" == "elc_t45"      & `g'==1 scalar json_MHH_ELEC_T45  = `val' * 100
				if "`var'" == "elc_t45"      & `g'==2 scalar json_FHH_ELEC_T45  = `val' * 100
			}
			local col = "C"
		}
		local row = `row' + 1
	}
	putexcel save


	*===========================================================================
	*  ADDITIONAL JSON SCALARS: Time use + Analytical enhancements
	*===========================================================================

	* Gendered fuel collection time (minutes per day = weekly hrs × 60 / 7)
	svy: mean women_fuel_hr_yr_hh men_fuel_hr_yr_hh girls_fuel_hr_yr_hh boys_fuel_hr_yr_hh
	scalar json_WOMEN_FUEL_TIME = e(b)[1,1] / 52 / 7 * 60   // mean min/day
	scalar json_MEN_FUEL_TIME   = e(b)[1,2] / 52 / 7 * 60
	scalar json_WOMEN_FUEL_WORKDAYS = e(b)[1,1] / 8          // working days/yr

	* Stove stacking dilution % (among clean-stove owners, per TTL decision in work-laptop_90)
	svy: mean own_both_stoves
	scalar json_PCT_STOVE_STACKING = e(b)[1,1] * 100
	capture svy, subpop(if clean_stove == 1): mean stacking_dilution
	if !_rc {
		scalar json_PCT_STACKING_DILUTION = e(b)[1,1] * 100
	}
	else {
		scalar json_PCT_STACKING_DILUTION = .
	}
	* Traditional-only stove share (direct indicator: no clean stove, no stacking; per work-laptop_96)
	capture drop _trad_only_stove
	capture gen byte _trad_only_stove = (clean_stove == 0 & own_both_stoves == 0) if !missing(clean_stove) & !missing(own_both_stoves)
	capture svy: mean _trad_only_stove
	if !_rc {
		scalar json_PCT_TRAD_ONLY_STOVE = e(b)[1,1] * 100
	}
	else {
		scalar json_PCT_TRAD_ONLY_STOVE = .
	}

	* Grid attribute deficits
	svy, subpop(if elec_tech_type == 1): ///
		mean deficit_avbl deficit_rel deficit_qual deficit_affrd deficit_leg deficit_sft
	* PCT_CAP_LIMITED is not exported: capacity of grid HHs is assumed (Tier 5), not measured.
	scalar json_PCT_EVE_SHORTAGE  = e(b)[1,1] * 100

	* Solar lanterns stuck at Tier 1
	svy, subpop(if elec_tech_type == 6): mean sl_tier1_stuck
	scalar json_PCT_SL_STUCK_T1 = e(b)[1,1] * 100

	* Off-grid solar service groups: SHS vs lighting-focused (SLS + SL)
	foreach t in NAT URB RUR {
		local cnd ""
		if "`t'" == "URB" local cnd " & loc_urban_rural == 1"
		if "`t'" == "RUR" local cnd " & loc_urban_rural == 2"
		capture svy, subpop(if sg_adopter == 1`cnd'): mean sg_sl sg_sls sg_shs sg_light
		if !_rc {
			matrix SGB = e(b)
			scalar json_SOLAR_PRIMARY_LANTERN_`t' = SGB[1,1] * 100
			scalar json_SOLAR_PRIMARY_SLS_`t'     = SGB[1,2] * 100
			scalar json_SOLAR_PRIMARY_SHS_`t'     = SGB[1,3] * 100
			scalar json_SOLAR_GRP_SHS_`t'         = SGB[1,3] * 100
			scalar json_SOLAR_GRP_LIGHT_`t'       = SGB[1,4] * 100
		}
	}
	foreach g in SHS LIGHT {
		local gi = cond("`g'" == "SHS", 1, 2)
		quietly count if solar_grp == `gi'
		scalar json_SOLAR_`g'_N = r(N)
		capture svy, subpop(if solar_grp == `gi'): mean sg_t0 sg_t1 sg_t2 sg_t3 sg_t4 sg_t5 sg_t2plus elc_aggr_tier
		if !_rc {
			matrix SGB = e(b)
			forvalues k = 0/5 {
				local ci = `k' + 1
				scalar json_SOLAR_`g'_T`k' = SGB[1,`ci'] * 100
			}
			scalar json_SOLAR_`g'_T2PLUS    = SGB[1,7] * 100
			scalar json_SOLAR_`g'_TIER_MEAN = SGB[1,8]
		}
		else di as error " NOTE: no observations for solar group `g': SOLAR_`g'_T* not exported."
		foreach _ap in lights charger radio tv fridge {
			local _AP = upper("`_ap'")
			capture svy, subpop(if solar_grp == `gi'): mean has_`_ap'
			if !_rc {
				scalar json_SOLAR_`g'_HAS_`_AP' = e(b)[1,1] * 100
			}
		}
	}

	* Outage frequency for grid HHs
	svy, subpop(if elec_tech_type == 1): mean dis_frq
	scalar json_AVG_OUTAGES_PER_WEEK = e(b)[1,1]

	* Grid tenure vs monthly spend correlation (Comment C22)
	capture {
		correlate grid_years grid_monthly_spend if elec_tech_type == 1
		scalar json_CORR_GRID_TENURE_SPEND = r(rho)
	}

	* Multiple binding constraints incidence (Comment C18)
	capture {
		count if elec_tech_type == 1 & num_binding_deficits >= 2 & num_binding_deficits < .
		local multi_n = r(N)
		count if elec_tech_type == 1
		scalar json_PCT_MULTIPLE_CONSTRAINTS = (`multi_n' / r(N)) * 100
	}

	* Voltage damage %
	svy, subpop(if elec_tech_type == 1): mean deficit_qual
	scalar json_PCT_VOLTAGE_DAMAGE = e(b)[1,1] * 100

	* Clean stove ownership %
	svy: mean clean_stove
	scalar json_PCT_CLEAN_STOVE_OWNERSHIP = e(b)[1,1] * 100

	* Primary electricity technology source mix (qualifying sources vs dry-cell exclusion)
	capture {
		capture drop tech_grid tech_solar tech_gen tech_mini tech_rechar tech_drycell tech_noelec
		gen byte tech_grid    = (elec_tech_type == 1)
		gen byte tech_solar   = inlist(elec_tech_type, 4, 5, 6)
		gen byte tech_gen     = (elec_tech_type == 3)
		gen byte tech_mini    = (elec_tech_type == 2)
		gen byte tech_rechar  = (elec_tech_type == 7)
		gen byte tech_drycell = (SEC_C_Q162 == 8)
		gen byte tech_noelec  = (SEC_C_Q162 == 111 | elec_tech_type == 8 & SEC_C_Q162 != 8)
		foreach v in grid solar gen mini rechar drycell noelec {
			scalar json_SHARE_`=strupper("`v'")' = 0.0
			capture svy: mean tech_`v'
			if !_rc scalar json_SHARE_`=strupper("`v'")' = e(b)[1,1] * 100
		}
		drop tech_*
	}

	* Stove type disaggregations for Table 2
	capture drop stove_3stone
	capture drop stove_trad
	capture drop stove_ics
	capture drop stove_clean
	capture drop stove_elec
	capture drop stove_other
	gen byte stove_3stone = (mainstove == 1)
	gen byte stove_trad   = (mainstove == 2)
	gen byte stove_ics    = (mainstove == 3)
	gen byte stove_clean  = inlist(mainstove, 4, 6, 7, 8)
	gen byte stove_elec   = (mainstove == 5)
	gen byte stove_other  = (mainstove == 555 | missing(mainstove))

	svy: mean stove_3stone stove_trad stove_ics stove_clean stove_elec stove_other
	scalar json_STOVE_3STONE_N = e(b)[1,1] * 100
	scalar json_STOVE_TRAD_N   = e(b)[1,2] * 100
	scalar json_STOVE_ICS_N    = e(b)[1,3] * 100
	scalar json_STOVE_CLEAN_N  = e(b)[1,4] * 100
	scalar json_STOVE_ELEC_N   = e(b)[1,5] * 100
	scalar json_STOVE_OTHER_N  = e(b)[1,6] * 100
	scalar json_STOVE_CLEAN_ALL_N = json_STOVE_CLEAN_N + json_STOVE_ELEC_N
	* Main-stove 3-group breakdown for Chart 14 pie (work-laptop_101/105 TTL decision)
	scalar json_PCT_STOVE_CLEAN_MAIN   = json_STOVE_CLEAN_ALL_N
	scalar json_PCT_STOVE_BIOMASS_MAIN = json_STOVE_3STONE_N + json_STOVE_TRAD_N + json_STOVE_ICS_N
	scalar json_PCT_STOVE_OTHER_MAIN   = max(0, 100 - json_PCT_STOVE_CLEAN_MAIN - json_PCT_STOVE_BIOMASS_MAIN)

	svy, subpop(if loc_urban_rural == 1): mean stove_3stone stove_trad stove_ics stove_clean stove_elec stove_other
	scalar json_STOVE_3STONE_U = e(b)[1,1] * 100
	scalar json_STOVE_TRAD_U   = e(b)[1,2] * 100
	scalar json_STOVE_ICS_U    = e(b)[1,3] * 100
	scalar json_STOVE_CLEAN_U  = e(b)[1,4] * 100
	scalar json_STOVE_ELEC_U   = e(b)[1,5] * 100
	scalar json_STOVE_OTHER_U  = e(b)[1,6] * 100
	scalar json_STOVE_CLEAN_ALL_U = json_STOVE_CLEAN_U + json_STOVE_ELEC_U

	svy, subpop(if loc_urban_rural == 2): mean stove_3stone stove_trad stove_ics stove_clean stove_elec stove_other
	scalar json_STOVE_3STONE_R = e(b)[1,1] * 100
	scalar json_STOVE_TRAD_R   = e(b)[1,2] * 100
	scalar json_STOVE_ICS_R    = e(b)[1,3] * 100
	scalar json_STOVE_CLEAN_R  = e(b)[1,4] * 100
	scalar json_STOVE_ELEC_R   = e(b)[1,5] * 100
	scalar json_STOVE_OTHER_R  = e(b)[1,6] * 100
	scalar json_STOVE_CLEAN_ALL_R = json_STOVE_CLEAN_R + json_STOVE_ELEC_R

	* Shorthand aliases for Table 1
	forval t = 0/5 {
		scalar json_ELEC_T`t'_N = json_ELEC_T`t'_NAT
		scalar json_ELEC_T`t'_U = json_ELEC_T`t'_URB
		scalar json_ELEC_T`t'_R = json_ELEC_T`t'_RUR
	}

	* Cooking time by gender (min/day)
	capture confirm variable cooktime_female cooktime_male
	if !_rc {
		* separate estimations: avoids listwise deletion of HHs missing one gender
		svy: mean cooktime_female
		scalar json_WOMEN_COOK_TIME = e(b)[1,1]
		svy: mean cooktime_male
		scalar json_MEN_COOK_TIME   = e(b)[1,1]
	}
	else di as error " NOTE: no cooking-time variables (no time-use module): WOMEN/MEN_COOK_TIME not exported."


	*===========================================================================
	*  SHEET 6: GRID BARRIERS & WTP
	*===========================================================================

	putexcel set "`xls'", sheet("Grid_Barriers_WTP") modify
	local row = 1
	putexcel A`row' = "Metric" B`row' = "National (%)" C`row' = "Urban (%)" D`row' = "Rural (%)"
	local row = 2

	local grid_vars ///
		barrier_cost barrier_dist barrier_tariff barrier_landlord barrier_unrel barrier_admin ///
		under_the_grid under_grid_unconnected grid_uptake ///
		wtp_grid_upfront wtp_grid_3m wtp_grid_6m wtp_grid_12m wtp_grid_waived wtp_grid_never refuse_wiring_cost

	foreach p in 14 29 43 57 71 100 {
		foreach t in upfront 3m 6m 12m waived never {
			capture confirm variable wtp_grid_p`p'_`t'
			if !_rc local grid_vars "`grid_vars' wtp_grid_p`p'_`t'"
		}
	}

	foreach var of local grid_vars {
		putexcel A`row' = "`var'"
		foreach loc in NAT URB RUR {
			if "`loc'" == "NAT" local cond ""
			if "`loc'" == "URB" local cond "subpop(if loc_urban_rural == 1)"
			if "`loc'" == "RUR" local cond "subpop(if loc_urban_rural == 2)"
			local col = cond("`loc'" == "NAT", "B", cond("`loc'" == "URB", "C", "D"))

			capture {
				if "`cond'" == "" svy: mean `var'
				else svy, `cond': mean `var'
				local val = e(b)[1,1] * 100
				putexcel `col'`row' = `val'
				local uc_var = upper("`var'")
				scalar json_`uc_var'_`loc' = `val'
			}
		}
		local row = `row' + 1
	}

	capture {
		scalar json_WTP_GRID_NON_CONNECT = max(0.0, 100.0 - scalar(json_WTP_GRID_WAIVED_NAT))
	}

	* Grid history & spending (means in levels)
	foreach var in grid_years grid_wait_days grid_monthly_spend {
		putexcel A`row' = "`var'"
		foreach loc in NAT URB RUR {
			if "`loc'" == "NAT" local cond "subpop(if grid_hh == 1)"
			if "`loc'" == "URB" local cond "subpop(if grid_hh == 1 & loc_urban_rural == 1)"
			if "`loc'" == "RUR" local cond "subpop(if grid_hh == 1 & loc_urban_rural == 2)"
			local col = cond("`loc'" == "NAT", "B", cond("`loc'" == "URB", "C", "D"))

			capture {
				svy, `cond': mean `var'
				local val = e(b)[1,1]
				putexcel `col'`row' = `val'
				local uc_var = upper("`var'")
				scalar json_`uc_var'_`loc' = `val'
			}
		}
		local row = `row' + 1
	}

	* Calculate median grid monthly expenditure
	capture {
		_pctile grid_monthly_spend if grid_hh == 1 [pweight=hh_weight_final], p(50)
		scalar json_GRID_MONTHLY_SPEND_MEDIAN = r(r1)
	}
	putexcel save


	*===========================================================================
	*  SHEET 7: SOLAR WTP & BACKUP LIGHTING
	*===========================================================================

	putexcel set "`xls'", sheet("Solar_WTP_Issues") modify
	local row = 1
	putexcel A`row' = "Metric" B`row' = "National (%)" C`row' = "Urban (%)" D`row' = "Rural (%)"
	local row = 2

	local solar_vars ///
		wtp_solar_upfront wtp_solar_6m wtp_solar_12m wtp_solar_24m wtp_solar_never refuse_solar_cost srf_aware ///
		wtp_cook_upfront wtp_cook_3m wtp_cook_6m wtp_cook_12m wtp_cook_never refuse_cook_cost ///
		grid_backup_candle grid_backup_torch grid_backup_solar grid_backup_none

	foreach s in t1 t2 pooled {
		foreach p in 33 66 100 {
			foreach t in upfront 6m 12m 24m never {
				capture confirm variable wtp_solar_`s'_p`p'_`t'
				if !_rc local solar_vars "`solar_vars' wtp_solar_`s'_p`p'_`t'"
			}
		}
	}

	* Also export MTF Affordability threshold compliance (PCT_AFFORDABLE_*)
	capture drop is_afford_elec
	gen byte is_afford_elec = (elc_affrd_tier >= 3) if elc_affrd_tier < .
	svy: mean is_afford_elec
	scalar json_PCT_AFFORDABLE_NAT = e(b)[1,1] * 100
	svy, subpop(if loc_urban_rural == 1): mean is_afford_elec
	scalar json_PCT_AFFORDABLE_URB = e(b)[1,1] * 100
	svy, subpop(if loc_urban_rural == 2): mean is_afford_elec
	scalar json_PCT_AFFORDABLE_RUR = e(b)[1,1] * 100
	svy, subpop(if hh_exp_quintile == 1): mean is_afford_elec
	scalar json_PCT_UNAFFORDABLE_Q1 = (1.0 - e(b)[1,1]) * 100

	foreach var of local solar_vars {
		putexcel A`row' = "`var'"
		foreach loc in NAT URB RUR {
			if "`loc'" == "NAT" local cond ""
			if "`loc'" == "URB" local cond "subpop(if loc_urban_rural == 1)"
			if "`loc'" == "RUR" local cond "subpop(if loc_urban_rural == 2)"
			local col = cond("`loc'" == "NAT", "B", cond("`loc'" == "URB", "C", "D"))

			capture {
				if "`cond'" == "" svy: mean `var'
				else svy, `cond': mean `var'
				local val = e(b)[1,1] * 100
				putexcel `col'`row' = `val'
				local uc_var = upper("`var'")
				scalar json_`uc_var'_`loc' = `val'
			}
		}
		local row = `row' + 1
	}
	putexcel save


	*===========================================================================
	*  SHEET 8: APPLIANCES OWNERSHIP BY LOAD LEVEL
	*===========================================================================

	putexcel set "`xls'", sheet("Appliances_Use") modify
	local row = 1
	putexcel A`row' = "Appliance / Load Tier" B`row' = "National (%)" C`row' = "Urban (%)" D`row' = "Rural (%)" E`row' = "Grid HH (%)" F`row' = "Off-grid Solar (%)"
	local row = 2

	local app_vars ///
		is_verylow is_low is_med is_high is_veryhigh ///
		has_lights has_charger has_radio has_tv has_fridge has_iron ///
		has_fan has_micro has_wash has_ac has_geyser has_torch

	forval a = 1/42 {
		capture confirm variable app_own_`a'
		if !_rc local app_vars "`app_vars' app_own_`a'"
	}

	foreach var of local app_vars {
		putexcel A`row' = "`var'"
		* National, Urban, Rural
		foreach loc in NAT URB RUR {
			if "`loc'" == "NAT" local cond ""
			if "`loc'" == "URB" local cond "subpop(if loc_urban_rural == 1)"
			if "`loc'" == "RUR" local cond "subpop(if loc_urban_rural == 2)"
			local col = cond("`loc'" == "NAT", "B", cond("`loc'" == "URB", "C", "D"))

			capture {
				if "`cond'" == "" svy: mean `var'
				else svy, `cond': mean `var'
				local val = e(b)[1,1] * 100
				putexcel `col'`row' = `val'
				local uc_var = upper("`var'")
				scalar json_`uc_var'_`loc' = `val'
			}
		}
		* Grid vs Off-grid Solar
		capture {
			svy, subpop(if grid_hh == 1): mean `var'
			putexcel E`row' = (e(b)[1,1] * 100)
			local uc_var = upper("`var'")
			scalar json_`uc_var'_GRID = e(b)[1,1] * 100
		}
		capture {
			svy, subpop(if solar_hh == 1): mean `var'
			putexcel F`row' = (e(b)[1,1] * 100)
			local uc_var = upper("`var'")
			scalar json_`uc_var'_SOLAR = e(b)[1,1] * 100
		}
		local row = `row' + 1
	}
	putexcel save


	*===========================================================================
	*  SHEET 9: REGIONAL ELECTRIFICATION (14 REGIONS OF NAMIBIA)
	*===========================================================================

	putexcel set "`xls'", sheet("Regional_Disagg") modify
	local row = 1
	putexcel A`row' = "Region" ///
		B`row' = "Electricity Access (%)" C`row' = "Electricity Access [95% CI]" ///
		D`row' = "Grid Access (%)"        E`row' = "Grid Access [95% CI]" ///
		F`row' = "Off-grid Solar (%)"     G`row' = "Off-grid Solar [95% CI]" ///
		H`row' = "High Access Tier 4-5 (%)" I`row' = "High Access Tier 4-5 [95% CI]" ///
		J`row' = "MECS Access (%)"        K`row' = "MECS Access [95% CI]"
	local row = 2

	* Regions come from the data: codes of SEC_A_Q01, names from its value labels (no country-specific list).
	global reg_tok_list ""
	global reg_code_seen ""
	quietly levelsof SEC_A_Q01, local(reg_levels)
	foreach r of local reg_levels {
		local rname : label (SEC_A_Q01) `r'
		if "`rname'" == "`r'" | "`rname'" == "" local rname "Region `r'"
		local rcode = upper(ustrregexra(ustrregexra(ustrnormalize("`rname'", "nfd"), "\p{M}", ""), "[^A-Za-z0-9]+", "_"))
		local rcode = ustrregexra("`rcode'", "^_+|_+$", "")
		if "`rcode'" == "" local rcode "R`r'"
		* Stata scalar names are limited to 32 characters (json_REG_<code>_SOLAR_LL): cap the code at 14
		if length("`rcode'") > 14 local rcode = ustrregexra(substr("`rcode'", 1, 14), "_+$", "")
		if strpos(" ${reg_code_seen} ", " `rcode' ") > 0 local rcode "`rcode'_`r'"
		global reg_code_seen "${reg_code_seen} `rcode'"
		local rdisp "`rname'"
		putexcel A`row' = "`rdisp'"

		capture {
			svy, subpop(if SEC_A_Q01 == `r'): proportion elec_access grid_hh solar_hh elc_t45 mecs_modern
			matrix T = r(table)

			* T matrix indices for proportion = 1 (positive outcome):
			* Col 2: elec_access==1; Col 4: grid_hh==1; Col 6: solar_hh==1; Col 8: elc_t45==1; Col 10: mecs_modern==1
			* Row 1: Point estimate (b), Row 5: LL, Row 6: UL

			local e_b  = T[1,2] * 100
			local e_ll = T[5,2] * 100
			local e_ul = T[6,2] * 100
			local e_ci : display %4.1f `e_b' "% [" %4.1f `e_ll' "% – " %4.1f `e_ul' "%]"
			putexcel B`row' = `e_b'
			putexcel C`row' = "`e_ci'"

			local g_b  = T[1,4] * 100
			local g_ll = T[5,4] * 100
			local g_ul = T[6,4] * 100
			local g_ci : display %4.1f `g_b' "% [" %4.1f `g_ll' "% – " %4.1f `g_ul' "%]"
			putexcel D`row' = `g_b'
			putexcel E`row' = "`g_ci'"

			local s_b  = T[1,6] * 100
			local s_ll = T[5,6] * 100
			local s_ul = T[6,6] * 100
			local s_ci : display %4.1f `s_b' "% [" %4.1f `s_ll' "% – " %4.1f `s_ul' "%]"
			putexcel F`row' = `s_b'
			putexcel G`row' = "`s_ci'"

			local t_b  = T[1,8] * 100
			local t_ll = T[5,8] * 100
			local t_ul = T[6,8] * 100
			local t_ci : display %4.1f `t_b' "% [" %4.1f `t_ll' "% – " %4.1f `t_ul' "%]"
			putexcel H`row' = `t_b'
			putexcel I`row' = "`t_ci'"

			local m_b  = T[1,10] * 100
			local m_ll = T[5,10] * 100
			local m_ul = T[6,10] * 100
			local m_ci : display %4.1f `m_b' "% [" %4.1f `m_ll' "% – " %4.1f `m_ul' "%]"
			putexcel J`row' = `m_b'
			putexcel K`row' = "`m_ci'"

			* Export point and CI interval strings for report templates
			scalar json_REG_`rcode'_ELEC     = `e_b'
			scalar json_REG_`rcode'_ELEC_LL  = `e_ll'
			scalar json_REG_`rcode'_ELEC_UL  = `e_ul'
			scalar json_REG_`rcode'_ELEC_CI  = "`e_ci'"

			scalar json_REG_`rcode'_GRID     = `g_b'
			scalar json_REG_`rcode'_GRID_LL  = `g_ll'
			scalar json_REG_`rcode'_GRID_UL  = `g_ul'
			scalar json_REG_`rcode'_GRID_CI  = "`g_ci'"

			scalar json_REG_`rcode'_SOLAR    = `s_b'
			scalar json_REG_`rcode'_SOLAR_LL = `s_ll'
			scalar json_REG_`rcode'_SOLAR_UL = `s_ul'
			scalar json_REG_`rcode'_SOLAR_CI = "`s_ci'"

			scalar json_REG_`rcode'_T45      = `t_b'
			scalar json_REG_`rcode'_T45_LL   = `t_ll'
			scalar json_REG_`rcode'_T45_UL   = `t_ul'
			scalar json_REG_`rcode'_T45_CI   = "`t_ci'"

			scalar json_REG_`rcode'_MECS     = `m_b'
			scalar json_REG_`rcode'_MECS_LL  = `m_ll'
			scalar json_REG_`rcode'_MECS_UL  = `m_ul'
			scalar json_REG_`rcode'_MECS_CI  = "`m_ci'"
		}
		foreach sfx in ELEC GRID SOLAR T45 MECS {
			global reg_tok_list "${reg_tok_list} REG_`rcode'_`sfx'"
		}
		local row = `row' + 1
	}
	putexcel save


	*===========================================================================
	*  SHEET 10: GENDER DEMOGRAPHICS & DECISION MAKING
	*===========================================================================

	putexcel set "`xls'", sheet("Gender_Profiles") modify
	local row = 1
	putexcel A`row' = "Indicator" B`row' = "Male HH Head (MHH)" C`row' = "Female HH Head (FHH)"
	local row = 2

	* Head share %
	svy: mean hh_head_gender
	scalar json_PCT_MHH = e(b)[1,1] == 1
	* Mean age
	svy, subpop(if hh_head_gender == 1): mean hh_head_age
	scalar json_HEAD_AGE_MHH = e(b)[1,1]
	putexcel A`row' = "Mean Age of Head" B`row' = (e(b)[1,1])
	svy, subpop(if hh_head_gender == 2): mean hh_head_age
	scalar json_HEAD_AGE_FHH = e(b)[1,1]
	putexcel C`row' = (e(b)[1,1])
	local row = `row' + 1

	* National totals for head characteristics and survey design (report tokens)
	svy: mean hh_head_age
	scalar json_HEAD_AGE_NAT = e(b)[1,1]
	capture svy: mean head_educ_none head_educ_prim head_educ_sec head_educ_high credit_access
	if !_rc {
		matrix HB = e(b)
		scalar json_HEAD_EDUC_NONE_NAT = HB[1,1] * 100
		scalar json_HEAD_EDUC_PRIM_NAT = HB[1,2] * 100
		scalar json_HEAD_EDUC_SEC_NAT  = HB[1,3] * 100
		scalar json_HEAD_EDUC_HIGH_NAT = HB[1,4] * 100
		scalar json_CREDIT_ACCESS_NAT  = HB[1,5] * 100
	}
	tempvar sx_mhh sx_fhh
	gen byte `sx_mhh' = (hh_head_gender == 1) if hh_head_gender < .
	gen byte `sx_fhh' = (hh_head_gender == 2) if hh_head_gender < .
	capture svy: mean `sx_mhh' `sx_fhh'
	if !_rc {
		scalar json_MHH_SHARE = e(b)[1,1] * 100
		scalar json_FHH_SHARE = e(b)[1,2] * 100
	}
	quietly count
	scalar json_SAMPLE_SIZE = r(N)
	quietly levelsof strata_id, local(sx_str)
	scalar json_STRATA_COUNT = wordcount("`sx_str'")
	quietly levelsof SEC_A_Q01, local(sx_reg)
	scalar json_ADMIN1_COUNT = wordcount("`sx_reg'")

	* Demographics & credit dummies
	local g_vars ///
		head_educ_none head_educ_prim head_educ_sec head_educ_high ///
		head_marital_single head_marital_married head_marital_widow head_marital_divsep ///
		credit_access wtp_grid_upfront wtp_grid_12m wtp_solar_upfront wtp_solar_12m

	foreach var of local g_vars {
		putexcel A`row' = "`var'"
		forval g = 1/2 {
			local col = cond(`g' == 1, "B", "C")
			local g_tag = cond(`g' == 1, "MHH", "FHH")
			capture {
				svy, subpop(if hh_head_gender == `g'): mean `var'
				local val = e(b)[1,1] * 100
				putexcel `col'`row' = `val'
				local uc_var = upper("`var'")
				scalar json_`uc_var'_`g_tag' = `val'
			}
		}
		local row = `row' + 1
	}

	* Cookstove decision making
	svy: mean cook_dec_female cook_dec_male cook_dec_joint
	scalar json_COOK_DEC_FEMALE_NAT = e(b)[1,1] * 100
	scalar json_COOK_DEC_MALE_NAT   = e(b)[1,2] * 100
	scalar json_COOK_DEC_JOINT_NAT  = e(b)[1,3] * 100
	putexcel A`row' = "Cookstove Decision: Female" B`row' = (e(b)[1,1] * 100) C`row' = (e(b)[1,1] * 100)
	local row = `row' + 1
	putexcel A`row' = "Cookstove Decision: Male" B`row' = (e(b)[1,2] * 100) C`row' = (e(b)[1,2] * 100)
	local row = `row' + 1
	putexcel A`row' = "Cookstove Decision: Joint" B`row' = (e(b)[1,3] * 100) C`row' = (e(b)[1,3] * 100)
	putexcel save


	*===========================================================================
	*  SHEET 11: ENERGY POVERTY PENALTY & COPING EXPENDITURES (TABLE 2.2)
	*===========================================================================

	* Q1 Unelectrified
	capture {
		svy, subpop(if hh_exp_quintile == 1 & elec_access == 0): mean coping_spend coping_pct
		scalar json_COPING_SPEND_Q1_UNEL = e(b)[1,1]
		scalar json_COPING_PCT_Q1_UNEL   = e(b)[1,2]
	}

	* Q1 Connected
	capture {
		svy, subpop(if hh_exp_quintile == 1 & elec_access == 1): mean coping_spend coping_pct
		scalar json_COPING_SPEND_Q1_CONN = e(b)[1,1]
		scalar json_COPING_PCT_Q1_CONN   = e(b)[1,2]
	}

	* Q3 Unelectrified
	capture {
		svy, subpop(if hh_exp_quintile == 3 & elec_access == 0): mean coping_spend coping_pct
		scalar json_COPING_SPEND_Q3_UNEL = e(b)[1,1]
		scalar json_COPING_PCT_Q3_UNEL   = e(b)[1,2]
	}

	* Q3 Connected
	capture {
		svy, subpop(if hh_exp_quintile == 3 & elec_access == 1): mean coping_spend coping_pct
		scalar json_COPING_SPEND_Q3_CONN = e(b)[1,1]
		scalar json_COPING_PCT_Q3_CONN   = e(b)[1,2]
	}

	* Q5 Unelectrified
	capture {
		svy, subpop(if hh_exp_quintile == 5 & elec_access == 0): mean coping_spend coping_pct
		scalar json_COPING_SPEND_Q5_UNEL = e(b)[1,1]
		scalar json_COPING_PCT_Q5_UNEL   = e(b)[1,2]
	}

	* Q5 Connected
	capture {
		svy, subpop(if hh_exp_quintile == 5 & elec_access == 1): mean coping_spend coping_pct
		scalar json_COPING_SPEND_Q5_CONN = e(b)[1,1]
		scalar json_COPING_PCT_Q5_CONN   = e(b)[1,2]
	}

	* National Unelectrified Average
	capture {
		svy, subpop(if elec_access == 0): mean coping_spend coping_pct
		scalar json_COPING_SPEND_NAT_UNEL = e(b)[1,1]
		scalar json_COPING_PCT_NAT_UNEL   = e(b)[1,2]
	}

	* National Connected Average
	capture {
		svy, subpop(if elec_access == 1): mean coping_spend coping_pct
		scalar json_COPING_SPEND_NAT_CONN = e(b)[1,1]
		scalar json_COPING_PCT_NAT_CONN   = e(b)[1,2]
	}

	* Outages by Interval (<3, 3-14, >14 per week)
	capture {
		svy, subpop(if grid_hh == 1 & outages_per_wk < .): mean outages_lt3_wk outages_3to14_wk outages_gt14_wk
		scalar json_OUTAGES_LT3_WK   = e(b)[1,1] * 100
		scalar json_OUTAGES_3TO14_WK = e(b)[1,2] * 100
		scalar json_OUTAGES_GT14_WK  = e(b)[1,3] * 100
	}

	* Comprehensive Lighting Points
	capture {
		svy: mean has_electric_lights has_solar_lights has_any_lights
		scalar json_HAS_ELECTRIC_LIGHTS_NAT = e(b)[1,1] * 100
		scalar json_HAS_SOLAR_LIGHTS_NAT    = e(b)[1,2] * 100
		scalar json_HAS_ANY_LIGHTS_NAT      = e(b)[1,3] * 100
	}

	* Cookstove Time-Use & Weekly Hours
	capture {
		svy: mean hr_3stone_hh hr_trad_hh hr_ics_hh hr_lpg_hh hr_elec_hh
		scalar json_HR_3STONE_NAT = e(b)[1,1]
		scalar json_HR_TRAD_NAT   = e(b)[1,2]
		scalar json_HR_ICS_NAT    = e(b)[1,3]
		scalar json_HR_LPG_NAT    = e(b)[1,4]
		scalar json_HR_ELEC_NAT   = e(b)[1,5]
	}

	* Grid Electric Cooking Adoption
	capture {
		svy, subpop(if grid_hh == 1): mean elec_stove_grid
		scalar json_ELEC_STOVE_GRID_NAT = e(b)[1,1] * 100
		svy, subpop(if grid_hh == 1 & loc_urban_rural == 1): mean elec_stove_grid
		scalar json_ELEC_STOVE_GRID_URB = e(b)[1,1] * 100
		svy, subpop(if grid_hh == 1 & loc_urban_rural == 2): mean elec_stove_grid
		scalar json_ELEC_STOVE_GRID_RUR = e(b)[1,1] * 100
	}

	* Disaggregated Grid WTP by Price Tier
	capture {
		svy, subpop(if wtp_grid_p100_upfront < .): mean wtp_grid_p100_upfront wtp_grid_p100_3m wtp_grid_p100_6m wtp_grid_p100_12m wtp_grid_p100_waived
		scalar json_WTP_GRID_P100_UPFRONT = e(b)[1,1] * 100
		scalar json_WTP_GRID_P100_3M      = e(b)[1,2] * 100
		scalar json_WTP_GRID_P100_6M      = e(b)[1,3] * 100
		scalar json_WTP_GRID_P100_12M     = e(b)[1,4] * 100
		scalar json_WTP_GRID_P100_WAIVED  = e(b)[1,5] * 100

		svy, subpop(if wtp_grid_p57_upfront < .): mean wtp_grid_p57_upfront wtp_grid_p57_3m wtp_grid_p57_6m wtp_grid_p57_12m wtp_grid_p57_waived
		scalar json_WTP_GRID_P57_UPFRONT  = e(b)[1,1] * 100
		scalar json_WTP_GRID_P57_3M       = e(b)[1,2] * 100
		scalar json_WTP_GRID_P57_6M       = e(b)[1,3] * 100
		scalar json_WTP_GRID_P57_12M      = e(b)[1,4] * 100
		scalar json_WTP_GRID_P57_WAIVED   = e(b)[1,5] * 100

		svy, subpop(if wtp_grid_p29_upfront < .): mean wtp_grid_p29_upfront wtp_grid_p29_3m wtp_grid_p29_6m wtp_grid_p29_12m wtp_grid_p29_waived
		scalar json_WTP_GRID_P29_UPFRONT  = e(b)[1,1] * 100
		scalar json_WTP_GRID_P29_3M       = e(b)[1,2] * 100
		scalar json_WTP_GRID_P29_6M       = e(b)[1,3] * 100
		scalar json_WTP_GRID_P29_12M      = e(b)[1,4] * 100
		scalar json_WTP_GRID_P29_WAIVED   = e(b)[1,5] * 100

		svy, subpop(if wtp_grid_p14_upfront < .): mean wtp_grid_p14_upfront wtp_grid_p14_3m wtp_grid_p14_6m wtp_grid_p14_12m wtp_grid_p14_waived
		scalar json_WTP_GRID_P14_UPFRONT  = e(b)[1,1] * 100
		scalar json_WTP_GRID_P14_3M       = e(b)[1,2] * 100
		scalar json_WTP_GRID_P14_6M       = e(b)[1,3] * 100
		scalar json_WTP_GRID_P14_12M      = e(b)[1,4] * 100
		scalar json_WTP_GRID_P14_WAIVED   = e(b)[1,5] * 100
	}

	* Disaggregated Solar WTP by Price Tier
	capture {
		svy, subpop(if index_random_3 == 2): mean wtp_solar_p100_upfront wtp_solar_p100_6m wtp_solar_p100_12m wtp_solar_p100_24m
		scalar json_WTP_SOLAR_P100_UPFRONT = e(b)[1,1] * 100
		scalar json_WTP_SOLAR_P100_6M      = e(b)[1,2] * 100
		scalar json_WTP_SOLAR_P100_12M     = e(b)[1,3] * 100
		scalar json_WTP_SOLAR_P100_24M     = e(b)[1,4] * 100

		svy, subpop(if index_random_3 == 1): mean wtp_solar_p66_upfront wtp_solar_p66_6m wtp_solar_p66_12m wtp_solar_p66_24m
		scalar json_WTP_SOLAR_P66_UPFRONT  = e(b)[1,1] * 100
		scalar json_WTP_SOLAR_P66_6M       = e(b)[1,2] * 100
		scalar json_WTP_SOLAR_P66_12M      = e(b)[1,3] * 100
		scalar json_WTP_SOLAR_P66_24M      = e(b)[1,4] * 100

		svy, subpop(if index_random_3 == 0): mean wtp_solar_p33_upfront wtp_solar_p33_6m wtp_solar_p33_12m wtp_solar_p33_24m
		scalar json_WTP_SOLAR_P33_UPFRONT  = e(b)[1,1] * 100
		scalar json_WTP_SOLAR_P33_6M       = e(b)[1,2] * 100
		scalar json_WTP_SOLAR_P33_12M      = e(b)[1,3] * 100
		scalar json_WTP_SOLAR_P33_24M      = e(b)[1,4] * 100
	}

	* Disaggregated Cooking WTP by Price Tier
	capture {
		svy, subpop(if random_perc_k >= 0.99 & random_perc_k <= 1.01): mean wtp_cook_p100_upfront wtp_cook_p100_6m wtp_cook_p100_12m wtp_cook_p100_24m
		scalar json_WTP_COOK_P100_UPFRONT = e(b)[1,1] * 100
		scalar json_WTP_COOK_P100_6M      = e(b)[1,2] * 100
		scalar json_WTP_COOK_P100_12M     = e(b)[1,3] * 100
		scalar json_WTP_COOK_P100_24M     = e(b)[1,4] * 100

		svy, subpop(if random_perc_k >= 0.60 & random_perc_k <= 0.70): mean wtp_cook_p66_upfront wtp_cook_p66_6m wtp_cook_p66_12m wtp_cook_p66_24m
		scalar json_WTP_COOK_P66_UPFRONT  = e(b)[1,1] * 100
		scalar json_WTP_COOK_P66_6M       = e(b)[1,2] * 100
		scalar json_WTP_COOK_P66_12M      = e(b)[1,3] * 100
		scalar json_WTP_COOK_P66_24M      = e(b)[1,4] * 100

		svy, subpop(if random_perc_k >= 0.30 & random_perc_k <= 0.40): mean wtp_cook_p33_upfront wtp_cook_p33_6m wtp_cook_p33_12m wtp_cook_p33_24m
		scalar json_WTP_COOK_P33_UPFRONT  = e(b)[1,1] * 100
		scalar json_WTP_COOK_P33_6M       = e(b)[1,2] * 100
		scalar json_WTP_COOK_P33_12M      = e(b)[1,3] * 100
		scalar json_WTP_COOK_P33_24M      = e(b)[1,4] * 100
	}

	*===========================================================================
	*  WRITE EXPANDED JSON FILE
	*===========================================================================

	file open jf using "`json_out'", write replace
	file write jf `"{"' _newline

	local scalars_list ///
		ELEC_T0_NAT ELEC_T1_NAT ELEC_T2_NAT ELEC_T3_NAT ELEC_T4_NAT ELEC_T5_NAT ///
		ELEC_T0_URB ELEC_T1_URB ELEC_T2_URB ELEC_T3_URB ELEC_T4_URB ELEC_T5_URB ///
		ELEC_T0_RUR ELEC_T1_RUR ELEC_T2_RUR ELEC_T3_RUR ELEC_T4_RUR ELEC_T5_RUR ///
		ELEC_T0_N ELEC_T1_N ELEC_T2_N ELEC_T3_N ELEC_T4_N ELEC_T5_N ///
		ELEC_T0_U ELEC_T1_U ELEC_T2_U ELEC_T3_U ELEC_T4_U ELEC_T5_U ///
		ELEC_T0_R ELEC_T1_R ELEC_T2_R ELEC_T3_R ELEC_T4_R ELEC_T5_R ///
		ELEC_ACC_NAT ELEC_ACC_URB ELEC_ACC_RUR ///
		ELEC_T45_NAT ELEC_T45_URB ELEC_T45_RUR ///
		GRID_ACC_NAT GRID_ACC_URB GRID_ACC_RUR ///
		SOLAR_ACC_NAT SOLAR_ACC_URB SOLAR_ACC_RUR ///
		COOK_T0_NAT COOK_T1_NAT COOK_T2_NAT COOK_T3_NAT COOK_T4_NAT COOK_T5_NAT ///
		COOK_T0_URB COOK_T1_URB COOK_T2_URB COOK_T3_URB COOK_T4_URB COOK_T5_URB ///
		COOK_T0_RUR COOK_T1_RUR COOK_T2_RUR COOK_T3_RUR COOK_T4_RUR COOK_T5_RUR ///
		MECS_ACC_NAT MECS_ACC_URB MECS_ACC_RUR ///
		TRANS_COOK_NAT TRANS_COOK_URB TRANS_COOK_RUR ///
		THREESTONE_NAT THREESTONE_URB THREESTONE_RUR ///
		CLEAN_STOVE_NAT CLEAN_STOVE_URB CLEAN_STOVE_RUR ///
		STOVE_3STONE_N STOVE_3STONE_U STOVE_3STONE_R ///
		STOVE_TRAD_N STOVE_TRAD_U STOVE_TRAD_R ///
		STOVE_ICS_N STOVE_ICS_U STOVE_ICS_R ///
		STOVE_CLEAN_N STOVE_CLEAN_U STOVE_CLEAN_R ///
		STOVE_ELEC_N STOVE_ELEC_U STOVE_ELEC_R ///
		STOVE_OTHER_N STOVE_OTHER_U STOVE_OTHER_R ///
		STOVE_CLEAN_ALL_N STOVE_CLEAN_ALL_U STOVE_CLEAN_ALL_R ///
		Q1_ELEC_ACC Q2_ELEC_ACC Q3_ELEC_ACC Q4_ELEC_ACC Q5_ELEC_ACC ///
		Q1_MECS_ACC Q2_MECS_ACC Q3_MECS_ACC Q4_MECS_ACC Q5_MECS_ACC ///
		MHH_ELEC_ACC FHH_ELEC_ACC MHH_ELEC_T45 FHH_ELEC_T45 MHH_MECS_ACC FHH_MECS_ACC ///
		SHARE_GRID SHARE_SOLAR SHARE_GEN SHARE_MINI SHARE_RECHAR SHARE_DRYCELL SHARE_NOELEC ///
		WOMEN_FUEL_TIME MEN_FUEL_TIME WOMEN_FUEL_WORKDAYS ///
		WOMEN_COOK_TIME MEN_COOK_TIME ///
		PCT_STOVE_STACKING PCT_STACKING_DILUTION PCT_CLEAN_STOVE_OWNERSHIP PCT_TRAD_ONLY_STOVE ///
		PCT_STOVE_CLEAN_MAIN PCT_STOVE_BIOMASS_MAIN PCT_STOVE_OTHER_MAIN ///
		PCT_CAP_LIMITED PCT_EVE_SHORTAGE PCT_VOLTAGE_DAMAGE ///
		AVG_OUTAGES_PER_WEEK PCT_SL_STUCK_T1 ///
		SOLAR_PRIMARY_LANTERN_NAT SOLAR_PRIMARY_LANTERN_URB SOLAR_PRIMARY_LANTERN_RUR SOLAR_PRIMARY_SLS_NAT SOLAR_PRIMARY_SLS_URB SOLAR_PRIMARY_SLS_RUR ///
		SOLAR_PRIMARY_SHS_NAT SOLAR_PRIMARY_SHS_URB SOLAR_PRIMARY_SHS_RUR SOLAR_GRP_SHS_NAT SOLAR_GRP_LIGHT_NAT SOLAR_GRP_SHS_URB ///
		SOLAR_GRP_LIGHT_URB SOLAR_GRP_SHS_RUR SOLAR_GRP_LIGHT_RUR SOLAR_SHS_N SOLAR_SHS_T0 SOLAR_SHS_T1 ///
		SOLAR_SHS_T2 SOLAR_SHS_T3 SOLAR_SHS_T4 SOLAR_SHS_T5 SOLAR_SHS_T2PLUS SOLAR_SHS_TIER_MEAN ///
		SOLAR_SHS_HAS_LIGHTS SOLAR_SHS_HAS_CHARGER SOLAR_SHS_HAS_RADIO SOLAR_SHS_HAS_TV SOLAR_SHS_HAS_FRIDGE SOLAR_LIGHT_N ///
		SOLAR_LIGHT_T0 SOLAR_LIGHT_T1 SOLAR_LIGHT_T2 SOLAR_LIGHT_T3 SOLAR_LIGHT_T4 SOLAR_LIGHT_T5 ///
		SOLAR_LIGHT_T2PLUS SOLAR_LIGHT_TIER_MEAN SOLAR_LIGHT_HAS_LIGHTS SOLAR_LIGHT_HAS_CHARGER SOLAR_LIGHT_HAS_RADIO SOLAR_LIGHT_HAS_TV ///
		SOLAR_LIGHT_HAS_FRIDGE ///
		BARRIER_COST_NAT BARRIER_COST_URB BARRIER_COST_RUR ///
		BARRIER_DIST_NAT BARRIER_DIST_URB BARRIER_DIST_RUR ///
		BARRIER_TARIFF_NAT BARRIER_TARIFF_URB BARRIER_TARIFF_RUR ///
		BARRIER_LANDLORD_NAT BARRIER_LANDLORD_URB BARRIER_LANDLORD_RUR ///
		BARRIER_UNREL_NAT BARRIER_UNREL_URB BARRIER_UNREL_RUR ///
		BARRIER_ADMIN_NAT BARRIER_ADMIN_URB BARRIER_ADMIN_RUR ///
		UNDER_THE_GRID_NAT UNDER_THE_GRID_URB UNDER_THE_GRID_RUR ///
		UNDER_GRID_UNCONNECTED_NAT UNDER_GRID_UNCONNECTED_URB UNDER_GRID_UNCONNECTED_RUR ///
		GRID_UPTAKE_NAT GRID_UPTAKE_URB GRID_UPTAKE_RUR ///
		GRID_YEARS_NAT GRID_YEARS_URB GRID_YEARS_RUR ///
		GRID_WAIT_DAYS_NAT GRID_MONTHLY_SPEND_NAT GRID_MONTHLY_SPEND_MEDIAN GRID_MONTHLY_SPEND_URB GRID_MONTHLY_SPEND_RUR ///
		WTP_GRID_UPFRONT_NAT WTP_GRID_UPFRONT_URB WTP_GRID_UPFRONT_RUR ///
		WTP_GRID_3M_NAT WTP_GRID_6M_NAT WTP_GRID_12M_NAT WTP_GRID_WAIVED_NAT WTP_GRID_NON_CONNECT WTP_GRID_NEVER_NAT ///
		REFUSE_WIRING_COST_NAT ///
		WTP_SOLAR_UPFRONT_NAT WTP_SOLAR_6M_NAT WTP_SOLAR_12M_NAT WTP_SOLAR_24M_NAT WTP_SOLAR_NEVER_NAT ///
		REFUSE_SOLAR_COST_NAT SRF_AWARE_NAT SRF_AWARE_URB SRF_AWARE_RUR ///
		GRID_BACKUP_CANDLE_NAT GRID_BACKUP_CANDLE_URB GRID_BACKUP_CANDLE_RUR ///
		GRID_BACKUP_TORCH_NAT GRID_BACKUP_SOLAR_NAT GRID_BACKUP_NONE_NAT ///
		IS_VERYLOW_NAT IS_LOW_NAT IS_MED_NAT IS_HIGH_NAT IS_VERYHIGH_NAT ///
		IS_VERYLOW_URB IS_LOW_URB IS_MED_URB IS_HIGH_URB IS_VERYHIGH_URB ///
		IS_VERYLOW_RUR IS_LOW_RUR IS_MED_RUR IS_HIGH_RUR IS_VERYHIGH_RUR ///
		HAS_LIGHTS_NAT HAS_CHARGER_NAT HAS_RADIO_NAT HAS_TV_NAT HAS_FRIDGE_NAT ///
		HAS_IRON_NAT HAS_FAN_NAT HAS_MICRO_NAT HAS_WASH_NAT HAS_AC_NAT HAS_GEYSER_NAT ///
		HEAD_AGE_MHH HEAD_AGE_FHH ///
		HEAD_AGE_NAT HEAD_EDUC_NONE_NAT HEAD_EDUC_PRIM_NAT HEAD_EDUC_SEC_NAT HEAD_EDUC_HIGH_NAT CREDIT_ACCESS_NAT ///
		MHH_SHARE FHH_SHARE SAMPLE_SIZE STRATA_COUNT ADMIN1_COUNT ///
		HEAD_EDUC_NONE_MHH HEAD_EDUC_NONE_FHH HEAD_EDUC_PRIM_MHH HEAD_EDUC_PRIM_FHH ///
		HEAD_EDUC_SEC_MHH HEAD_EDUC_SEC_FHH HEAD_EDUC_HIGH_MHH HEAD_EDUC_HIGH_FHH ///
		HEAD_MARITAL_SINGLE_MHH HEAD_MARITAL_SINGLE_FHH HEAD_MARITAL_MARRIED_MHH HEAD_MARITAL_MARRIED_FHH ///
		HEAD_MARITAL_WIDOW_MHH HEAD_MARITAL_WIDOW_FHH HEAD_MARITAL_DIVSEP_MHH HEAD_MARITAL_DIVSEP_FHH ///
		CREDIT_ACCESS_MHH CREDIT_ACCESS_FHH ///
		WTP_GRID_UPFRONT_MHH WTP_GRID_UPFRONT_FHH WTP_GRID_12M_MHH WTP_GRID_12M_FHH ///
		WTP_SOLAR_UPFRONT_MHH WTP_SOLAR_UPFRONT_FHH ///
		COOK_DEC_FEMALE_NAT COOK_DEC_MALE_NAT COOK_DEC_JOINT_NAT ///
		COPING_SPEND_Q1_UNEL COPING_PCT_Q1_UNEL ///
		COPING_SPEND_Q1_CONN COPING_PCT_Q1_CONN ///
		COPING_SPEND_Q3_UNEL COPING_PCT_Q3_UNEL ///
		COPING_SPEND_Q3_CONN COPING_PCT_Q3_CONN ///
		COPING_SPEND_Q5_UNEL COPING_PCT_Q5_UNEL ///
		COPING_SPEND_Q5_CONN COPING_PCT_Q5_CONN ///
		COPING_SPEND_NAT_UNEL COPING_PCT_NAT_UNEL ///
		COPING_SPEND_NAT_CONN COPING_PCT_NAT_CONN ///
		WTP_COOK_UPFRONT_NAT WTP_COOK_UPFRONT_URB WTP_COOK_UPFRONT_RUR ///
		WTP_COOK_3M_NAT WTP_COOK_3M_URB WTP_COOK_3M_RUR ///
		WTP_COOK_6M_NAT WTP_COOK_6M_URB WTP_COOK_6M_RUR ///
		WTP_COOK_12M_NAT WTP_COOK_12M_URB WTP_COOK_12M_RUR ///
		WTP_COOK_NEVER_NAT WTP_COOK_NEVER_URB WTP_COOK_NEVER_RUR ///
		REFUSE_COOK_COST_NAT REFUSE_COOK_COST_URB REFUSE_COOK_COST_RUR ///
		PCT_AFFORDABLE_NAT PCT_AFFORDABLE_URB PCT_AFFORDABLE_RUR PCT_UNAFFORDABLE_Q1 ///
		OUTAGES_LT3_WK OUTAGES_3TO14_WK OUTAGES_GT14_WK ///
		HAS_ELECTRIC_LIGHTS_NAT HAS_SOLAR_LIGHTS_NAT HAS_ANY_LIGHTS_NAT ///
		HR_3STONE_NAT HR_TRAD_NAT HR_ICS_NAT HR_LPG_NAT HR_ELEC_NAT ///
		ELEC_STOVE_GRID_NAT ELEC_STOVE_GRID_URB ELEC_STOVE_GRID_RUR ///
		WTP_GRID_P100_UPFRONT WTP_GRID_P100_3M WTP_GRID_P100_6M WTP_GRID_P100_12M WTP_GRID_P100_WAIVED ///
		WTP_GRID_P57_UPFRONT WTP_GRID_P57_3M WTP_GRID_P57_6M WTP_GRID_P57_12M WTP_GRID_P57_WAIVED ///
		WTP_GRID_P29_UPFRONT WTP_GRID_P29_3M WTP_GRID_P29_6M WTP_GRID_P29_12M WTP_GRID_P29_WAIVED ///
		WTP_GRID_P14_UPFRONT WTP_GRID_P14_3M WTP_GRID_P14_6M WTP_GRID_P14_12M WTP_GRID_P14_WAIVED ///
		WTP_SOLAR_P100_UPFRONT WTP_SOLAR_P100_6M WTP_SOLAR_P100_12M WTP_SOLAR_P100_24M ///
		WTP_SOLAR_P66_UPFRONT WTP_SOLAR_P66_6M WTP_SOLAR_P66_12M WTP_SOLAR_P66_24M ///
		WTP_SOLAR_P33_UPFRONT WTP_SOLAR_P33_6M WTP_SOLAR_P33_12M WTP_SOLAR_P33_24M ///
		WTP_COOK_P100_UPFRONT WTP_COOK_P100_6M WTP_COOK_P100_12M WTP_COOK_P100_24M ///
		WTP_COOK_P66_UPFRONT WTP_COOK_P66_6M WTP_COOK_P66_12M WTP_COOK_P66_24M ///
		WTP_COOK_P33_UPFRONT WTP_COOK_P33_6M WTP_COOK_P33_12M WTP_COOK_P33_24M

	local first = 1
	foreach sc of local scalars_list {
		capture confirm scalar json_`sc'
		if !_rc {
			local v = string(scalar(json_`sc'), "%8.1f")
			if !`first' file write jf "," _newline
			file write jf `"  "{{`sc'}}": `v'"'
			local first = 0
		}
	}

	* Region tokens generated from the data (names from SEC_A_Q01 value labels)
	foreach sc of global reg_tok_list {
		capture confirm scalar json_`sc'
		if !_rc {
			local v = string(scalar(json_`sc'), "%8.1f")
			if !`first' file write jf "," _newline
			file write jf `"  "{{`sc'}}": `v'"'
			local first = 0
		}
	}

	file write jf _newline `"}"' _newline
	file close jf

	* ---- QA: assumptions that stand in for unmeasured attributes ----
	capture file close qf
	file open qf using "$out_sl/QA_assumptions.csv", write text replace
	file write qf "item,note" _newline
	file write qf `"elc_cap_tier (grid; mini-grid),"Capacity is Tier 5 for grid and mini-grid by design (technically no capacity limit; no survey question): PCT_CAP_LIMITED not reported""' _newline
	foreach st in durd dure {
		if "${qa_imp_`st'}" != "" & "${qa_imp_`st'}" != "0" file write qf `"elc_`st'_tier (missing, not imputed),"${qa_imp_`st'} eligible households gave no usable answer; this part is left missing and availability uses the other part (daytime/evening)""' _newline
	}
	foreach st in rel qual {
		if "${qa_imp_`st'}" != "" & "${qa_imp_`st'}" != "0" file write qf `"elc_`st'_tier (missing, not imputed),"${qa_imp_`st'} grid/mini-grid households gave no usable answer; the attribute is left missing and excluded from the aggregate minimum""' _newline
	}
	if "$qa_cs_sfty" == "1" file write qf `"cs_sfty_tier,"Cooking safety question (SEC_G_Q23) absent: attribute left missing and excluded from the MECS minimum""' _newline
	file close qf

	* ---- Run manifest: lets mtf.py and the report step verify what produced these results ----
	quietly count
	local n_obs = r(N)
	capture file close mf
	file open mf using "$out_sl/stata_run_manifest.json", write text replace
	file write mf "{" _newline
	file write mf `"  "country": "$country","' _newline
	file write mf `"  "country_iso3": "$country_iso3","' _newline
	file write mf `"  "tariff_per_kwh": ${tariff_per_kwh},"' _newline
	file write mf `"  "tariff_source": "${tariff_source}","' _newline
	file write mf `"  "master_dta": "$master_dta","' _newline
	file write mf `"  "n_households": `n_obs',"' _newline
	file write mf `"  "stata_version": "`c(stata_version)'","' _newline
	file write mf `"  "run_date": "`c(current_date)' `c(current_time)'""' _newline
	file write mf "}" _newline
	file close mf

	di " 07_export.do complete (10 sheets + expanded JSON + run manifest)"
	di " Excel: `xls'"
	di " JSON:  `json_out'"
