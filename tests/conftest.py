"""pytest configuration.

Some legacy tests need real survey outputs that live on the team's workstation
(absolute /media/bryan/... paths). Those tests are SKIPPED, with a clear reason,
when that data is not present, so the suite is meaningful on CI and other machines.
They still run unchanged on the workstation.
"""
from pathlib import Path
import pytest

LOCAL_DATA_ROOT = Path("/media/bryan/Bryan/MTF")

# (module name, optional class-name substring); None = whole module
NEEDS_LOCAL_DATA = [
    ("test_engine_parity", None),
    ("test_end_to_end_parity", None),
    ("test_adversarial_m2_challenger_1", None),
    ("test_inject_report", "TestRealSurveyDataLiberia"),
]


def pytest_collection_modifyitems(config, items):
    # Some legacy tests create folders under this root, so test for actual data files.
    if LOCAL_DATA_ROOT.exists() and any(LOCAL_DATA_ROOT.rglob("*.dta")):
        return
    skip = pytest.mark.skip(
        reason="requires local survey outputs under /media/bryan/Bryan/MTF (workstation only)"
    )
    for item in items:
        mod = item.module.__name__.split(".")[-1]
        for m, cls in NEEDS_LOCAL_DATA:
            if mod == m and (cls is None or (item.cls and cls in item.cls.__name__)):
                item.add_marker(skip)
