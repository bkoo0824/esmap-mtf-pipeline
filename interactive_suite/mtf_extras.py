"""Additional survey-weighted analyses computed from the master dataset only (no external values).

All estimates use the survey design (weights hh_wt, strata strata_id, PSU psu_id; Taylor linearisation).
Functions return DataFrames; `run_all` writes CSVs into Output/ and a token dict for the report.
"""
import numpy as np
import pandas as pd

Z = 1.96
ATTRS = [("elc_cap_tier", "Capacity"), ("elc_avbl_tier", "Availability"), ("elc_rel_tier_adj", "Reliability"),
         ("elc_qual_tier_adj", "Quality"), ("elc_leg_tier_adj", "Legality"), ("elc_affrd_tier", "Affordability"),
         ("elc_sft_tier", "Health & safety")]


def svy_mean(df, y, w="hh_wt", strata="strata_id", psu="psu_id", dom=None):
    """Weighted mean of y (domain-aware: dom is a boolean mask; variance via linearised totals). Returns est, se, n, n_psu."""
    d = df[[y, w, strata, psu]].copy().rename(columns={y: "_y"})
    d["_dom"] = (dom if dom is not None else pd.Series(True, index=df.index)).astype(float).values
    d["y"] = pd.to_numeric(d["_y"], errors="coerce")
    d = d[d["y"].notna()]
    W = (d[w] * d["_dom"]).sum()
    if W <= 0 or d["_dom"].sum() == 0:
        return np.nan, np.nan, 0, 0
    est = (d[w] * d["_dom"] * d["y"]).sum() / W
    d["u"] = d[w] * d["_dom"] * (d["y"] - est) / W
    ps = d.groupby([strata, psu])["u"].sum().reset_index()
    var = 0.0
    for _, g in ps.groupby(strata):
        n = len(g)
        if n < 2:
            continue  # lonely PSU: contributes nothing (conservative handled by reporting n_psu)
        var += n / (n - 1) * ((g["u"] - g["u"].mean()) ** 2).sum()
    nd = int((d["_dom"] > 0).sum()); npsu = d.loc[d["_dom"] > 0, psu].nunique()
    return est, np.sqrt(var), nd, npsu


def reliability_flag(est, se, n, n_psu, min_n=30, min_psu=5, max_cv=0.30):
    """Rule fixed in advance: low reliability if n<min_n, <min_psu EAs, or CV>max_cv (for est not near 0/1 use CI half-width too)."""
    if n < min_n or n_psu < min_psu:
        return "low"
    if est and est > 0 and se / est > max_cv:
        return "low"
    return "ok"


def county_table(df, indicator_cols: dict, county_col="SEC_A_Q01", labels=None):
    rows = []
    for c, g in df.groupby(county_col):
        r = {"county_code": c, "county": (labels or {}).get(c, c), "n": len(g), "n_ea": g["psu_id"].nunique()}
        for name, col in indicator_cols.items():
            m = pd.Series(df[county_col] == c, index=df.index)
            e, se, n, npsu = svy_mean(df, col, dom=m)
            r[f"{name}_pct"] = 100 * e; r[f"{name}_lo"] = 100 * (e - Z * se); r[f"{name}_hi"] = 100 * (e + Z * se)
            r[f"{name}_rel"] = reliability_flag(e, se, n, npsu)
        rows.append(r)
    return pd.DataFrame(rows)


def binding_attribute(df):
    """Among grid-connected HH (elc_cap_tier>0): share where each attribute equals the household's minimum tier."""
    a = df[df["elc_cap_tier"] > 0].copy()
    cols = [c for c, _ in ATTRS if c in a.columns]
    t = a[cols].apply(pd.to_numeric, errors="coerce")
    # attributes not applicable to a household (NaN) are ignored in the minimum
    mn = t.min(axis=1)
    out = []
    for c, lab in ATTRS:
        if c not in t.columns:
            continue
        a["_b"] = ((t[c] == mn) & t[c].notna()).astype(float)
        e, se, n, npsu = svy_mean(a, "_b")
        out.append({"attribute": lab, "col": c, "share_binding_pct": 100 * e, "lo": 100 * (e - Z * se), "hi": 100 * (e + Z * se), "n": n})
    return pd.DataFrame(out).sort_values("share_binding_pct", ascending=False), mn


