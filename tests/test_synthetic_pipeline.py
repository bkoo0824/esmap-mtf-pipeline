"""End-to-end checks on SYNTHETIC data ("Testland"): runs anywhere, needs no microdata.

1. The engine reproduces known tier shares exactly (analysis is data-driven).
2. The engine survives a minimal dataset (no PSU / grid-presence columns).
3. The report-value loader never imports values from another country's file.
"""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
import tempfile

import pytest

REPO = Path(__file__).resolve().parent.parent
SUITE = REPO / "interactive_suite"
sys.path.insert(0, str(REPO / "tests"))
sys.path.insert(0, str(SUITE))

import make_synthetic_master as syn  # noqa: E402


def _run_engine(workdir: Path):
    data = workdir / "Data" / "MTF_2024_HH_Testland_Master.dta"
    syn.main(data)
    env = dict(os.environ, MTF_NO_EMAIL="1")
    res = subprocess.run(
        [sys.executable, str(SUITE / "mtf_engine.py"), "--data-path", str(data)],
        cwd=workdir, capture_output=True, text=True, env=env,
    )
    return res


class TestSyntheticEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.work = Path(cls.tmp.name)
        cls.res = _run_engine(cls.work)
        out = cls.work / "Output" / "mtf_report_values.json"
        cls.vals = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_engine_exits_cleanly(self):
        self.assertEqual(self.res.returncode, 0, self.res.stdout[-800:] + self.res.stderr[-800:])

    def test_tier_shares_match_known_synthetic_values(self):
        for t, pct in syn.ELEC_TIER_SHARES.items():
            self.assertAlmostEqual(self.vals[f"{{{{ELEC_T{t}_NAT}}}}"], pct, places=1)
        for t, pct in syn.COOK_TIER_SHARES.items():
            self.assertAlmostEqual(self.vals[f"{{{{COOK_T{t}_NAT}}}}"], pct, places=1)

    def test_country_comes_from_data(self):
        self.assertEqual(self.vals["{{COUNTRY_NAME}}"], syn.COUNTRY)


@pytest.mark.xfail(
    strict=True,
    reason="KNOWN BUG (review item A1): inject_report.load_values merges Guinea-Bissau "
           "reference values into other countries. Fixed in Phase 1, which removes this marker.",
)
class TestNoCrossCountryLeak(unittest.TestCase):
    """A country's report values must come only from that country's own run."""

    def test_reference_files_are_never_merged(self):
        import inject_report

        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            out = td / "Output"
            out.mkdir()
            (out / "mtf_report_values.json").write_text(
                json.dumps({"{{COUNTRY_NAME}}": syn.COUNTRY, "{{ELEC_ACC_NAT}}": 60.0}),
                encoding="utf-8",
            )
            sentinel = json.dumps({"{{LEAK_SENTINEL}}": "FROM_OTHER_COUNTRY"})
            # Locations the loader has historically searched for "reference" data
            (td / "mtf_report_values_reference.json").write_text(sentinel, encoding="utf-8")
            (td / "examples" / "guinea_bissau_reference").mkdir(parents=True)
            (td / "examples" / "guinea_bissau_reference" / "mtf_report_values.json").write_text(sentinel, encoding="utf-8")
            old = os.getcwd()
            os.chdir(td)
            try:
                values = inject_report.load_values(out / "mtf_report_values.json", country_name=syn.COUNTRY)
            finally:
                os.chdir(old)
            self.assertNotIn("{{LEAK_SENTINEL}}", values)

    def test_packaged_reference_json_not_merged(self):
        """The Guinea-Bissau reference JSON shipped with the repo must not fill gaps."""
        import inject_report

        ref = json.loads((SUITE / "mtf_report_values_reference.json").read_text(encoding="utf-8-sig"))
        only_in_ref = [k for k in ref if k.strip("{} ") == "STOVE_TRAD_N"]  # a stove key a minimal run lacks
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "Output"
            out.mkdir()
            p = out / "mtf_report_values.json"
            p.write_text(json.dumps({"{{COUNTRY_NAME}}": syn.COUNTRY, "{{ELEC_ACC_NAT}}": 60.0}), encoding="utf-8")
            values = inject_report.load_values(p, country_name=syn.COUNTRY)
        for k in only_in_ref:
            ph = "{{" + k.strip("{} ") + "}}"
            self.assertNotEqual(values.get(ph), f"{float(ref[k]):.1f}",
                                f"{ph} was filled from the Guinea-Bissau reference file")


if __name__ == "__main__":
    unittest.main()
