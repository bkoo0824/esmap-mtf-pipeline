#!/usr/bin/env python3
"""Build a small SYNTHETIC MTF master dataset with known, exactly-countable shares.

No real survey data. Used by CI to exercise mtf_engine.py, inject_report.py and
visualize.py. Country is deliberately fictional ("Testland") so any leak of
Guinea-Bissau (or any real-country) values into outputs is detectable.

Design: N households, each tier value occupies a fixed, known share, with equal
weights, so expected percentages are exact and tests can assert them.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

COUNTRY = "Testland"
N = 1000  # multiple of 100 so shares below are exact whole percents

# Known national shares (percent) for the electricity and cooking tiers 0..5
ELEC_TIER_SHARES = {0: 40, 1: 10, 2: 10, 3: 10, 4: 20, 5: 10}
COOK_TIER_SHARES = {0: 50, 1: 10, 2: 10, 3: 10, 4: 15, 5: 5}


def _fill(shares, n=N):
    out = []
    for tier, pct in shares.items():
        out += [tier] * (n * pct // 100)
    assert len(out) == n
    return np.array(out)


def build(n=N):
    rng = np.random.default_rng(12345)
    elc = _fill(ELEC_TIER_SHARES, n)
    cs = _fill(COOK_TIER_SHARES, n)
    rng.shuffle(elc)
    rng.shuffle(cs)
    df = pd.DataFrame({
        "interview__id": [f"hh{i:05d}" for i in range(n)],
        "hh_wt": 1.0,
        "loc_urban_rural": np.where(np.arange(n) % 2 == 0, 1, 2),
        "hh_head_gender": np.where(np.arange(n) % 5 == 0, 2, 1),
        "hh_exp_quintile": (np.arange(n) % 5) + 1,
        "elc_aggr_tier": elc,
        "cs_aggr_tier": cs,
        "elec_tech_type": np.where(elc >= 1, 1, 0),
        "mainstove": np.where(cs >= 4, 5, np.where(cs >= 1, 4, 1)),
        "country_name": COUNTRY,
    })
    return df


def main(out):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    build().to_stata(out, write_index=False, version=118)
    print(f"wrote {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Data/MTF_2024_HH_Testland_Master.dta")