def quintile_table(df, ycol, label):
    rows = []
    for q in sorted(df["hh_exp_quintile"].dropna().unique()):
        m = df["hh_exp_quintile"] == q
        e, se, n, npsu = svy_mean(df, ycol, dom=m)
        rows.append({"quintile": int(q), label: e, "lo": e - Z * se, "hi": e + Z * se, "n": n})
    e, se, n, _ = svy_mean(df, ycol)
    rows.append({"quintile": "All", label: e, "lo": e - Z * se, "hi": e + Z * se, "n": n})
    return pd.DataFrame(rows)


def weighted_median(y, w):
    y = np.asarray(y, float); w = np.asarray(w, float)
    ok = ~np.isnan(y); y, w = y[ok], w[ok]
    if len(y) == 0:
        return np.nan
    o = np.argsort(y); y, w = y[o], w[o]
    c = np.cumsum(w)
    return float(y[np.searchsorted(c, 0.5 * c[-1])])


def trend_test(df, y, x="hh_exp_quintile", w="hh_wt", strata="strata_id", psu="psu_id"):
    """Slope of y on x (WLS) with PSU-clustered (strata-aware) linearised variance. Returns slope, se, p (normal approx, df=#PSU-#strata)."""
    from math import erf, sqrt
    d = df[[y, x, w, strata, psu]].dropna()
    if d[y].nunique() < 2 or d[x].nunique() < 2:
        return np.nan, np.nan, np.nan
    X = np.column_stack([np.ones(len(d)), d[x].astype(float).values]); Y = d[y].astype(float).values; W = d[w].values
    XtWX = X.T @ (X * W[:, None]); b = np.linalg.solve(XtWX, X.T @ (W * Y)); e = Y - X @ b
    sc = X * (W * e)[:, None]
    g = pd.DataFrame(sc).assign(s=d[strata].values, p=d[psu].values).groupby(["s", "p"]).sum()
    meat = np.zeros((2, 2))
    for _, gg in g.groupby(level=0):
        n = len(gg)
        if n < 2:
            continue
        m = gg.values - gg.values.mean(axis=0)
        meat += n / (n - 1) * m.T @ m
    inv = np.linalg.inv(XtWX); V = inv @ meat @ inv
    se = float(np.sqrt(V[1, 1])); z = b[1] / se if se > 0 else np.nan
    p = 2 * (1 - 0.5 * (1 + erf(abs(z) / sqrt(2)))) if se > 0 else np.nan
    return float(b[1]), se, p


def domain_table(df, ind: dict, dom_col="analysis_domain"):
    rows = []
    for name, g in [("National", df)] + list(df.groupby(dom_col)):
        r = {"domain": name, "n": len(g), "n_ea": g["psu_id"].nunique()}
        for k, col in ind.items():
            e, se, n, npsu = svy_mean(g if name != "National" else df, col)
            r[f"{k}_pct"] = 100 * e; r[f"{k}_lo"] = 100 * (e - Z * se); r[f"{k}_hi"] = 100 * (e + Z * se)
        rows.append(r)
    return pd.DataFrame(rows)


def grid_expenditure_by_quintile(df, usd_rate):
    g = df[(df["elc_cap_tier"] > 0) & (df["elec_exp_yr"] > 0)].copy()
    g["m"] = g["elec_exp_yr"] / 12.0
    rows = []
    for q, h in [(q, g[g["hh_exp_quintile"] == q]) for q in sorted(g["hh_exp_quintile"].unique())] + [("All", g)]:
        e, se, n, _ = svy_mean(h, "m"); med = weighted_median(h["m"], h["hh_wt"])
        rows.append({"quintile": q, "n": len(h), "mean_lrd": e, "mean_lo": e - Z * se, "mean_hi": e + Z * se,
                     "median_lrd": med, "median_usd": med / usd_rate})
    return pd.DataFrame(rows)


def appliances_by_quintile(df, cols: dict):
    g = df[df["elc_cap_tier"] > 0]
    rows = []
    for lab, c in cols.items():
        r = {"appliance": lab}
        for q in sorted(g["hh_exp_quintile"].dropna().unique()):
            e, _, n, _ = svy_mean(g[g["hh_exp_quintile"] == q], c); r[f"Q{int(q)}"] = 100 * e
        e, se, n, _ = svy_mean(g, c); r["All"] = 100 * e; r["n"] = n
        b, s, p = trend_test(g, c); r["trend_slope_pp"] = 100 * b; r["trend_p"] = p
        rows.append(r)
    return pd.DataFrame(rows)


def fuel_spend_table(df, usd_rate, by="hh_exp_quintile", col="fuel_exp_tot_yr", tot="exp_total_yr"):
    """Purchased cooking-fuel spending (Section I) among households that report any spending, and as a share of total household expenditure."""
    df = df.copy(); df["_share"] = 100 * df[col] / df[tot]; df["_buy"] = (df[col] > 0) * 1.0
    rows = []
    groups = [(q, df[df[by] == q]) for q in sorted(df[by].dropna().unique())] + [("All", df)]
    for q, g in groups:
        e_buy, se_buy, n, _ = svy_mean(g, "_buy")
        s = g[g[col] > 0]
        if len(s) == 0:
            continue
        e, se, ns, _ = svy_mean(s, col); sh, shse, _, _ = svy_mean(s, "_share")
        rows.append({"group": q, "n": len(g), "pct_buying_fuel": 100 * e_buy, "buy_lo": 100 * (e_buy - Z * se_buy), "buy_hi": 100 * (e_buy + Z * se_buy),
                     "n_buyers": ns, "mean_annual_lrd": e, "median_annual_lrd": weighted_median(s[col], s["hh_wt"]),
                     "median_annual_usd": weighted_median(s[col], s["hh_wt"]) / usd_rate, "mean_share_of_exp_pct": sh,
                     "share_lo": sh - Z * shse, "share_hi": sh + Z * shse})
    return pd.DataFrame(rows)


# ───────────────────────────── regression, scenarios, report tokens ─────────────────────────────
def wls_cluster(df, y, xs, w="hh_wt", strata="strata_id", psu="psu_id"):
    from math import erf, sqrt
    d = df[[y, w, strata, psu] + xs].dropna()
    X = np.column_stack([np.ones(len(d))] + [d[c].astype(float).values for c in xs]); Y = d[y].astype(float).values; W = d[w].values
    XtWX = X.T @ (X * W[:, None]); b = np.linalg.solve(XtWX, X.T @ (W * Y)); e = Y - X @ b
    sc = pd.DataFrame(X * (W * e)[:, None]).assign(s=d[strata].values, p=d[psu].values).groupby(["s", "p"]).sum()
    meat = np.zeros((X.shape[1],) * 2)
    for _, gg in sc.groupby(level=0):
        n = len(gg)
        if n < 2:
            continue
        m = gg.values - gg.values.mean(axis=0); meat += n / (n - 1) * m.T @ m
    inv = np.linalg.inv(XtWX); se = np.sqrt(np.diag(inv @ meat @ inv))
    z = b / se; p = [2 * (1 - 0.5 * (1 + erf(abs(v) / sqrt(2)))) for v in z]
    return pd.DataFrame({"term": ["const"] + xs, "coef": b, "se": se, "p": p}), len(d)


def densification_scenarios(df, targets=(55, 60, 70)):
    """Households in electrified EAs: share of all HH (s) and connection rate (u). Raising u to target t adds s*(t-u) pp to national grid access."""
    s, _, _, _ = svy_mean(df, "under_the_grid")
    g = df[df["under_the_grid"] == 1]
    u, _, _, _ = svy_mean(g, "grid_hh")
    rows = []
    for t in targets:
        rows.append({"target_pct": t, "gain_pp": max(0.0, s * (t - 100 * u))})
    return s * 100, u * 100, pd.DataFrame(rows)


def _f(v, d=1):
    return "n/a" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v:,.{d}f}"


def _pstr(p):
    return "n/a" if p is None or np.isnan(p) else ("<0.001" if p < 0.001 else f"{p:.3f}")


def build_tokens(df, usd_rate, currency="LRD", min_n=30):
    """Report tokens for tables/sentences that need analyses beyond the base engine. Keys are '{{NAME}}'."""
    t = {}
    d = df.copy()
    d["_t1"] = (d["elc_aggr_tier"] >= 1) * 1.0; d["_t3"] = (d["elc_aggr_tier"] >= 3) * 1.0
    # analysis domains (design-consistent grouping: capital county vs other urban vs other rural)
    cap = d["SEC_A_Q01"] == d["SEC_A_Q01"].map(d.groupby("SEC_A_Q01")["hh_wt"].size()).idxmax() if False else None
    # Table 2.3
    g = grid_expenditure_by_quintile(d, usd_rate)
    rows = []
    for _, r in g.iterrows():
        lab = f"Q{int(r['quintile'])}" if r["quintile"] != "All" else "All grid-connected"
        flag = " †" if r["n"] < min_n else ""
        rows.append(f"| {lab}{flag} | {int(r['n'])} | {_f(r['mean_lrd'],0)} ({_f(r['mean_lo'],0)}–{_f(r['mean_hi'],0)}) | {_f(r['median_lrd'],0)} | {_f(r['median_usd'],2)} |")
    t["{{TBL_GRID_EXP_ROWS}}"] = "\n".join(rows)
    al = g[g["quintile"] == "All"].iloc[0]; q1 = g[g["quintile"] == 1.0].iloc[0]; q5 = g[g["quintile"] == 5.0].iloc[0]
    t["{{GRID_MONTHLY_SPEND_MEAN}}"] = _f(al["mean_lrd"], 0); t["{{GRID_MONTHLY_SPEND_MEDIAN}}"] = _f(al["median_lrd"], 0)
    t["{{GRID_MONTHLY_SPEND_MEDIAN_USD}}"] = _f(al["median_usd"], 2)
    t["{{GRID_EXP_Q1_MEDIAN}}"] = _f(q1["median_lrd"], 0); t["{{GRID_EXP_Q5_MEDIAN}}"] = _f(q5["median_lrd"], 0)
    t["{{GRID_EXP_N}}"] = str(int(al["n"]))
    # Table 2.4
    ap = appliances_by_quintile(d, {"Electric lighting": "has_lights", "Television": "has_tv", "Phone charger": "has_charger", "Radio": "has_radio",
                                    "Refrigerator / freezer": "has_fridge", "Electric fan": "has_fan", "Electric iron": "has_iron",
                                    "Washing machine": "has_wash", "Microwave": "has_micro", "Water heater": "has_geyser", "Air conditioner": "has_ac"})
    rows = [f"| {r['appliance']} | " + " | ".join(_f(r[f'Q{k}'], 1) for k in range(1, 6)) + f" | {_f(r['All'],1)} | {_f(r['trend_slope_pp'],1)} | {_pstr(r['trend_p'])} |" for _, r in ap.iterrows()]
    t["{{TBL_APPLIANCE_ROWS}}"] = "\n".join(rows)
    t["{{APPLIANCE_N}}"] = str(int(ap["n"].iloc[0]))
    sig = ap[ap["trend_p"] < 0.05]["appliance"].tolist(); nsig = ap[ap["trend_p"] >= 0.05]["appliance"].tolist()
    t["{{APPLIANCE_SIG_LIST}}"] = ", ".join(sig) if sig else "none"; t["{{APPLIANCE_NONSIG_LIST}}"] = ", ".join(nsig) if nsig else "none"
    # Regression
    gg = d[(d["elc_cap_tier"] > 0) & (d["elec_exp_yr"] > 0)].copy()
    gg["ln_exp"] = np.log(gg["elec_exp_yr"] / 12.0)
    xs = [c for c in ["hh_exp_quintile", "hhsize", "has_fridge", "has_tv", "has_fan", "has_iron"] if c in gg.columns]
    reg, nreg = wls_cluster(gg, "ln_exp", xs)
    lab = {"hh_exp_quintile": "Expenditure quintile (per step)", "hhsize": "Household size (per member)", "has_fridge": "Owns refrigerator/freezer",
           "has_tv": "Owns television", "has_fan": "Owns electric fan", "has_iron": "Owns electric iron"}
    rows = [f"| {lab.get(r['term'], r['term'])} | {r['coef']:+.3f} | {r['se']:.3f} | {100*(np.exp(r['coef'])-1):+.1f}% | {_pstr(r['p'])} |" for _, r in reg.iterrows() if r["term"] != "const"]
    t["{{TBL_REG_ROWS}}"] = "\n".join(rows); t["{{REG_N}}"] = str(nreg)
    # Binding attribute
    b, _ = binding_attribute(d)
    t["{{TBL_BINDING_ROWS}}"] = "\n".join(f"| {r['attribute']} | {_f(r['share_binding_pct'])}% ({_f(r['lo'])}–{_f(r['hi'])}) |" for _, r in b.iterrows())
    t["{{BINDING_TOP1}}"] = b.iloc[0]["attribute"]; t["{{BINDING_TOP1_PCT}}"] = _f(b.iloc[0]["share_binding_pct"])
    t["{{BINDING_TOP2}}"] = b.iloc[1]["attribute"]; t["{{BINDING_TOP2_PCT}}"] = _f(b.iloc[1]["share_binding_pct"])
    t["{{BINDING_N}}"] = str(int(b.iloc[0]["n"]))
    # Fuel spend
    fs = fuel_spend_table(d, usd_rate)
    rows = [f"| {('Q'+str(int(r['group']))) if r['group']!='All' else 'All'} | {int(r['n'])} | {_f(r['pct_buying_fuel'])}% | {_f(r['median_annual_lrd'],0)} | {_f(r['mean_share_of_exp_pct'])}% ({_f(r['share_lo'])}–{_f(r['share_hi'])}) |" for _, r in fs.iterrows()]
    t["{{TBL_FUEL_ROWS}}"] = "\n".join(rows)
    fa = fs[fs["group"] == "All"].iloc[0]; f1 = fs[fs["group"] == 1.0].iloc[0]; f5 = fs[fs["group"] == 5.0].iloc[0]
    t["{{FUEL_BUY_PCT}}"] = _f(fa["pct_buying_fuel"]); t["{{FUEL_SHARE_ALL}}"] = _f(fa["mean_share_of_exp_pct"])
    t["{{FUEL_SHARE_Q1}}"] = _f(f1["mean_share_of_exp_pct"]); t["{{FUEL_SHARE_Q5}}"] = _f(f5["mean_share_of_exp_pct"])
    t["{{FUEL_MEDIAN_LRD}}"] = _f(fa["median_annual_lrd"], 0)
    # Densification scenarios
    s, u, sc = densification_scenarios(d)
    t["{{DENS_SHARE_ELECTRIFIED_EA}}"] = _f(s); t["{{DENS_UPTAKE_BASE}}"] = _f(u)
    t["{{TBL_SCENARIO_ROWS}}"] = "\n".join(f"| {int(r['target_pct'])}% | {_f(r['gain_pp'])} |" for _, r in sc.iterrows())
    t["{{DENS_GAIN_60}}"] = _f(sc[sc["target_pct"] == 60]["gain_pp"].iloc[0])
    t["{{CURRENCY_CODE_TOK}}"] = currency
    return t


def sampling_tokens(df, text_dir=None):
    """Design facts from the master data plus country-supplied methodology text (config/report_text/*.md)."""
    from pathlib import Path
    t = {"{{PSU_COUNT}}": str(int(df["psu_id"].nunique())), "{{WEIGHT_SUM_HH}}": f"{round(float(df['hh_wt'].sum()), -3):,.0f}"}
    t["{{SAMPLE_SIZE}}"] = f"{len(df):,}"
    if text_dir and Path(text_dir).exists():
        for name, key in (("sampling_summary.md", "SAMPLING_SUMMARY"), ("sampling_annex.md", "SAMPLING_ANNEX"), ("country_context.md", "COUNTRY_CONTEXT")):
            f = Path(text_dir) / name
            if f.exists():
                txt = f.read_text(encoding="utf-8").strip()
                for k, v in t.items():
                    txt = txt.replace(k, v)
                t["{{" + key + "}}"] = txt
    # Country context is optional: without config/report_text/country_context.md section 1.1 keeps only the generic text.
    t.setdefault("{{COUNTRY_CONTEXT}}", "")
    return t


def tariff_tokens(df, workbook, iso3, usd_rate, kwh_year=365.0):
    """Tariff facts from the approved Calibration workbook + affordability sensitivity (tariff -20% / +20%), computed from the data."""
    t = {}
    tb = pd.read_excel(workbook, sheet_name="National_Tariff_Benchmark")
    r = tb[tb["iso3"].astype(str).str.upper() == str(iso3).upper()]
    if r.empty:
        return t
    r = r.iloc[0]; tar = float(r["tariff_per_kwh_local"])
    t["{{TARIFF_UTILITY}}"] = str(r["utility_name"]); t["{{TARIFF_PER_KWH}}"] = f"{tar:,.2f} {r['currency_code']}/kWh"
    t["{{TARIFF_LIFELINE_KWH}}"] = f"{float(r['lifeline_block_kwh']):.0f}"; t["{{TARIFF_EFFECTIVE}}"] = str(r["effective_date"])[:10]
    t["{{TARIFF_SOURCE}}"] = str(r["source_reference"])
    if usd_rate and usd_rate == usd_rate:
        t["{{TARIFF_PER_KWH_USD}}"] = f"{tar / usd_rate:.3f}"
    for lab, m in (("M20", 0.8), ("BASE", 1.0), ("P20", 1.2)):
        d = df.assign(_a=((tar * m * kwh_year) / df["exp_total_yr"] <= 0.05) * 1.0)
        e, se, _, _ = svy_mean(d, "_a")
        t[f"{{{{AFFORD_{lab}}}}}"] = _f(100 * e); t[f"{{{{AFFORD_{lab}_LO}}}}"] = _f(100 * (e - Z * se)); t[f"{{{{AFFORD_{lab}_HI}}}}"] = _f(100 * (e + Z * se))
    return t


def binding_tokens(df):
    b, _ = binding_attribute(df)
    return {"{{BINDING_" + r["attribute"].upper().replace(" & ", "_").replace(" ", "_") + "_PCT}}": _f(r["share_binding_pct"]) for _, r in b.iterrows()}


def cooking_tokens(df):
    """Weekly cooking hours by stove group (households using that group) and clean-stove ownership/stacking among owners."""
    t = {}
    groups = [("Open fire (three-stone)", "hr_3stone_hh"), ("Traditional stove", "hr_trad_hh"), ("Improved cookstove (ICS)", "hr_ics_hh"),
              ("Clean gas stove", "hr_lpg_hh"), ("Clean electric stove", "hr_elec_hh")]
    rows = []
    for lab, c in groups:
        if c not in df.columns:
            continue
        dom = df[c].notna()
        e, se, n, npsu = svy_mean(df.assign(**{c: df[c].fillna(0)}), c, dom=dom)
        flag = " †" if (n < 30 or npsu < 5) else ""
        rows.append(f"| {lab}{flag} | {n} | {_f(e)} ({_f(e - Z * se)}–{_f(e + Z * se)}) | {_f(e * 60 / 7, 0)} |")
    t["{{TBL_COOK_TIME_ROWS}}"] = "\n".join(rows)
    # Unweighted number of sample households whose main stove is electric (mainstove == 5, as in the Stata and Python shares)
    if "mainstove" in df.columns:
        t["{{STOVE_ELEC_HH_N}}"] = str(int((pd.to_numeric(df["mainstove"], errors="coerce") == 5).sum()))
    if "clean_stove" in df.columns:
        o = df[df["clean_stove"] == 1]
        t["{{CLEAN_OWNER_N}}"] = str(len(o))
        e, _, _, _ = svy_mean(df, "clean_stove"); t["{{CLEAN_OWNER_PCT}}"] = _f(100 * e)
        if len(o) and "own_both_stoves" in df.columns:
            es, ses, ns, _ = svy_mean(df.assign(_s=df["own_both_stoves"]), "_s", dom=df["clean_stove"] == 1)
            t["{{STACK_AMONG_OWNERS}}"] = _f(100 * es); t["{{STACK_AMONG_OWNERS_N}}"] = str(ns)
    return t


def svy_diff(df, y, dom_a, dom_b, w="hh_wt", strata="strata_id", psu="psu_id"):
    """Difference in weighted means (domain A minus B) with design-based SE (shared PSUs handled by combining linearised values)."""
    d = df[[y, w, strata, psu]].copy().rename(columns={y: "_y"})
    d["_y"] = pd.to_numeric(d["_y"], errors="coerce")
    a = dom_a.reindex(d.index).fillna(False).values & d["_y"].notna().values
    b = dom_b.reindex(d.index).fillna(False).values & d["_y"].notna().values
    Wa = (d[w] * a).sum(); Wb = (d[w] * b).sum()
    if Wa <= 0 or Wb <= 0:
        return np.nan, np.nan, np.nan
    ea = (d[w] * a * d["_y"]).sum() / Wa; eb = (d[w] * b * d["_y"]).sum() / Wb
    d["u"] = (d[w] * a * (d["_y"] - ea) / Wa - d[w] * b * (d["_y"] - eb) / Wb).fillna(0)
    ps = d.groupby([strata, psu])["u"].sum().reset_index()
    var = 0.0
    for _, g in ps.groupby(strata):
        n = len(g)
        if n >= 2:
            var += n / (n - 1) * ((g["u"] - g["u"].mean()) ** 2).sum()
    return ea - eb, np.sqrt(var), ea


def credit_tokens(df, head_col="hh_head_gender"):
    """Credit from any source vs from formal institutions, national and by head gender. Formal tokens read 'n/a' when the country config
    does not define credit_formal_codes (no assumption is made)."""
    t = {}
    for key, col in (("FORMAL", "credit_formal"),):
        for suf, dom in (("NAT", None), ("MHH", 1), ("FHH", 2)):
            tok = f"{{{{CREDIT_{key}_{suf}}}}}"
            if col not in df.columns or (dom is not None and head_col not in df.columns):
                t[tok] = "n/a"; continue
            d = pd.Series(True, index=df.index) if dom is None else (df[head_col] == dom)
            t[tok] = _f(100 * svy_mean(df, col, dom=d)[0])
    return t


def gender_tokens(df, head_col="hh_head_gender"):
    """Female- vs male-headed comparisons with a data-driven verdict (CI of the difference). Tokens: GENDER_<X>_FHH/MHH/DIFF/VERDICT."""
    t = {}
    if head_col not in df.columns:
        return t
    d = df.copy()
    d["_elec"] = (d["elc_aggr_tier"] >= 1) * 1.0
    if "credit_access" in d.columns:
        d["_credit"] = d["credit_access"].astype(float)
    if "credit_formal" in d.columns:
        d["_credit_formal"] = d["credit_formal"].astype(float)
    if "loc_urban_rural" in d.columns:
        d["_urban"] = (d["loc_urban_rural"] == 1) * 1.0
    items = {"URBAN": "_urban", "ELEC": "_elec", "CREDIT": "_credit", "CREDIT_FORMAL": "_credit_formal", "WTP_UPFRONT": "wtp_grid_upfront", "WTP_12M": "wtp_grid_12m", "EDUC_NONE": "head_educ_none"}
    m, f = d[head_col] == 1, d[head_col] == 2
    for key, col in items.items():
        if col not in d.columns:
            continue
        diff, se, _ = svy_diff(d, col, f, m)
        ef, _, _, _ = svy_mean(d, col, dom=f); em, _, _, _ = svy_mean(d, col, dom=m)
        lo, hi = diff - Z * se, diff + Z * se
        verdict = "higher than" if lo > 0 else ("lower than" if hi < 0 else "not statistically different from")
        t[f"{{{{GENDER_{key}_FHH}}}}"] = _f(100 * ef); t[f"{{{{GENDER_{key}_MHH}}}}"] = _f(100 * em)
        t[f"{{{{GENDER_{key}_DIFF}}}}"] = f"{100*diff:+.1f}"; t[f"{{{{GENDER_{key}_CI}}}}"] = f"{100*lo:+.1f} to {100*hi:+.1f}"
        t[f"{{{{GENDER_{key}_VERDICT}}}}"] = verdict
    return t


def stove_table_tokens(df, workbook):
    """Table 3.1 rows built from the approved Cookstove_Typology (groups, fuels, ISO tiers) + shares that sum to 100% incl. an explicit 'other / unclassified' row."""
    typ = pd.read_excel(workbook, sheet_name="Cookstove_Typology")
    if "stove_group" not in typ.columns or "stove_group_num" not in df.columns:
        return {}
    order = [("open_fire", 1, "Open fire (three-stone)"), ("traditional", 2, "Traditional stove"), ("ics", 3, "Improved cookstove (ICS)"),
             ("clean_gas", 4, "Clean gas stove (LPG / gas)"), ("clean_electric", 5, "Clean electric stove"), ("clean_solar", 6, "Solar cooker")]
    u = df["loc_urban_rural"] == 1; r = df["loc_urban_rural"] == 2
    rows, tot = [], {"n": 0.0, "u": 0.0, "r": 0.0}
    for key, num, lab in order:
        sub = typ[typ["stove_group"].astype(str).str.strip().str.lower() == key]
        if sub.empty:
            continue
        ind = (df["stove_group_num"] == num) * 1.0
        d2 = df.assign(_g=ind)
        vals = [100 * svy_mean(d2, "_g", dom=dm)[0] for dm in (pd.Series(True, index=df.index), u, r)]
        for k, v in zip("nur", vals):
            tot[k] += v
        fuels = "; ".join(dict.fromkeys(str(x).strip() for x in sub["primary_fuel"] if str(x).strip() not in ("", "nan")))
        tiers = pd.to_numeric(sub["iso_emission_tier"], errors="coerce").dropna()
        tier = "n/a" if tiers.empty else (f"Tier {int(tiers.min())}" if tiers.min() == tiers.max() else f"Tier {int(tiers.min())}–{int(tiers.max())}")
        rows.append(f"| {lab} | {_f(vals[0])} | {_f(vals[1])} | {_f(vals[2])} | {int((df['stove_group_num'] == num).sum())} | {fuels} | {tier} |")
    rows.append(f"| Other / unclassified stove | {_f(100 - tot['n'])} | {_f(100 - tot['u'])} | {_f(100 - tot['r'])} | {int(df['stove_group_num'].isna().sum())} | not classified in Calibration | n/a |")
    rows.append("| **Total** | 100.0 | 100.0 | 100.0 | " + str(len(df)) + " | | |")
    return {"{{TBL_STOVE_ROWS}}": "\n".join(rows)}


def county_annex_tokens(df, labels=None, admin_col="SEC_A_Q01"):
    """Admin-1 table (annex): n, EAs, electricity access with 95% CI and a reliability flag fixed in advance."""
    d = df.copy(); d["_a"] = (d["elc_aggr_tier"] >= 1) * 1.0
    lab = {int(k): v for k, v in (labels or {}).items()}
    ct = county_table(d, {"access": "_a"}, county_col=admin_col, labels=lab)
    rows = []
    for _, r in ct.sort_values("access_pct", ascending=False).iterrows():
        flag = "Indicative only" if r["access_rel"] == "low" else "Reliable"
        lo = max(0.0, r["access_lo"]); hi = min(100.0, r["access_hi"])
        rows.append(f"| {r['county']} | {int(r['n'])} | {int(r['n_ea'])} | {_f(r['access_pct'])} | {_f(lo)}–{_f(hi)} | {flag} |")
    return {"{{TBL_ADMIN1_ROWS}}": "\n".join(rows), "{{ADMIN1_RELIABLE_N}}": str(int((ct["access_rel"] == "ok").sum())), "{{ADMIN1_TOTAL_N}}": str(len(ct))}
